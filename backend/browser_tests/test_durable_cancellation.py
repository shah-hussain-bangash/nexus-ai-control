"""Disposable UI controls over API-admitted three-step procurement fixtures.

The background worker is stopped; existing flow/action
worker functions are driven in process, including fixture-only next_poll changes.
Stored MockBusiness calls/results are checked, not an external purchase table.
"""
import json
import os
import re
import secrets
from contextlib import closing
from pathlib import Path

import httpx
import pytest
from playwright.sync_api import expect, sync_playwright
from sqlalchemy import select

from nexus.config import Settings
from nexus.db import Action, Approval, Audit, DurableRun, DurableStep
from nexus.durable import run_flow_once
from nexus.worker import run_once
from test_governed_purchase import workspace, sign_in, capture_evidence


def navigate(page,name):
    menu=page.get_by_role('button',name='Open navigation',exact=True)
    if menu.is_visible():menu.click()
    page.get_by_role('link',name=name,exact=isinstance(name,str)).click()
    if page.viewport_size['width']<700:expect(page.locator('.sidebar')).not_to_be_in_viewport()


@pytest.mark.parametrize('theme',['light','dark'])
@pytest.mark.parametrize('width',[390,1440])
@pytest.mark.parametrize('scenario',['queued','pending_approval','uncertain'])
def test_durable_purchase_cancellation(workspace,tmp_path,width,scenario,theme,record_testsuite_property):
    origin,password,ledger,stop_worker,_=workspace;stop_worker()
    settings=Settings(database_url=str(workspace.factory.kw['bind'].url),mock_database=ledger.path,
        secret=secrets.token_urlsafe(48),agent_secret=secrets.token_urlsafe(48),origin=origin)
    assert Path(settings.database_url.removeprefix('sqlite:///')).resolve().is_relative_to(tmp_path.resolve())
    assert Path(ledger.path).resolve().is_relative_to(tmp_path.resolve())
    with httpx.Client(base_url=origin,trust_env=False,timeout=10) as client:
        assert client.post('/auth/local/login',json={'email':'owner@nexus.local','password':password}).status_code==200
        csrf=client.get('/v1/me').json()['csrf'];headers={'X-CSRF-Token':csrf}
        agent=next(a for a in client.get('/v1/agents').json() if a['name']=='Procurement Atlas')
        tool=next(t for t in client.get('/v1/tools').json() if t['kind']=='purchase')
        body={'name':'Synthetic cancellation '+scenario,'agent_id':agent['id'],'steps':[
            {'kind':'checkpoint','label':'Validate fixture input'},
            {'kind':'governed_action','label':'Governed fixture purchase','tool_id':tool['id'],'request':{
                'action':'purchase:create','resource':'purchase_requests','arguments':{'supplier_id':'SUP-DEMO-104','amount':'12500.00','currency':'USD','purpose':'Synthetic durable cancellation acceptance'},
                'simulation':'timeout_after_commit' if scenario=='uncertain' else 'normal'}},
            {'kind':'output','label':'Collect verified fixture outcome'}]}
        response=client.post('/v1/agent-runs',json=body,headers={**headers,'Idempotency-Key':secrets.token_hex(16)})
        assert response.status_code==201;rid=response.json()['id']
        def flow():
            with workspace.factory.begin() as db:db.get(DurableRun,rid).next_poll=0
            return run_flow_once(workspace.factory,settings)
        aid=None
        if scenario!='queued':
            for _ in range(3):flow()
            with workspace.factory() as db:
                action=db.scalar(select(Action));assert action and action.status=='awaiting_approval';aid=action.id
                approval=db.scalar(select(Approval).where(Approval.action_id==aid));approval_id=approval.id
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
            owner=browser.new_page(viewport={'width':width,'height':1000});errors=[]
            owner.add_init_script("localStorage.setItem('nexus.appearance','"+theme+"')")
            owner.on('pageerror',lambda e:errors.append(str(e)))
            sign_in(owner,origin,'owner@nexus.local',password)
            if scenario=='uncertain':
                reviewer=browser.new_page(viewport={'width':width,'height':1000})
                reviewer.add_init_script("localStorage.setItem('nexus.appearance','"+theme+"')")
                reviewer.on('pageerror',lambda e:errors.append(str(e)))
                sign_in(reviewer,origin,'reviewer@nexus.local',password)
                navigate(reviewer,re.compile(r'^Human approvals'))
                reviewer.get_by_role('button',name='Review request',exact=True).click()
                reviewer.locator('textarea[name="comment"]').fill('Independent review of synthetic uncertain purchase.')
                with reviewer.expect_response(lambda r:r.url.endswith('/decision')) as approved:
                    reviewer.get_by_role('button',name='Approve action',exact=True).click()
                assert approved.value.status==200 and ledger.count()==0
                assert run_once(workspace.factory,settings,ledger);flow()
                with workspace.factory() as db:assert db.get(Action,aid).status=='outcome_unknown' and db.get(DurableRun,rid).status=='outcome_unknown'
                assert ledger.count()==1
            navigate(owner,'Agent execution')
            detail=owner.locator('.live-detail');expect(detail).to_contain_text('Synthetic cancellation '+scenario)
            detail.get_by_role('button',name='Cancel',exact=True).focus()
            detail.get_by_role('button',name='Cancel',exact=True).press('Enter')
            modal=owner.get_by_role('dialog');expect(modal).to_contain_text('dispatched or uncertain effects are preserved for reconciliation')
            modal.get_by_label('Operator / decision note').fill('Reviewed synthetic cancellation timing boundary.')
            capture_evidence(owner,f'{scenario}-{width}-{theme}-confirm.png')
            with owner.expect_response(lambda r:r.url.endswith('/control') and r.request.method=='POST') as cancelled:
                modal.get_by_role('button',name='Confirm cancel',exact=True).click()
            assert cancelled.value.status==200;result=cancelled.value.json()
            assert result['status']==('outcome_unknown' if scenario=='uncertain' else 'cancelled')
            expect(detail.locator('header .live-state')).to_have_text('outcome unknown' if scenario=='uncertain' else 'cancelled')
            if scenario=='uncertain':
                expect(detail).to_contain_text('cancellation cannot undo them')
                expect(detail.get_by_role('button',name='Retry unsubmitted step',exact=True)).to_have_count(0)
                rejected=client.post('/v1/agent-runs/'+rid+'/control',headers=headers,json={'expected_version':result['version'],'command':'retry','note':'Synthetic unsafe retry denial check.'})
                assert rejected.status_code==409 and rejected.json()['error']['code']=='UNSAFE_RETRY'
                for _ in range(3):flow()
                assert ledger.count()==1
                warning=detail.locator('p.ops-permission');warning.scroll_into_view_if_needed()
                contrast=warning.evaluate('''el=>{
                    const l=c=>{const v=c.match(/[\\d.]+/g).slice(0,3).map(Number).map(x=>x/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4);return v[0]*.2126+v[1]*.7152+v[2]*.0722;};
                    const s=getComputedStyle(el),a=l(s.color),b=l(s.backgroundColor);return (Math.max(a,b)+.05)/(Math.min(a,b)+.05);
                }''')
                record_testsuite_property('durable_warning_contrast.'+str(width)+'.'+theme,str(contrast))
                capture_evidence(owner,f'{scenario}-{width}-{theme}-preserved.png')
                assert contrast>=4.5,f'Uncertain-effect warning contrast {contrast:.3f}:1 is below 4.5:1'

                navigate(owner,'Execution ledger')
                row=owner.get_by_role('row').filter(has_text='ACT-'+aid[:8].upper());expect(row).to_contain_text('Outcome Unknown');row.click()
                owner.get_by_role('button',name='Reconcile',exact=True).click()
                expect(owner.get_by_text('Action evidence',exact=True)).to_have_count(0)
                flow();navigate(owner,'Agent execution')
                expect(detail.locator('header .live-state')).to_have_text('cancelled')
                expect(detail).to_contain_text('Verified external reference:')
            for _ in range(3):flow();run_once(workspace.factory,settings,ledger)
            assert owner.evaluate('document.documentElement.scrollWidth <= innerWidth')
            detail.locator('header').scroll_into_view_if_needed()
            capture_evidence(owner,f'{scenario}-{width}-{theme}-final.png')
            with workspace.factory() as db:
                run=db.get(DurableRun,rid);assert run.status=='cancelled' and run.cancel_requested==1
                actions=list(db.scalars(select(Action)));approvals=list(db.scalars(select(Approval)))
                events=list(db.scalars(select(Audit).order_by(Audit.created)))
                cancellation=[e for e in events if e.event=='agent_run.cancel' and e.detail.get('run_id')==rid]
                assert len(cancellation)==1
                if scenario=='queued':assert not actions and not approvals
                elif scenario=='pending_approval':assert db.get(Action,aid).status=='cancelled' and db.get(Approval,approval_id).status=='cancelled'
                else:assert db.get(Action,aid).status=='verified' and db.get(Action,aid).attempts==1 and db.get(Approval,approval_id).status=='approved'
                action_events=[e.event for e in events if e.action_id==aid] if aid else []
                if scenario!='uncertain':assert 'execution.started' not in action_events and 'execution.verified' not in action_events
                else:assert action_events.count('execution.started')==action_events.count('execution.outcome_unknown')==action_events.count('execution.reconciled')==1
            with closing(ledger.connect()) as business:
                stored=business.execute('SELECT intent,payload FROM results').fetchall();calls=business.execute('SELECT intent FROM calls').fetchall()
            expected=1 if scenario=='uncertain' else 0;assert len(stored)==len(calls)==ledger.count()==expected
            if stored:
                effect=json.loads(stored[0][1]);assert stored[0][0]==aid and calls[0][0]==aid and effect['state']=='created' and effect['amount']=='12500.00'
            assert not errors
            record_testsuite_property('durable_cancellation.'+scenario+'.'+str(width)+'.'+theme,json.dumps({'scenario':scenario,'width':width,'theme':theme,'run_status':'cancelled','action_status':None if scenario=='queued' else 'verified' if scenario=='uncertain' else 'cancelled','mock_calls':len(calls),'mock_result_rows':len(stored),'correlated_cancel_events':len(cancellation),'action_audit_events':action_events,'page_errors':errors},sort_keys=True))
            browser.close()
