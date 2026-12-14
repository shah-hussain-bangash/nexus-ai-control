"""Built-UI uncertain-purchase operator path; owned synthetic MockBusiness only."""
from contextlib import closing
import json,os,re,time
import pytest
from playwright.sync_api import expect,sync_playwright
from sqlalchemy import select
from nexus.db import Action,Approval,Audit
from test_governed_purchase import workspace,sign_in,capture_evidence

def navigate(page,name):
 menu=page.get_by_role('button',name='Open navigation',exact=True)
 if menu.is_visible():menu.click()
 page.get_by_role('link',name=name,exact=isinstance(name,str)).click()

def session_headers(page,origin):
 response=page.request.get(origin+'/v1/me');assert response.status==200;me=response.json();context=me['runtime_context']
 return {'Origin':origin,'X-CSRF-Token':me['csrf'],'X-Nexus-Environment':me['environment'],'X-Nexus-Context-ID':context['binding_id'],'X-Nexus-Context-Revision':str(context['revision'])}

def stored(ledger):
 with closing(ledger.connect()) as db:return db.execute('SELECT intent,payload FROM results ORDER BY intent').fetchall(),db.execute('SELECT id,intent FROM calls ORDER BY id').fetchall()

@pytest.mark.parametrize('theme',['light','dark'])
@pytest.mark.parametrize('width',[320,1440])
def test_operator_recovers_original_uncertain_purchase(workspace,width,theme,record_testsuite_property):
 origin,password,ledger,_,_=workspace;prefix=f'operator-{width}-{theme}';started=time.monotonic();errors=[];purpose='Synthetic operator reconciliation UI acceptance'
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
  try:
   owner,reviewer,auditor=[browser.new_page(viewport={'width':width,'height':1000}) for _ in range(3)]
   for page in [owner,reviewer,auditor]:
    page.add_init_script("localStorage.setItem('nexus.appearance','"+theme+"')")
    page.on('pageerror',lambda e:errors.append(str(e)))
   sign_in(owner,origin,'owner@nexus.local',password)
   owner.get_by_role('button',name='Run governed action',exact=True).click();form=owner.get_by_role('dialog')
   form.locator('select[name="agent"]').select_option(label='Procurement Atlas');form.locator('select[name="tool"]').select_option(label='Purchase requests');form.locator('input[name="amount"]').fill('12500.00');form.locator('input[name="purpose"]').fill(purpose);form.locator('details.simulation summary').click();form.locator('select[name="simulation"]').select_option('timeout_after_commit')
   with owner.expect_response(lambda response:response.url==origin+'/v1/console/actions' and response.request.method=='POST') as admitted:form.get_by_role('button',name='Submit for policy evaluation',exact=True).click()
   assert admitted.value.status==202;action=admitted.value.json();assert action['status']=='awaiting_approval';aid=action['id'];ref='ACT-'+aid[:8].upper();assert ledger.count()==0
   owner.get_by_role('button',name='Review request',exact=True).click();expect(owner.get_by_role('button',name='Approve action',exact=True)).to_be_disabled();owner.get_by_role('button',name='Close dialog',exact=True).click()
   sign_in(reviewer,origin,'reviewer@nexus.local',password);navigate(reviewer,re.compile(r'^Human approvals(?:\s*\d+)?$'));reviewer.get_by_role('button',name='Review request',exact=True).click();expect(reviewer.get_by_text('Immutable SHA-256 fingerprint',exact=True)).to_be_visible();reviewer.locator('textarea[name="comment"]').fill('Independent review of the synthetic uncertain-purchase case')
   with reviewer.expect_response(lambda response:response.url.endswith('/decision') and response.request.method=='POST') as approved:reviewer.get_by_role('button',name='Approve action',exact=True).click()
   assert approved.value.status==200
   navigate(owner,'Execution ledger');row=owner.get_by_role('row').filter(has_text=ref);deadline=time.monotonic()+30
   while not (row.count() and 'Outcome Unknown' in row.inner_text()):
    assert time.monotonic()<deadline,'Natural owned worker did not reach unknown';owner.get_by_role('button',name='Refresh action history',exact=True).click();owner.wait_for_timeout(180)
   expect(row).to_contain_text('Outcome Unknown')
   with workspace.factory() as db:
    saved=db.get(Action,aid);approval=db.scalar(select(Approval).where(Approval.action_id==aid));original_hash=saved.payload_hash;args=saved.envelope['arguments'];original_events={(e.id,e.event) for e in db.scalars(select(Audit).where(Audit.action_id==aid))};assert saved.status=='outcome_unknown' and saved.attempts==1 and approval.status=='approved' and approval.approver_id!=saved.requester_id and approval.payload_hash==original_hash
   assert args==dict(supplier_id='SUP-DEMO-104',amount='12500.00',currency='USD',purpose=purpose)
   original_rows=stored(ledger);assert len(original_rows[0])==len(original_rows[1])==ledger.count()==1;assert original_rows[0][0][0]==original_rows[1][0][1]==aid;effect=json.loads(original_rows[0][0][1]);assert effect['state']=='created' and all(effect[k]==v for k,v in args.items())
   denied=[]
   for page,email in [(reviewer,None),(auditor,'auditor@nexus.local')]:
    if email:sign_in(page,origin,email,password)
    navigate(page,'Execution ledger');their_row=page.get_by_role('row').filter(has_text=ref);expect(their_row).to_contain_text('Outcome Unknown');their_row.focus();their_row.press('Enter');expect(page.get_by_role('button',name='Reconcile',exact=True)).to_be_disabled()
    result=page.request.post(origin+'/v1/actions/'+aid+'/reconcile',headers=session_headers(page,origin));assert result.status==403;denied.append(result.status)
   with workspace.factory() as db:assert db.get(Action,aid).status=='outcome_unknown' and {(e.id,e.event) for e in db.scalars(select(Audit).where(Audit.action_id==aid))}==original_events
   assert stored(ledger)==original_rows
   row.focus();row.press('Enter');dialog=owner.get_by_role('dialog');expect(dialog.get_by_text('Outcome is unknown. Do not blindly retry.',exact=True)).to_be_visible();expect(dialog.locator('.timeline-event.evidence-uncertain')).to_have_count(1);expect(dialog.locator('.timeline-event.evidence-verified')).to_have_count(0);button=dialog.get_by_role('button',name='Reconcile',exact=True);expect(button).to_be_enabled();button.scroll_into_view_if_needed();capture_evidence(owner,prefix+'-unknown.png')
   warning=dialog.locator('.unknown-card').evaluate(r"""el => {
     const rgb = c => c.match(/[\d.]+/g).map(Number);
     const lum = c => {const a=c.slice(0,3).map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4);return a[0]*.2126+a[1]*.7152+a[2]*.0722;};
     const background=getComputedStyle(el);const bg=rgb(background.backgroundColor);
     if(bg.length>3&&bg[3]!==1)throw Error('Warning background must be opaque');
     if(background.backgroundImage!=='none')throw Error('Warning background image not measured');
     return ['strong','p'].map(tag=>{const element=el.querySelector(tag),style=getComputedStyle(element),fg=rgb(style.color),a=lum(fg),b=lum(bg);if(fg.length>3&&fg[3]!==1)throw Error('Warning text must be opaque');return {tag,foreground:style.color,background:background.backgroundColor,ratio:(Math.max(a,b)+.05)/(Math.min(a,b)+.05)};});
   }""")
   record_testsuite_property('operator_warning_contrast.'+str(width)+'.'+theme,json.dumps(warning,sort_keys=True))
   assert min(row['ratio'] for row in warning)>=4.5,'Unknown purchase warning text requires 4.5:1 contrast: '+json.dumps(warning)
   button.focus()
   with owner.expect_response(lambda response:response.url==origin+'/v1/actions/'+aid+'/reconcile' and response.request.method=='POST') as recovered:button.press('Enter')
   assert recovered.value.status==200;outcome=recovered.value.json();assert outcome['status']=='verified' and outcome['verification']['reconciled'] is True;expect(owner.get_by_text('Action evidence',exact=True)).to_have_count(0);expect(row).to_contain_text('Verified');row.focus();row.press('Enter');dialog=owner.get_by_role('dialog');expect(dialog.get_by_text('Execution Reconciled',exact=True)).to_be_visible();expect(dialog.locator('.timeline-event.evidence-verified')).to_have_count(1);expect(dialog.locator('.timeline-event.evidence-uncertain')).to_have_count(1);expect(dialog.get_by_role('button',name='Reconcile',exact=True)).to_have_count(0);expect(dialog).to_contain_text(effect['external_ref']);capture_evidence(owner,prefix+'-recovered.png')
   again=owner.request.post(origin+'/v1/actions/'+aid+'/reconcile',headers=session_headers(owner,origin));assert again.status==409
   owner.wait_for_timeout(1200)
   with workspace.factory() as db:
    saved=db.get(Action,aid);events=[(e.id,e.event,e.actor) for e in db.scalars(select(Audit).where(Audit.action_id==aid))];assert saved.status=='verified' and saved.attempts==1 and saved.payload_hash==original_hash and saved.envelope['arguments']==args and saved.verification['reconciled'] is True;assert {(i,n) for i,n,_ in events}.issuperset(original_events)
   names=[n for _,n,_ in events]
   for n in ['approval.approved','execution.started','execution.outcome_unknown','execution.reconciled']:assert names.count(n)==1
   assert names.count('execution.verified')==0 and len(events)==len(original_events)+1 and stored(ledger)==original_rows and ledger.count()==1 and not errors
   record_testsuite_property('operator_reconciliation.'+str(width)+'.'+theme,json.dumps(dict(width=width,theme=theme,browser=browser.version,initial_status='outcome_unknown',final_status='verified',independent_approval=True,request_fingerprint_unchanged=True,original_audit_ids_preserved=True,approver_auditor_reconcile_button_disabled=True,approver_auditor_api_statuses=denied,owner_reconcile_status=200,repeated_verified_reconcile_status=409,execution_attempts=1,stored_mock_result_rows=1,stored_mock_call_rows=1,stored_business_rows_byte_identical_before_after=True,action_audit_events=names,page_errors=errors,keyboard_enter_opens_rows_and_reconciles=True,warning_text_contrast=warning,elapsed_case_seconds=round(time.monotonic()-started,3),scope='Production-built direct-action UI and natural owned OS worker; mouse/form/focus helpers plus keyboard Enter,not full keyboard or screen-reader acceptance. Local MockBusiness stored results/calls,not independent HTTP receiver or GET transport count. No five-checkpoint durable workflow,cancellation,restart,realIdP/TLS/managedsecret or production acceptance.'),sort_keys=True))
  finally:browser.close()
