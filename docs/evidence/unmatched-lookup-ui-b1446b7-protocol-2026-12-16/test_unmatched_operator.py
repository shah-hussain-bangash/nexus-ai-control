"""Direct-action uncertain/recovered path with page.keyboard input and read-only evidence."""
import json,os,re,time
from contextlib import closing
import pytest
from playwright.sync_api import expect,sync_playwright
from sqlalchemy import select
from nexus.db import Action,Approval,Audit
import test_governed_purchase as fixture_module
from test_governed_purchase import workspace,capture_evidence
from keyboard_helpers import sign_in,navigate,tab_to,type_keyboard,native_choice

def stored(ledger):
    with closing(ledger.connect()) as db:return db.execute('SELECT intent,payload FROM results ORDER BY intent').fetchall(),db.execute('SELECT id,intent FROM calls ORDER BY id').fetchall()

def enter(page,target):
    tab_to(page,target);expect(target).to_be_focused();page.keyboard.press('Enter')

@pytest.fixture
def capture_api(monkeypatch):
    original=fixture_module.create_app
    state=dict(lookups=[])
    def create(*args,**kwargs):
        app=original(*args,**kwargs)
        lookup=app.state.connector.lookup
        def first_missing(intent,envelope=None):
            state['lookups'].append(intent)
            if len(state['lookups'])==1:return None
            return lookup(intent,envelope)
        # Explicit API-side synthetic lookup fixture; owned OS worker is untouched.
        app.state.connector.lookup=first_missing
        return app
    monkeypatch.setattr(fixture_module,'create_app',create)
    return state

@pytest.fixture
def unmatched_workspace(capture_api,workspace):
    return workspace,capture_api

@pytest.mark.parametrize('width',[320,1440])
@pytest.mark.parametrize('theme',['light','dark'])
def test_keyboard_unmatched_then_recovered(unmatched_workspace,width,theme,record_testsuite_property):
    workspace,lookup_state=unmatched_workspace
    origin,password,ledger,_,_=workspace;purpose='Synthetic keyboard operator recovery';errors=[];choices=[];prefix=f'unmatched-operator-{width}-{theme}'
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        try:
            owner,reviewer,auditor=[browser.new_page(viewport=dict(width=width,height=1000)) for _ in range(3)]
            for page in [owner,reviewer,auditor]:
                page.add_init_script("localStorage.setItem('nexus.appearance','"+theme+"')")
                page.on('pageerror',lambda e:errors.append(str(e)))
            sign_in(owner,origin,'owner@nexus.local',password)
            enter(owner,owner.get_by_role('button',name='Run governed action',exact=True));form=owner.get_by_role('dialog',name='Run a governed action',exact=True)
            choices.append(native_choice(owner,form.locator('select[name="agent"]'),'Procurement Atlas'))
            choices.append(native_choice(owner,form.locator('select[name="tool"]'),'Purchase requests'))
            type_keyboard(owner,form.locator('input[name="amount"]'),'12500.00');type_keyboard(owner,form.locator('input[name="purpose"]'),purpose)
            tab_to(owner,form.locator('details.simulation summary'));owner.keyboard.press('Space')
            choices.append(native_choice(owner,form.locator('select[name="simulation"]'),'Timeout after commit (unknown outcome)'))
            with owner.expect_response(lambda r:r.url==origin+'/v1/console/actions' and r.request.method=='POST') as admitted:enter(owner,form.get_by_role('button',name='Submit for policy evaluation',exact=True))
            assert admitted.value.status==202;action=admitted.value.json();assert action['status']=='awaiting_approval';aid=action['id'];ref='ACT-'+aid[:8].upper();assert ledger.count()==0
            enter(owner,owner.get_by_role('button',name='Review request',exact=True));expect(owner.get_by_role('button',name='Approve action',exact=True)).to_be_disabled();owner.keyboard.press('Escape')
            expect(owner.get_by_role('dialog')).to_have_count(0);expect(owner.get_by_role('button',name='Review request',exact=True)).to_be_focused()
            sign_in(reviewer,origin,'reviewer@nexus.local',password);navigate(reviewer,re.compile(r'^Human approvals'));enter(reviewer,reviewer.get_by_role('button',name='Review request',exact=True));type_keyboard(reviewer,reviewer.locator('textarea[name="comment"]'),'Independent keyboard review of exact uncertain purchase')
            with reviewer.expect_response(lambda r:r.url.endswith('/decision') and r.request.method=='POST') as approved:enter(reviewer,reviewer.get_by_role('button',name='Approve action',exact=True))
            assert approved.value.status==200
            navigate(owner,'Execution ledger');row=owner.get_by_role('row').filter(has_text=ref);refreshes=0;deadline=time.monotonic()+35
            while not (row.count() and 'Outcome Unknown' in row.inner_text()):
                assert time.monotonic()<deadline,'Keyboard-refreshed history did not reach the stored uncertain result'
                refresh=owner.get_by_role('button',name='Refresh action history',exact=True);expect(refresh).to_be_enabled();enter(owner,refresh);refreshes+=1;owner.wait_for_timeout(180)
            expect(row).to_contain_text('Outcome Unknown')
            with workspace.factory() as db:
                saved=db.get(Action,aid);approval=db.scalar(select(Approval).where(Approval.action_id==aid));fingerprint=saved.payload_hash;args=saved.envelope['arguments'];events={(e.id,e.event) for e in db.scalars(select(Audit).where(Audit.action_id==aid))};assert saved.attempts==1 and approval.status=='approved' and approval.approver_id!=saved.requester_id and approval.payload_hash==fingerprint
            assert args==dict(supplier_id='SUP-DEMO-104',amount='12500.00',currency='USD',purpose=purpose)
            rows=stored(ledger);assert len(rows[0])==len(rows[1])==ledger.count()==1;effect=json.loads(rows[0][0][1]);assert effect['state']=='created' and all(effect[k]==v for k,v in args.items()) and rows[0][0][0]==rows[1][0][1]==aid
            for page,email in [(reviewer,None),(auditor,'auditor@nexus.local')]:
                if email:sign_in(page,origin,email,password)
                navigate(page,'Execution ledger');other=page.get_by_role('row').filter(has_text=ref);expect(other).to_contain_text('Outcome Unknown');enter(page,other);disabled=page.get_by_role('button',name='Reconcile',exact=True);expect(disabled).to_be_disabled()
                for _ in range(12):page.keyboard.press('Tab');assert not disabled.evaluate('el=>el===document.activeElement')
                page.keyboard.press('Escape');expect(page.get_by_role('dialog')).to_have_count(0);expect(other).to_be_focused()
            assert stored(ledger)==rows
            enter(owner,row);dialog=owner.get_by_role('dialog',name='Action evidence',exact=True);expect(dialog).to_contain_text('Outcome is unknown. Do not blindly retry.');button=dialog.get_by_role('button',name='Reconcile',exact=True);tab_to(owner,button);expect(button).to_be_focused();capture_evidence(owner,prefix+'-unknown.png')
            with owner.expect_response(lambda r:r.url==origin+'/v1/actions/'+aid+'/reconcile' and r.request.method=='POST') as unmatched:owner.keyboard.press('Enter')
            assert unmatched.value.status==200 and unmatched.value.json()['status']=='outcome_unknown' and unmatched.value.json()['verification']['matched'] is False
            expect(owner.get_by_role('dialog')).to_have_count(0);expect(row).to_contain_text('Outcome Unknown');expect(row).to_be_focused()
            expect(owner.get_by_role('status').filter(has_text='Reconciliation completed. Inspect the updated outcome.')).to_be_visible()
            assert lookup_state['lookups']==[aid] and stored(ledger)==rows
            with workspace.factory() as db:
                intermediate=db.get(Action,aid);first_events=[e for e in db.scalars(select(Audit).where(Audit.action_id==aid))]
                assert intermediate.status=='outcome_unknown' and intermediate.attempts==1 and intermediate.payload_hash==fingerprint
                reconciled_events=[e for e in first_events if e.event=='execution.reconciled']
                assert len(reconciled_events)==1 and reconciled_events[0].detail['status']=='outcome_unknown'
                assert {(e.id,e.event) for e in first_events}.issuperset(events)
            owner.keyboard.press('Enter');dialog=owner.get_by_role('dialog',name='Action evidence',exact=True)
            expect(dialog).to_contain_text('Outcome is unknown. Do not blindly retry.')
            expect(dialog.locator('.timeline-event.evidence-verified')).to_have_count(0)
            expect(dialog.locator('.timeline-event.evidence-uncertain')).to_have_count(2)
            expect(dialog.get_by_text('Execution Reconciled',exact=True)).to_be_visible()
            expect(dialog.locator('.timeline-event').filter(has_text='Execution Reconciled')).to_have_class(re.compile(r'evidence-uncertain'))
            button=dialog.get_by_role('button',name='Reconcile',exact=True);expect(button).to_be_enabled();tab_to(owner,button);expect(button).to_be_focused()
            assert owner.evaluate('document.documentElement.scrollWidth<=innerWidth')
            capture_evidence(owner,prefix+'-still-unknown.png')
            with owner.expect_response(lambda r:r.url==origin+'/v1/actions/'+aid+'/reconcile' and r.request.method=='POST') as reconciled:owner.keyboard.press('Enter')
            assert reconciled.value.status==200 and reconciled.value.json()['verification']['reconciled'];expect(owner.get_by_role('dialog')).to_have_count(0);expect(row).to_contain_text('Verified');expect(row).to_be_focused();owner.keyboard.press('Enter')
            dialog=owner.get_by_role('dialog',name='Action evidence',exact=True);expect(dialog).to_contain_text(effect['external_ref']);expect(dialog.get_by_text('Execution Reconciled',exact=True)).to_have_count(2);expect(dialog.locator('.timeline-event.evidence-verified')).to_have_count(1);expect(dialog.locator('.timeline-event.evidence-uncertain')).to_have_count(2);expect(dialog.get_by_role('button',name='Reconcile',exact=True)).to_have_count(0);assert owner.evaluate('document.documentElement.scrollWidth<=innerWidth');capture_evidence(owner,prefix+'-recovered.png');owner.keyboard.press('Escape');expect(row).to_be_focused()
            owner.wait_for_timeout(1200)
            with workspace.factory() as db:
                saved=db.get(Action,aid);after={(e.id,e.event) for e in db.scalars(select(Audit).where(Audit.action_id==aid))};assert saved.status=='verified' and saved.attempts==1 and saved.payload_hash==fingerprint and saved.envelope['arguments']==args and saved.verification['reconciled'] and after.issuperset(events) and len(after)==len(events)+2
            names=[n for _,n in after]
            for n in ['approval.approved','execution.started','execution.outcome_unknown']:assert names.count(n)==1
            assert names.count('execution.reconciled')==2 and lookup_state['lookups']==[aid,aid]
            assert 'execution.verified' not in names and stored(ledger)==rows and ledger.count()==1 and not errors
            record_testsuite_property('unmatched_operator.'+prefix,json.dumps(dict(width=width,theme=theme,browser=browser.version,initial_status='outcome_unknown',intermediate_status='outcome_unknown',first_reconcile_status=200,first_matched=False,intermediate_reconciled_audit_status='outcome_unknown',intermediate_uncertain_events=2,intermediate_verified_events=0,intermediate_reconcile_enabled=True,intermediate_toast_and_unknown_row_visible=True,lookup_intents=lookup_state['lookups'],final_status='verified',native_choices=choices,independent_exact_request_approval=True,requester_self_decision_disabled=True,approver_auditor_reconcile_disabled_and_skipped_by_tab=True,escape_returns_focus=True,automatic_reconcile_close_returns_focus=True,original_fingerprint_and_audit_ids_preserved=True,business_rows_byte_identical=True,stored_result_rows=1,stored_call_rows=1,attempts=1,owner_ui_reconcile_status=200,keyboard_history_refreshes=refreshes,audit_events=names,page_errors=errors,scope='Page.keyboard input after navigation,app-managed focus/read-only DOM/SQL and response observations. API-side explicit first-lookup None fixture followed by original MockBusiness.lookup;unmodified OS worker. Synthetic local MockBusiness,not independent receiver/real TLS/remote GET count,five-checkpoint recovery,API403/repeat409,natural expiry,screen reader/human/full accessibility or production acceptance.'),sort_keys=True))
        finally:browser.close()
