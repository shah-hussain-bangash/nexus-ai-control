"""Default supervised UI rejection at workflow and business approval boundaries.

No API fixture admission, direct database writes, forced clock/poll values or
in-process worker calls. Read-only SQL verifies the fixture's stored state.
MockBusiness calls/results are not an independent external purchase table.
"""
import json
import os
import re
import time
from contextlib import closing

import pytest
from playwright.sync_api import expect,sync_playwright
from sqlalchemy import select

from nexus.db import Action,Approval,Audit,DurableRun,DurableStep,User
from test_governed_purchase import workspace,sign_in,capture_evidence


def navigate(page,name):
    menu=page.get_by_role('button',name='Open navigation',exact=True)
    if menu.is_visible():menu.click()
    page.get_by_role('link',name=name,exact=isinstance(name,str)).click()
    expect(page.locator('#workspace-content')).to_be_focused()
    if page.viewport_size['width']<700:expect(page.locator('.sidebar')).not_to_be_in_viewport()


def wait_read(factory,predicate):
    deadline=time.monotonic()+35
    while time.monotonic()<deadline:
        with factory() as db:
            result=predicate(db)
            if result:return result
        time.sleep(.15)
    raise AssertionError('Owned worker did not reach the expected persisted checkpoint')


def assert_dialog_reflows(dialog):
    state=dialog.evaluate("""el=>{const r=el.getBoundingClientRect();return {viewport:innerWidth,documentWidth:document.documentElement.scrollWidth,left:r.left,right:r.right,clientWidth:el.clientWidth,scrollWidth:el.scrollWidth,surfaces:[...el.querySelectorAll('.dialog-body,.ops-dialog-body,form,.review-controls')].filter(x=>x.clientWidth>0).map(x=>({clientWidth:x.clientWidth,scrollWidth:x.scrollWidth}))}}""")
    assert state['documentWidth']<=state['viewport']+1 and state['left']>=-1 and state['right']<=state['viewport']+1,state
    assert state['scrollWidth']<=state['clientWidth']+1 and all(s['scrollWidth']<=s['clientWidth']+1 for s in state['surfaces']),state


@pytest.mark.parametrize('theme',['light','dark'])
@pytest.mark.parametrize('width',[320,390,1440])
@pytest.mark.parametrize('outcome',['reject_workflow','reject_purchase'])
def test_default_supervised_rejection(workspace,width,theme,outcome,record_testsuite_property):
    origin,password,ledger,_,_=workspace
    prefix=f'{outcome}-{width}-{theme}'
    purpose='Synthetic default procurement rejection acceptance'
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        owner=browser.new_page(viewport={'width':width,'height':1000})
        reviewer=browser.new_page(viewport={'width':width,'height':1000})
        errors=[]
        for page in [owner,reviewer]:
            page.add_init_script("localStorage.setItem('nexus.appearance','"+theme+"')")
            page.on('pageerror',lambda e:errors.append(str(e)))
        sign_in(owner,origin,'owner@nexus.local',password)
        navigate(owner,'Agent execution')
        owner.get_by_role('button',name='Start durable run',exact=True).click()
        form=owner.get_by_role('dialog',name='Start a persisted agent run',exact=True)
        form.get_by_role('combobox',name='Workflow',exact=True).select_option('procurement')
        form.get_by_role('combobox',name='Active requesting agent',exact=True).select_option(label='Procurement Atlas')
        form.get_by_role('combobox',name='Supplier reference',exact=True).select_option(label='SUP-DEMO-104')
        form.get_by_label('Amount USD',exact=True).fill('12500.00')
        form.get_by_role('textbox',name='Purchase purpose',exact=True).fill(purpose)
        expect(form).to_contain_text('Supplier lookup → independent workflow review')
        assert_dialog_reflows(form)
        capture_evidence(owner,prefix+'-create.png')
        with owner.expect_response(lambda r:r.url==origin+'/v1/agent-runs' and r.request.method=='POST') as created:
            form.get_by_role('button',name='Create and queue run',exact=True).click()
        assert created.value.status==201
        run=created.value.json();rid=run['id']
        assert len(run['steps'])==5
        assert [s['kind'] for s in run['steps']]==['checkpoint','governed_action','approval','governed_action','output']
        detail=owner.locator('.live-detail')
        expect(detail.locator('header .live-state')).to_have_text('waiting review',timeout=35000)
        expect(detail.get_by_role('button',name='Approve checkpoint',exact=True)).to_have_count(0)
        with workspace.factory() as db:
            saved=db.get(DurableRun,rid);workflow_hash=saved.payload_hash;author=saved.author_id
            actions=list(db.scalars(select(Action)))
            assert len(actions)==1 and actions[0].envelope['action']=='supplier:read' and actions[0].status=='verified'
        assert ledger.count()==1
        capture_evidence(owner,prefix+'-workflow-wait.png')
        sign_in(reviewer,origin,'reviewer@nexus.local',password)
        navigate(reviewer,'Agent execution')
        rdetail=reviewer.locator('.live-detail')
        with workspace.factory() as db:
            reviewer_id=db.scalar(select(User.id).where(User.email=='reviewer@nexus.local'))
            assert reviewer_id!=author
        workflow_decision='reject' if outcome=='reject_workflow' else 'approve'
        decision_button='Reject checkpoint' if workflow_decision=='reject' else 'Approve checkpoint'
        expect(rdetail.get_by_role('button',name=decision_button,exact=True)).to_be_enabled()
        rdetail.get_by_role('button',name=decision_button,exact=True).click()
        review=reviewer.get_by_role('dialog')
        review.get_by_label('Operator / decision note',exact=True).fill('Independent workflow '+workflow_decision+' for synthetic rejection acceptance.')
        assert_dialog_reflows(review)
        capture_evidence(reviewer,prefix+'-workflow-review.png')
        with reviewer.expect_response(lambda r:r.url==origin+'/v1/agent-runs/'+rid+'/decision') as decided:
            review.get_by_role('button',name='Confirm '+workflow_decision,exact=True).click()
        assert decided.value.status==200
        aid=None
        if outcome=='reject_purchase':
            def pending_purchase(db):
                step=db.scalar(select(DurableStep).where(DurableStep.run_id==rid,DurableStep.position==3))
                action=db.get(Action,step.action_id) if step and step.action_id else None
                return action.id if action and action.status=='awaiting_approval' and step.result.get('status')=='awaiting_approval' else None
            aid=wait_read(workspace.factory,pending_purchase)
            navigate(reviewer,re.compile(r'^Human approvals'))
            reviewer.get_by_role('button',name='Review request',exact=True).click()
            expect(reviewer.get_by_text('Immutable SHA-256 fingerprint',exact=True)).to_be_visible()
            reviewer.locator('textarea[name="comment"]').fill('Independent rejection of this exact synthetic USD purchase.')
            assert_dialog_reflows(reviewer.get_by_role('dialog',name='Review requested action',exact=True))
            capture_evidence(reviewer,prefix+'-business-review.png')
            with reviewer.expect_response(lambda r:r.url.endswith('/decision') and '/approvals/' in r.url) as rejected:
                reviewer.get_by_role('button',name='Reject',exact=True).click()
            assert rejected.value.status==200 and rejected.value.json()['status']=='rejected'
        expected='rejected' if outcome=='reject_workflow' else 'failed'
        expect(detail.locator('header .live-state')).to_have_text(expected,timeout=35000)
        expect(detail).to_contain_text('rejected')
        outcome_message=('Workflow rejected by the reviewer. Later checkpoints will not run. Earlier completed steps remain recorded.' if outcome=='reject_workflow' else 'Business action rejected by the reviewer. That action was not sent. Earlier completed steps remain recorded. A new request needs a new review.')
        expect(detail.get_by_text(outcome_message,exact=True)).to_be_visible()
        expect(detail).not_to_contain_text('Inspect the affected step before retrying.')
        # Let the live OS worker continue; no fixture clock/poll writes.
        owner.wait_for_timeout(1200)
        with workspace.factory() as db:
            saved=db.get(DurableRun,rid)
            steps=list(db.scalars(select(DurableStep).where(DurableStep.run_id==rid).order_by(DurableStep.position)))
            actions=list(db.scalars(select(Action)));approvals=list(db.scalars(select(Approval)))
            events=list(db.scalars(select(Audit).order_by(Audit.created)))
            assert saved.payload_hash==workflow_hash and saved.status==expected
            assert steps[0].status==steps[1].status=='completed' and steps[4].status=='pending'
            review_events=[e for e in events if e.event=='agent_run.review_'+workflow_decision and e.detail.get('run_id')==rid]
            assert len(review_events)==1 and review_events[0].actor==reviewer_id
            purchase_events=[e for e in events if aid and e.action_id==aid]
            assert not any(e.event in ['execution.started','execution.verified'] for e in purchase_events)
            if aid:
                purchase=db.get(Action,aid)
                assert purchase.status=='rejected' and purchase.attempts==0 and steps[3].status=='rejected' and steps[2].status=='completed'
                assert purchase.envelope['arguments']==dict(supplier_id='SUP-DEMO-104',amount='12500.00',currency='USD',purpose=purpose)
                assert len(actions)==2 and len(approvals)==1
                approval=approvals[0];assert approval.action_id==aid and approval.status=='rejected' and approval.approver_id==reviewer_id
                assert approval.payload_hash==purchase.payload_hash
                rejects=[e for e in purchase_events if e.event=='approval.rejected'];assert len(rejects)==1 and rejects[0].actor==reviewer_id
                stopped=[e for e in events if e.event=='agent_run.action_stopped' and e.detail.get('run_id')==rid]
                assert len(stopped)==1
            else:
                assert len(actions)==1 and actions[0].envelope['action']=='supplier:read'
                assert not approvals and steps[2].status=='rejected' and steps[3].status=='pending' and not steps[3].action_id
            statuses=[step.status for step in steps]
            pevents=[e.event for e in purchase_events]
        with closing(ledger.connect()) as business:
            rows=business.execute('SELECT intent,payload FROM results').fetchall();calls=business.execute('SELECT intent FROM calls').fetchall()
        suppliers=[(i,json.loads(v)) for i,v in rows if json.loads(v)['state']=='found']
        purchases=[(i,json.loads(v)) for i,v in rows if json.loads(v)['state']=='created']
        assert len(suppliers)==len(rows)==len(calls)==ledger.count()==1 and not purchases
        assert not errors and owner.evaluate('document.documentElement.scrollWidth <= innerWidth')
        detail.get_by_text(outcome_message,exact=True).scroll_into_view_if_needed()
        capture_evidence(owner,prefix+'-final.png')
        record_testsuite_property('default_rejection.'+prefix,json.dumps({'outcome':outcome,'width':width,'theme':theme,'run_status':expected,'outcome_explanation':outcome_message,'workflow_decision':workflow_decision,'workflow_review_events':len(review_events),'independent_reviewer':True,'checkpoints':5,'step_statuses':statuses,'purchase_actions':int(bool(aid)),'purchase_approval_records':len(approvals),'purchase_status':'rejected' if aid else 'not_admitted','purchase_attempts':0,'supplier_results':len(suppliers),'purchase_results':0,'total_mock_calls':len(calls),'purchase_audit_events':pevents,'page_errors':errors},sort_keys=True))
        browser.close()
