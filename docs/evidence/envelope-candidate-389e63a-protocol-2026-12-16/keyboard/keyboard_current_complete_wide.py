"""Bounded keyboard operation of default procurement creation/review dialogs.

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



def narrow_layout(page,dialog,label,checks):
    state=dialog.evaluate("""el=>{const r=el.getBoundingClientRect();return {viewport:innerWidth,documentWidth:document.documentElement.scrollWidth,dialog:{left:r.left,right:r.right,width:r.width,clientWidth:el.clientWidth,scrollWidth:el.scrollWidth},surfaces:[...el.querySelectorAll('.ops-dialog-body,.dialog-body,form,footer,.review-controls,.hash')].filter(x=>x.clientWidth>0).map(x=>({tag:x.tagName,classes:x.className,clientWidth:x.clientWidth,scrollWidth:x.scrollWidth}))}}""")
    checks.append({'stage':label,**state})
    assert state['documentWidth']<=state['viewport']+1,('document horizontal overflow',label,state)
    assert state['dialog']['left']>=-1 and state['dialog']['right']<=state['viewport']+1,('dialog outside narrow viewport',label,state)
    assert state['dialog']['scrollWidth']<=state['dialog']['clientWidth']+1,('dialog horizontal overflow',label,state)
    assert all(x['scrollWidth']<=x['clientWidth']+1 for x in state['surfaces']),('form/control surface horizontal overflow',label,state)


def native_focus_samples(page,dialog,prefix,samples):
    target=dialog.locator('input[type="datetime-local"]');tab_to(page,target)
    for slot in range(8):
        state=target.evaluate("""el=>{const s=getComputedStyle(el),r=el.getBoundingClientRect();return {active:el===document.activeElement,documentHasFocus:document.hasFocus(),focus:el.matches(':focus'),focusWithin:el.matches(':focus-within'),focusVisible:el.matches(':focus-visible'),outlineStyle:s.outlineStyle,outlineWidth:s.outlineWidth,outlineColor:s.outlineColor,boxShadow:s.boxShadow,left:r.left,right:r.right,top:r.top,bottom:r.bottom,valueEmpty:el.value===''}}""")
        if not state['active']:break
        samples.append({'tab_slot':slot,**state})
        if slot in [0,2,4]:capture_evidence(page,prefix+'-native-slot-'+str(slot)+'.png')
        page.keyboard.press('Tab')
    assert samples and all(x['valueEmpty'] for x in samples),'Tab-only sampling must not schedule a future purchase'


def semantic_controls(page,label,requirements,checks):
    """Read Chromium AX roles/names only; no DOM mutation or assistive-technology claim."""
    session=page.context.new_cdp_session(page)
    try:nodes=session.send('Accessibility.getFullAXTree')['nodes']
    finally:session.detach()
    observed=[]
    for role,name,required in requirements:
        matches=[n for n in nodes if not n.get('ignored') and n.get('role',{}).get('value')==role and n.get('name',{}).get('value')==name]
        assert len(matches)==1,(label,role,name,'not uniquely exposed in Chromium accessibility tree')
        properties={p['name']:p.get('value',{}).get('value') for p in matches[0].get('properties',[])}
        if required:assert properties.get('required') is True,(label,role,name,'required state not exposed')
        observed.append({'role':role,'name':name,'required':properties.get('required'),'disabled':properties.get('disabled'),'modal':properties.get('modal')})
    checks.append({'stage':label,'controls':observed,'source':'Chromium Accessibility.getFullAXTree, selected exact names/roles; other nodes and values withheld','scope':'Browser semantics prerequisite only; no spoken announcement, reading order, virtual cursor or actual screen-reader acceptance.'})


def check_dialog(page,dialog,trigger,label,checks):
    expect(dialog).to_be_visible()
    assert dialog.evaluate('(el)=>el.contains(document.activeElement)')
    steps=[]
    for key in ['Tab']*24+['Shift+Tab']*24:
        page.keyboard.press(key)
        state=dialog.evaluate("""el=>({inside:el.contains(document.activeElement),documentHasFocus:document.hasFocus(),tag:document.activeElement.tagName,label:document.activeElement.getAttribute('aria-label')||document.activeElement.closest('label')?.innerText||document.activeElement.textContent?.slice(0,100),focusVisible:document.activeElement.matches(':focus-visible'),outlineStyle:getComputedStyle(document.activeElement).outlineStyle,outlineWidth:getComputedStyle(document.activeElement).outlineWidth,boxShadow:getComputedStyle(document.activeElement).boxShadow})""")
        assert state['inside'] or (state['tag']=='BODY' and not state['documentHasFocus']),f'Background page focus escaped the {label} dialog: {state}'
        if steps and not steps[-1]['inside'] and steps[-1]['key']==key:assert state['inside'],'Next same-direction Tab must return from browser chrome to dialog'
        steps.append({'key':key,**state})
    if not dialog.evaluate('(el)=>el.contains(document.activeElement)'):
        page.keyboard.press('Tab');assert dialog.evaluate('(el)=>el.contains(document.activeElement)')
    page.keyboard.press('Escape')
    expect(dialog).to_have_count(0);expect(trigger).to_be_focused()
    checks.append({'dialog':label,'initial_focus_inside':True,'browser_chrome_boundaries':sum(not x['inside'] for x in steps),'background_controls_focused':False,'tab_steps':steps,'escape_closed':True,'escape_restored_trigger':True})
    page.keyboard.press('Enter');expect(dialog).to_be_visible()


@pytest.mark.parametrize('theme',['light','dark'])
@pytest.mark.parametrize('width',[1440])
@pytest.mark.parametrize('outcome',['complete'])
def test_default_procurement_complete_keyboard_route(workspace,width,theme,outcome,record_testsuite_property):
    origin,password,ledger,_,_=workspace
    prefix=f'keyboard-route-{width}-{theme}';keyboard_checks=[];keyboard_choices=[];semantic_checks=[];layout_checks=[];native_samples=[]
    purpose='Synthetic current-candidate keyboard and browser semantics acceptance'
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        owner=browser.new_page(viewport={'width':width,'height':800})
        reviewer=browser.new_page(viewport={'width':width,'height':800})
        errors=[]
        for page in [owner,reviewer]:
            page.add_init_script("localStorage.setItem('nexus.appearance','"+theme+"')")
            page.on('pageerror',lambda e:errors.append(str(e)))
        sign_in(owner,origin,'owner@nexus.local',password)
        navigate(owner,'Agent execution')
        tab_to(owner,owner.get_by_role('button',name='Start durable run',exact=True))
        expect(owner.get_by_role('button',name='Start durable run',exact=True)).to_be_focused()
        owner.keyboard.press('Enter')
        form=owner.get_by_role('dialog',name='Start a persisted agent run',exact=True)
        check_dialog(owner,form,owner.get_by_role('button',name='Start durable run',exact=True),'creation',keyboard_checks)
        native_focus_samples(owner,form,prefix,native_samples)
        keyboard_choices.append(native_choice(owner,form.get_by_role('combobox',name='Workflow',exact=True),'Supervised procurement'))
        keyboard_choices.append(native_choice(owner,form.get_by_role('combobox',name='Active requesting agent',exact=True),'Procurement Atlas'))
        keyboard_choices.append(native_choice(owner,form.get_by_role('combobox',name='Supplier reference',exact=True),'SUP-DEMO-104'))
        type_keyboard(owner,form.get_by_label('Amount USD',exact=True),'12500.00')
        type_keyboard(owner,form.get_by_role('textbox',name='Purchase purpose',exact=True),purpose)
        expect(form).to_contain_text('Supplier lookup → independent workflow review')
        semantic_controls(owner,'creation',[('dialog','Start a persisted agent run',False),('combobox','Workflow',False),('combobox','Active requesting agent',False),('combobox','Supplier reference',False),('textbox','Amount USD',True),('textbox','Purchase purpose',True),('button','Create and queue run',False)],semantic_checks)
        narrow_layout(owner,form,'creation',layout_checks)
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
        expect(rdetail.get_by_role('button',name='Approve checkpoint',exact=True)).to_be_enabled()
        review_trigger=rdetail.get_by_role('button',name='Approve checkpoint',exact=True)
        tab_to(reviewer,review_trigger);reviewer.keyboard.press('Enter')
        review=reviewer.get_by_role('dialog')
        check_dialog(reviewer,review,review_trigger,'workflow_review',keyboard_checks)
        type_keyboard(reviewer,review.get_by_label('Operator / decision note',exact=True),'Independent keyboard review of default supervised workflow.')
        semantic_controls(reviewer,'workflow_review',[('textbox','Operator / decision note',True),('button','Confirm approve',False),('button','Close runtime dialog',False)],semantic_checks)
        narrow_layout(reviewer,review,'workflow_review',layout_checks)
        capture_evidence(reviewer,prefix+'-workflow-review.png')
        with reviewer.expect_response(lambda r:r.url==origin+'/v1/agent-runs/'+rid+'/decision') as decided:
            tab_to(reviewer,review.get_by_role('button',name='Confirm approve',exact=True));reviewer.keyboard.press('Enter')
        assert decided.value.status==200
        def pending_purchase(db):
            step=db.scalar(select(DurableStep).where(DurableStep.run_id==rid,DurableStep.position==3))
            action=db.get(Action,step.action_id) if step and step.action_id else None
            return action.id if action and action.status=='awaiting_approval' and step.result.get('status')=='awaiting_approval' else None
        aid=wait_read(workspace.factory,pending_purchase)
        with workspace.factory() as db:
            approval=db.scalar(select(Approval).where(Approval.action_id==aid));approval_id=approval.id
            checkpoint=db.scalar(select(DurableStep).where(DurableStep.run_id==rid,DurableStep.position==2))
            reviewer_id=checkpoint.result['reviewer_id'];assert reviewer_id!=author
        assert ledger.count()==1
        navigate(reviewer,re.compile(r'^Human approvals'))
        tab_to(reviewer,reviewer.get_by_role('button',name='Review request',exact=True));reviewer.keyboard.press('Enter')
        business=reviewer.get_by_role('dialog',name='Review requested action',exact=True)
        check_dialog(reviewer,business,reviewer.get_by_role('button',name='Review request',exact=True),'business_review',keyboard_checks)
        semantic_controls(reviewer,'business_review',[('dialog','Review requested action',False),('textbox','Decision note',True),('button','Approve action',False),('button','Reject',False)],semantic_checks)
        expect(reviewer.get_by_text('Immutable SHA-256 fingerprint',exact=True)).to_be_visible()
        type_keyboard(reviewer,reviewer.locator('textarea[name="comment"]'),'Independent keyboard review of the exact synthetic USD purchase.')
        narrow_layout(reviewer,business,'business_review',layout_checks)
        capture_evidence(reviewer,prefix+'-business-review.png')
        with reviewer.expect_response(lambda r:r.url.endswith('/decision') and '/approvals/' in r.url) as approved:
            tab_to(reviewer,reviewer.get_by_role('button',name='Approve action',exact=True));reviewer.keyboard.press('Enter')
        assert approved.value.status==200
        expected='succeeded'
        expect(detail.locator('header .live-state')).to_have_text(expected,timeout=35000)
        with workspace.factory() as db:
            saved=db.get(DurableRun,rid);purchase=db.get(Action,aid);approval=db.get(Approval,approval_id)
            steps=list(db.scalars(select(DurableStep).where(DurableStep.run_id==rid).order_by(DurableStep.position)))
            events=list(db.scalars(select(Audit).order_by(Audit.created)))
            assert saved.payload_hash==workflow_hash and saved.status==expected
            assert purchase.envelope['arguments']==dict(supplier_id='SUP-DEMO-104',amount='12500.00',currency='USD',purpose=purpose)
            pevents=[e.event for e in events if e.action_id==aid]
            workflow_reviews=[e for e in events if e.event=='agent_run.review_approve' and e.detail.get('run_id')==rid]
            assert len(workflow_reviews)==1 and workflow_reviews[0].actor==reviewer_id
            if outcome=='complete':
                assert saved.cursor==5 and all(s.status=='completed' for s in steps)
                assert purchase.status=='verified' and purchase.attempts==1 and approval.status=='approved' and approval.approver_id==reviewer_id
                assert pevents.count('execution.started')==pevents.count('execution.verified')==pevents.count('approval.approved')==1
            else:
                assert purchase.status=='cancelled' and approval.status=='cancelled' and purchase.attempts==0
                assert 'execution.started' not in pevents and 'execution.verified' not in pevents
                assert steps[4].status=='cancelled'
        with closing(ledger.connect()) as business:
            rows=business.execute('SELECT intent,payload FROM results').fetchall();calls=business.execute('SELECT intent FROM calls').fetchall()
        purchases=[(i,json.loads(v)) for i,v in rows if json.loads(v)['state']=='created']
        suppliers=[(i,json.loads(v)) for i,v in rows if json.loads(v)['state']=='found']
        assert len(suppliers)==1 and len(purchases)==(1 if outcome=='complete' else 0)
        assert len(rows)==len(calls)==ledger.count()==(2 if outcome=='complete' else 1)
        if purchases:assert purchases[0][0]==aid and purchases[0][1]['amount']=='12500.00'
        assert not errors and owner.evaluate('document.documentElement.scrollWidth <= innerWidth')
        final_header=detail.locator('header')
        def settle():
            owner.wait_for_function("""()=>new Promise(resolve=>{let last=scrollY,stable=0;function tick(){if(Math.abs(scrollY-last)<.1)stable++;else stable=0;last=scrollY;if(stable>=12)resolve(true);else requestAnimationFrame(tick)}requestAnimationFrame(tick)})""",timeout=5000)
        owner.keyboard.press('Control+Home');settle()
        for _ in range(90):
            final_frame=final_header.evaluate('el=>({top:el.getBoundingClientRect().top,bottom:el.getBoundingClientRect().bottom,height:innerHeight,scrollY})')
            if final_frame['top']>=130 and final_frame['bottom']<=780:break
            owner.keyboard.press('PageDown' if final_frame['top']>800 else 'ArrowDown' if final_frame['bottom']>780 else 'ArrowUp');settle()
        else:raise AssertionError('Settled keyboard input did not reveal final header: '+str(final_frame))
        capture_evidence(owner,prefix+'-final.png')
        assert final_frame==final_header.evaluate('el=>({top:el.getBoundingClientRect().top,bottom:el.getBoundingClientRect().bottom,height:innerHeight,scrollY})')
        record_testsuite_property('complete_keyboard_route.'+prefix,json.dumps({'outcome':outcome,'settled_final_frame':final_frame,'keyboard_dialog_checks':keyboard_checks,'browser_semantic_checks':semantic_checks,'narrow_layout_checks':layout_checks,'native_focus_samples':native_samples,'browser_version':browser.version,'css_viewport_only_not_actual_zoom':True,'viewport_height':800,'keyboard_choices':keyboard_choices,'width':width,'theme':theme,'run_status':expected,'checkpoints':5,'workflow_review_events':len(workflow_reviews),'independent_reviewer':reviewer_id!=author,'business_status':purchase.status,'purchase_attempts':purchase.attempts,'supplier_results':len(suppliers),'purchase_results':len(purchases),'total_mock_calls':len(calls),'purchase_audit_events':pevents,'page_errors':errors,'interaction_scope':'From navigation to local sign-in onward: page keyboard Tab/Shift+Tab, native arrows, Space/Enter/Escape and keyboard text insertion only; no locator focus/click/fill/select/scroll. Read-only DOM/AX/SQL observations. App-managed initial/route/dialog focus is included; Chromium automation is not a human or screen-reader assessment.'},sort_keys=True))
        browser.close()
