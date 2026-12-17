"""Deliberately stale list delivery plus a separate operator pause;explicit keyboard refresh/review before cancellation.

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
from test_governed_purchase import workspace,capture_evidence


def sign_in(page,origin,email,password):
    page.goto(origin)
    type_keyboard(page,page.locator('input[name="email"]'),email)
    type_keyboard(page,page.locator('input[name="password"]'),password)
    tab_to(page,page.get_by_role('button',name='Sign in to workspace',exact=True));page.keyboard.press('Enter')
    expect(page.get_by_role('link',name='AI command center',exact=True)).to_be_visible()


def navigate(page,name):
    menu=page.get_by_role('button',name='Open navigation',exact=True)
    if menu.is_visible():tab_to(page,menu);page.keyboard.press('Enter')
    link=page.get_by_role('link',name=name,exact=isinstance(name,str));tab_to(page,link);page.keyboard.press('Enter')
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


def tab_to(page,target,limit=70):
    for i in range(limit):
        if target.evaluate('(el)=>el===document.activeElement'):return i
        page.keyboard.press('Tab')
    raise AssertionError('Keyboard did not reach the target within the bounded traversal')


def type_keyboard(page,target,text):
    tab_to(page,target)
    page.keyboard.press('Control+A');page.keyboard.insert_text(text)


def native_choice(page,target,label):
    expect(target.get_by_role("option",name=label,exact=True)).to_have_count(1)
    tab_to(page,target)
    trace=[]
    page.keyboard.press('Home')
    for _ in range(target.locator('option').count()+2):
        current=target.locator('option:checked').inner_text();trace.append(current)
        if current==label:break
        page.keyboard.press('ArrowDown')
    else:raise AssertionError(f'Native keyboard selection never reached {label}: {trace}')
    page.keyboard.press('Tab')
    expect(target.locator('option:checked')).to_have_text(label)
    return {'target':label,'observed_choices':trace,'confirmed_after_tab':True}



def assert_dialog_reflows(dialog):
    state=dialog.evaluate("""el=>{const r=el.getBoundingClientRect();return {viewport:innerWidth,documentWidth:document.documentElement.scrollWidth,left:r.left,right:r.right,clientWidth:el.clientWidth,scrollWidth:el.scrollWidth,surfaces:[...el.querySelectorAll('.dialog-body,.ops-dialog-body,form,.review-controls')].filter(x=>x.clientWidth>0).map(x=>({clientWidth:x.clientWidth,scrollWidth:x.scrollWidth}))}}""")
    assert state['documentWidth']<=state['viewport']+1 and state['left']>=-1 and state['right']<=state['viewport']+1,state
    assert state['scrollWidth']<=state['clientWidth']+1 and all(s['scrollWidth']<=s['clientWidth']+1 for s in state['surfaces']),state


@pytest.mark.parametrize('theme',['light','dark'])
@pytest.mark.parametrize('width',[320,1440])
@pytest.mark.parametrize('outcome',['cancel_pending'])
def test_keyboard_stale_cancel_requires_fresh_review(workspace,width,theme,outcome,record_testsuite_property):
    origin,password,ledger,_,_=workspace
    prefix=f'keyboard-stop-{outcome}-{width}-{theme}'
    purpose='Synthetic default procurement rejection acceptance'
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        owner=browser.new_page(viewport={'width':width,'height':1000})
        reviewer=browser.new_page(viewport={'width':width,'height':1000})
        peer=browser.new_page(viewport={'width':width,'height':1000})
        errors=[]
        for page in [owner,reviewer,peer]:
            page.add_init_script("localStorage.setItem('nexus.appearance','"+theme+"')")
            page.on('pageerror',lambda e:errors.append(str(e)))
        sign_in(owner,origin,'owner@nexus.local',password)
        navigate(owner,'Agent execution')
        tab_to(owner,owner.get_by_role('button',name='Start durable run',exact=True));owner.keyboard.press('Enter')
        form=owner.get_by_role('dialog',name='Start a persisted agent run',exact=True)
        native_choice(owner,form.get_by_role('combobox',name='Workflow',exact=True),'Supervised procurement')
        native_choice(owner,form.get_by_role('combobox',name='Active requesting agent',exact=True),'Procurement Atlas')
        native_choice(owner,form.get_by_role('combobox',name='Supplier reference',exact=True),'SUP-DEMO-104')
        type_keyboard(owner,form.get_by_label('Amount USD',exact=True),'12500.00')
        type_keyboard(owner,form.get_by_role('textbox',name='Purchase purpose',exact=True),purpose)
        expect(form).to_contain_text('Supplier lookup → independent workflow review')
        assert_dialog_reflows(form)
        capture_evidence(owner,prefix+'-create.png')
        with owner.expect_response(lambda r:r.url==origin+'/v1/agent-runs' and r.request.method=='POST') as created:
            tab_to(owner,form.get_by_role('button',name='Create and queue run',exact=True));owner.keyboard.press('Enter')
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
        tab_to(reviewer,rdetail.get_by_role('button',name=decision_button,exact=True));reviewer.keyboard.press('Enter')
        review=reviewer.get_by_role('dialog')
        type_keyboard(reviewer,review.get_by_label('Operator / decision note',exact=True),'Independent workflow '+workflow_decision+' for synthetic keyboard-stop acceptance.')
        assert_dialog_reflows(review)
        capture_evidence(reviewer,prefix+'-workflow-review.png')
        with reviewer.expect_response(lambda r:r.url==origin+'/v1/agent-runs/'+rid+'/decision') as decided:
            tab_to(reviewer,review.get_by_role('button',name='Confirm '+workflow_decision,exact=True));reviewer.keyboard.press('Enter')
        assert decided.value.status==200
        cancel_attempts=[]
        aid=None
        if outcome in ['reject_purchase','cancel_pending']:
            def pending_purchase(db):
                step=db.scalar(select(DurableStep).where(DurableStep.run_id==rid,DurableStep.position==3))
                action=db.get(Action,step.action_id) if step and step.action_id else None
                return action.id if action and action.status=='awaiting_approval' and step.result.get('status')=='awaiting_approval' else None
            aid=wait_read(workspace.factory,pending_purchase)
            if outcome=='cancel_pending':
                expect(detail.locator('header .live-state')).to_have_text('waiting action',timeout=35000)
                sign_in(peer,origin,'owner@nexus.local',password)
                navigate(peer,'Agent execution')
                peer_detail=peer.locator('.live-detail')
                with owner.expect_response(lambda response:response.url.startswith(origin+'/v1/agent-runs?') and response.request.method=='GET') as refreshed:
                    tab_to(owner,owner.get_by_role('button',name='Refresh runs',exact=True));owner.keyboard.press('Enter')
                snapshot=refreshed.value.json();snapshot_run=next(x for x in snapshot['items'] if x['id']==rid)
                assert snapshot_run['status']=='waiting_action'
                stale_version=snapshot_run['version'];stale_reads=[];delivery={'stale':True}
                def stale_list_delivery(route):
                    assert route.request.method=='GET'
                    response=route.fetch();assert response.status==200
                    if delivery['stale']:
                        live=next(x for x in response.json()['items'] if x['id']==rid)
                        stale_reads.append(dict(live_version=live['version'],delivered_version=stale_version))
                        route.fulfill(status=200,json=snapshot)
                    else:route.fulfill(response=response)
                owner.route('**/v1/agent-runs?*',stale_list_delivery)
                for confirmation in range(2):
                    tab_to(owner,detail.get_by_role('button',name='Cancel',exact=True));owner.keyboard.press('Enter')
                    cancel=owner.get_by_role('dialog')
                    expect(cancel).to_contain_text('Cancel future checkpoints.')
                    type_keyboard(owner,cancel.get_by_label('Operator / decision note',exact=True),'Cancel the pending synthetic purchase before independent purchase approval.')
                    assert_dialog_reflows(cancel);capture_evidence(owner,prefix+'-cancel-review-'+str(confirmation)+'.png')
                    expect(cancel).to_contain_text('version '+str(stale_version if confirmation==0 else pause_version)+'.')
                    if confirmation==0:
                        expect(peer_detail.locator('header .live-state')).to_have_text('waiting action')
                        tab_to(peer,peer_detail.get_by_role('button',name='Pause',exact=True));peer.keyboard.press('Enter')
                        pause=peer.get_by_role('dialog')
                        type_keyboard(peer,pause.get_by_label('Operator / decision note',exact=True),'A separate operator pauses this synthetic run while a cancellation review is open.')
                        with peer.expect_response(lambda response:response.url==origin+'/v1/agent-runs/'+rid+'/control') as paused:
                            tab_to(peer,pause.get_by_role('button',name='Confirm pause',exact=True));peer.keyboard.press('Enter')
                        assert paused.value.status==200 and paused.value.json()['status']=='paused'
                        pause_version=paused.value.json()['version'];assert pause_version==stale_version+1
                        # Read-only list delivery is explicitly stale;no command payload or product clock is changed.
                        with owner.expect_response(lambda response:response.url.startswith(origin+'/v1/agent-runs?') and response.request.method=='GET'):
                            owner.wait_for_timeout(3500)
                        assert any(x['live_version']==pause_version and x['delivered_version']==stale_version for x in stale_reads)
                        expect(cancel).to_contain_text('version '+str(stale_version)+'.')
                    with owner.expect_response(lambda response:response.url==origin+'/v1/agent-runs/'+rid+'/control') as cancelled:
                        tab_to(owner,cancel.get_by_role('button',name='Confirm cancel',exact=True));owner.keyboard.press('Enter')
                    response=cancelled.value;body=response.json()
                    cancel_attempts.append(dict(status=response.status,error_code=body['error'].get('code') if isinstance(body.get('error'),dict) else None,expected_version=response.request.post_data_json['expected_version']))
                    record_testsuite_property('cancel_response.'+prefix+'.'+str(confirmation),json.dumps(cancel_attempts[-1],sort_keys=True))
                    if response.status==200:
                        assert confirmation==1 and body['version']==pause_version+1 and cancel_attempts[0]['error_code']=='STALE_VERSION'
                        assert body['status']=='cancelled'
                        break
                    assert confirmation==0 and response.status==409 and body['error']['code']=='STALE_VERSION',cancel_attempts
                    expect(cancel.get_by_role('alert')).to_contain_text('Refresh before acting.')
                    with workspace.factory() as db:
                        pending=db.get(Action,aid);saved=db.get(DurableRun,rid)
                        assert pending.status=='awaiting_approval' and pending.attempts==0 and saved.cancel_requested==0 and saved.status=='paused' and saved.version==pause_version
                        assert len(list(db.scalars(select(Audit).where(Audit.event=='agent_run.pause'))))==1
                        assert not list(db.scalars(select(Audit).where(Audit.event=='agent_run.cancel')))
                    assert ledger.count()==1
                    capture_evidence(owner,prefix+'-stale-cancel.png')
                    delivery['stale']=False
                    tab_to(owner,cancel.get_by_role('button',name='Keep current state',exact=True));owner.keyboard.press('Enter')
                    with owner.expect_response(lambda response:'/v1/agent-runs' in response.url and response.request.method=='GET'):
                        tab_to(owner,owner.get_by_role('button',name='Refresh runs',exact=True));owner.keyboard.press('Enter')
                    expect(detail.locator('header .live-state')).to_have_text('paused')
                else:raise AssertionError('Cancellation did not succeed after bounded explicit refresh/review')
            else:
                navigate(reviewer,re.compile(r'^Human approvals'))
                tab_to(reviewer,reviewer.get_by_role('button',name='Review request',exact=True));reviewer.keyboard.press('Enter')
                expect(reviewer.get_by_text('Immutable SHA-256 fingerprint',exact=True)).to_be_visible()
                type_keyboard(reviewer,reviewer.locator('textarea[name="comment"]'),'Independent keyboard rejection of this exact synthetic USD purchase.')
                assert_dialog_reflows(reviewer.get_by_role('dialog',name='Review requested action',exact=True))
                capture_evidence(reviewer,prefix+'-business-review.png')
                with reviewer.expect_response(lambda r:r.url.endswith('/decision') and '/approvals/' in r.url) as rejected:
                    tab_to(reviewer,reviewer.get_by_role('button',name='Reject',exact=True));reviewer.keyboard.press('Enter')
                assert rejected.value.status==200 and rejected.value.json()['status']=='rejected'
        expected={'reject_workflow':'rejected','reject_purchase':'failed','cancel_pending':'cancelled'}[outcome]
        expect(detail.locator('header .live-state')).to_have_text(expected,timeout=35000)
        if outcome!='cancel_pending':expect(detail).to_contain_text('rejected')
        outcome_message=('Workflow rejected by the reviewer. Later checkpoints will not run. Earlier completed steps remain recorded.' if outcome=='reject_workflow' else 'Business action rejected by the reviewer. That action was not sent. Earlier completed steps remain recorded. A new request needs a new review.')
        if outcome=='cancel_pending':outcome_message='Cancellation requested. Dispatched or uncertain effects must finish or be reconciled; cancellation cannot undo them.'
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
            assert steps[0].status==steps[1].status=='completed' and steps[4].status==('cancelled' if outcome=='cancel_pending' else 'pending')
            review_events=[e for e in events if e.event=='agent_run.review_'+workflow_decision and e.detail.get('run_id')==rid]
            assert len(review_events)==1 and review_events[0].actor==reviewer_id
            purchase_events=[e for e in events if aid and e.action_id==aid]
            assert not any(e.event in ['execution.started','execution.verified'] for e in purchase_events)
            if aid:
                purchase=db.get(Action,aid)
                assert purchase.status==('cancelled' if outcome=='cancel_pending' else 'rejected') and purchase.attempts==0 and steps[3].status==purchase.status and steps[2].status=='completed'
                assert purchase.envelope['arguments']==dict(supplier_id='SUP-DEMO-104',amount='12500.00',currency='USD',purpose=purpose)
                assert len(actions)==2 and len(approvals)==1
                approval=approvals[0];assert approval.action_id==aid and approval.status==purchase.status and approval.approver_id==(None if outcome=='cancel_pending' else reviewer_id)
                assert approval.payload_hash==purchase.payload_hash
                if outcome=='cancel_pending':
                    cancels=[e for e in events if e.event=='agent_run.cancel' and e.detail.get('run_id')==rid]
                    assert len(cancels)==1 and cancels[0].actor==author and saved.cancel_requested==1
                    assert not any(e.event in ['approval.approved','approval.rejected'] for e in purchase_events)
                else:
                    rejects=[e for e in purchase_events if e.event=='approval.rejected'];assert len(rejects)==1 and rejects[0].actor==reviewer_id
                    stopped=[e for e in events if e.event=='agent_run.action_stopped' and e.detail.get('run_id')==rid];assert len(stopped)==1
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
        message=detail.get_by_text(outcome_message,exact=True)
        def settle():
            owner.wait_for_function("""()=>new Promise(resolve=>{let last=scrollY,stable=0;function tick(){if(Math.abs(scrollY-last)<.1)stable++;else stable=0;last=scrollY;if(stable>=12)resolve(true);else requestAnimationFrame(tick)}requestAnimationFrame(tick)})""",timeout=5000)
        owner.keyboard.press('Control+Home');settle()
        for _ in range(90):
            frame=message.evaluate('el=>({top:el.getBoundingClientRect().top,bottom:el.getBoundingClientRect().bottom,height:innerHeight,scrollY})')
            if frame['top']>=20 and frame['bottom']<=frame['height']-20:break
            owner.keyboard.press('PageDown' if frame['top']>frame['height']-40 else 'ArrowDown' if frame['bottom']>frame['height']-20 else 'ArrowUp');settle()
        else:raise AssertionError('Keyboard could not reveal the outcome explanation: '+str(frame))
        capture_evidence(owner,prefix+'-final.png')
        record_testsuite_property('keyboard_stop.'+prefix,json.dumps({'deliberate_stale_list_delivery':stale_reads,'initial_version':stale_version,'peer_pause_version':pause_version,'final_version':pause_version+1,'peer_operator_session':'Separate authenticated owner session;workflow reviewer remains a different user','command_payload_interception':False,'database_clock_or_worker_behavior_patched':False,'cancel_confirmation_attempts':cancel_attempts,'outcome':outcome,'width':width,'theme':theme,'run_status':expected,'outcome_explanation':outcome_message,'workflow_decision':workflow_decision,'workflow_review_events':len(review_events),'independent_reviewer':True,'checkpoints':5,'step_statuses':statuses,'purchase_actions':int(bool(aid)),'purchase_approval_records':len(approvals),'purchase_status':('cancelled' if outcome=='cancel_pending' else 'rejected') if aid else 'not_admitted','purchase_attempts':0,'supplier_results':len(suppliers),'purchase_results':0,'total_mock_calls':len(calls),'purchase_audit_events':pevents,'page_errors':errors,'settled_message_frame':frame,'interaction_scope':'Local sign-in/navigation and all form/review/control input through page.keyboard only; app-managed focus included. Read-only DOM/SQL observations. No human/screen-reader/full accessibility acceptance.'},sort_keys=True))
        browser.close()
