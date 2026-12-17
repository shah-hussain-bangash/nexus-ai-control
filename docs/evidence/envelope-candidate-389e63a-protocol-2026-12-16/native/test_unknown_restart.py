"""Recorded committed-unknown purchase across owned launcher stop/start;not an in-flight crash."""
import os,json,socket,subprocess,sys,time
from pathlib import Path
import httpx,pytest
from sqlalchemy import select
from nexus.db import Action,Approval,Audit
from conftest import ctx
from test_local_runtime import build_stub
from test_windows_local_shutdown import kernel,descendants,hold_owned,alive,process_identity,send_owned_ctrl_c

pytestmark=pytest.mark.skipif(os.name!='nt',reason='Native owned-console same-state Windows restart')

def login(client,email):
 response=client.post('/auth/local/login',json={'email':email,'password':'Test-Only-Password-123!'});assert response.status_code==200
 me=client.get('/v1/me');assert me.status_code==200;me=me.json();context=me['runtime_context']
 return {'X-CSRF-Token':me['csrf'],'X-Nexus-Environment':me['environment'],'X-Nexus-Context-ID':context['binding_id'],'X-Nexus-Context-Revision':str(context['revision'])}

def approval_for(client,aid):
 response=client.get('/v1/approvals');assert response.status_code==200
 return next(x for x in response.json() if x['action_id']==aid and x['status']=='pending')

def decide(client,headers,approval):
 return client.post('/v1/approvals/'+approval['id']+'/decision',headers=headers,json={'decision':'approve','expected_version':approval['version'],'request_hash':approval['payload_hash'],'comment':'Independent synthetic same-state restart review'})

def wait_verified(client,aid):
 deadline=time.monotonic()+30
 while True:
  response=client.get('/v1/actions/'+aid);assert response.status_code==200
  if response.json()['status']=='verified':return response.json()
  assert time.monotonic()<deadline,'Owned worker purchase verification deadline';time.sleep(.1)

@pytest.mark.parametrize('checkpoint',['committed_unknown'])
def test_committed_unknown_survives_owned_launcher_restart(ctx,tmp_path,checkpoint,record_testsuite_property):
 assert ctx['settings'].database_url.startswith('sqlite');frontend=build_stub(ctx);backend=Path(__import__('nexus').__file__).resolve().parent.parent;k=kernel();cycles=[];started=time.monotonic()
 env={name:value for name,value in os.environ.items() if not name.startswith('NEXUS_')}
 for name in ctx['settings'].__dataclass_fields__:env['NEXUS_'+name.upper()]=str(getattr(ctx['settings'],name))
 env.update(NEXUS_FRONTEND_DIR=str(frontend.resolve()),NEXUS_ORIGIN='http://127.0.0.1:1')
 bootstrap=tmp_path/'launcher_bootstrap.py';bootstrap.write_text("import sys\nsys.path.insert(0,sys.argv[1])\nfrom nexus.local import main\nraise SystemExit(main(['--port',sys.argv[2]]))\n",encoding='utf-8')
 def start(cycle):
  with socket.socket() as reservation:reservation.bind(('127.0.0.1',0));port=reservation.getsockname()[1]
  origin='http://127.0.0.1:'+str(port);log=tmp_path/f'launcher-{cycle}.log';output=log.open('w',encoding='utf-8');startup=subprocess.STARTUPINFO();startup.dwFlags|=subprocess.STARTF_USESHOWWINDOW;startup.wShowWindow=0
  proc=subprocess.Popen([sys.executable,'-I',str(bootstrap),str(backend),str(port)],cwd=backend,env=env,stdin=subprocess.DEVNULL,stdout=output,stderr=output,creationflags=subprocess.CREATE_NEW_CONSOLE,startupinfo=startup)
  row={'proc':proc,'port':port,'origin':origin,'output':output,'handles':[],'number':cycle};cycles.append(row);t=time.monotonic();deadline=t+30
  with httpx.Client(base_url=origin,trust_env=False,timeout=2) as client:
   while True:
    assert proc.poll() is None,'Owned launcher exited before readiness'
    if ('Starting NEXUS at: '+origin) in log.read_text(encoding='utf-8'):
     try:
      response=client.get('/health/ready')
      if response.status_code==200:
       assert response.json()['schema_version']==12;break
     except httpx.TransportError:pass
    assert time.monotonic()<deadline,'Owned API readiness deadline';time.sleep(.1)
   assert client.get('/v1/me').status_code==401
  row['handles']=hold_owned(k,descendants(k,proc.pid));row['identities']=[process_identity(k,h) for h in row['handles']];row['startup_observation_seconds']=round(time.monotonic()-t,3);assert row['handles'];return row
 def stop(row):
  signal_dir=tmp_path/('signal-'+str(row['number']));signal_dir.mkdir();t=time.monotonic();send_owned_ctrl_c(row['proc'].pid,{k.GetProcessId(h) for h in row['handles']},signal_dir);row['exit_code']=row['proc'].wait(timeout=15);deadline=time.monotonic()+5
  while any(alive(k,h) for h in row['handles']) and time.monotonic()<deadline:time.sleep(.1)
  row['survivors']=[process_identity(k,h) for h in row['handles'] if alive(k,h)];assert not row['survivors']
  with socket.socket() as check:assert check.connect_ex(('127.0.0.1',row['port']))!=0
  row['stop_observation_seconds']=round(time.monotonic()-t,3);row['port_closed']=True
 try:
  from contextlib import closing
  def business_rows():
   with closing(ctx['connector'].connect()) as db:
    return {'results':db.execute('SELECT intent,payload FROM results ORDER BY intent').fetchall(),'calls':db.execute('SELECT id,intent FROM calls ORDER BY id').fetchall()}
  first=start(1);arguments={'supplier_id':'SUP-DEMO-104','amount':'12500.00','currency':'USD','purpose':'Synthetic committed-unknown same-state restart purchase'}
  with httpx.Client(base_url=first['origin'],headers={'Origin':first['origin']},trust_env=False,timeout=3) as owner,httpx.Client(base_url=first['origin'],headers={'Origin':first['origin']},trust_env=False,timeout=3) as reviewer:
   headers=login(owner,'owner@nexus.local');rh=login(reviewer,'reviewer@nexus.local');agent=next(x for x in owner.get('/v1/agents').json() if x['name']=='Procurement Atlas');tool=next(x for x in owner.get('/v1/tools').json() if x['kind']=='purchase')
   response=owner.post('/v1/console/actions',headers={**headers,'Idempotency-Key':'unknown-restart-purchase-0001'},json={'agent_id':agent['id'],'tool_id':tool['id'],'request':{'action':'purchase:create','resource':'purchase_requests','tool_version':tool['version'],'simulation':'timeout_after_commit','arguments':arguments}})
   assert response.status_code==202 and response.json()['status']=='awaiting_approval';aid=response.json()['id'];approval=approval_for(owner,aid);assert decide(owner,headers,approval).status_code==403 and ctx['connector'].count()==0;assert decide(reviewer,rh,approval).status_code==200
   deadline=time.monotonic()+30
   while True:
    response=owner.get('/v1/actions/'+aid);assert response.status_code==200
    if response.json()['status']=='outcome_unknown':break
    assert time.monotonic()<deadline,'Owned worker did not persist committed unknown outcome';time.sleep(.1)
  with ctx['db']() as db:
   action=db.get(Action,aid);saved=db.get(Approval,approval['id']);original_hash=action.payload_hash;approval_version=saved.version;original_events={(e.id,e.event) for e in db.scalars(select(Audit).where(Audit.action_id==aid))};requester_id=action.requester_id;reviewer_id=saved.approver_id
   assert action.status=='outcome_unknown' and action.attempts==1 and not action.external_ref and action.verification=={'matched':False,'result':{}} and action.envelope['arguments']==arguments
   assert saved.status=='approved' and saved.payload_hash==original_hash and saved.approver_id!=requester_id
  before=business_rows();assert len(before['results'])==len(before['calls'])==ctx['connector'].count()==1 and before['results'][0][0]==aid;receipt=json.loads(before['results'][0][1]);assert receipt['state']=='created' and all(receipt[k]==v for k,v in arguments.items())
  names_before=[name for _,name in original_events]
  for name in ['approval.approved','execution.started','execution.outcome_unknown']:assert names_before.count(name)==1
  assert 'execution.verified' not in names_before and 'execution.reconciled' not in names_before
  stop(first);assert first['exit_code']==130
  second=start(2);assert {(x['pid'],x['created']) for x in first['identities']}.isdisjoint({(x['pid'],x['created']) for x in second['identities']})
  with httpx.Client(base_url=second['origin'],headers={'Origin':second['origin']},trust_env=False,timeout=3) as owner,httpx.Client(base_url=second['origin'],headers={'Origin':second['origin']},trust_env=False,timeout=3) as reviewer:
   headers=login(owner,'owner@nexus.local');rh=login(reviewer,'reviewer@nexus.local');time.sleep(1.2)
   response=owner.get('/v1/actions/'+aid);assert response.status_code==200 and response.json()['status']=='outcome_unknown'
   with ctx['db']() as db:
    action=db.get(Action,aid);saved=db.get(Approval,approval['id']);assert action.attempts==1 and action.payload_hash==original_hash and saved.status=='approved' and saved.version==approval_version and saved.approver_id==reviewer_id
    assert {(e.id,e.event) for e in db.scalars(select(Audit).where(Audit.action_id==aid))}==original_events
   assert business_rows()==before
   denied_csrf=owner.post('/v1/actions/'+aid+'/reconcile',headers={name:value for name,value in headers.items() if name!='X-CSRF-Token'});assert denied_csrf.status_code==403
   denied_permission=reviewer.post('/v1/actions/'+aid+'/reconcile',headers=rh);assert denied_permission.status_code==403
   with ctx['db']() as db:assert db.get(Action,aid).status=='outcome_unknown' and {(e.id,e.event) for e in db.scalars(select(Audit).where(Audit.action_id==aid))}==original_events
   assert business_rows()==before
   t=time.monotonic();reconciled=owner.post('/v1/actions/'+aid+'/reconcile',headers=headers);lookup_api_seconds=round(time.monotonic()-t,6);assert reconciled.status_code==200 and reconciled.json()['status']=='verified'
   verified=reconciled.json();assert verified['external_ref']==receipt['external_ref'] and verified['verification']=={'matched':True,'result':receipt,'reconciled':True}
   repeated=owner.post('/v1/actions/'+aid+'/reconcile',headers=headers);assert repeated.status_code==409 and repeated.json()['error']['code']=='NOT_UNKNOWN';time.sleep(1.2)
   with ctx['db']() as db:
    action=db.get(Action,aid);saved=db.get(Approval,approval['id']);events=[(e.id,e.event,e.actor) for e in db.scalars(select(Audit).where(Audit.action_id==aid))]
    assert action.status=='verified' and action.attempts==1 and action.payload_hash==original_hash and action.envelope['arguments']==arguments and action.external_ref==receipt['external_ref'] and action.verification==verified['verification']
    assert saved.status=='approved' and saved.version==approval_version and saved.payload_hash==original_hash and saved.approver_id==reviewer_id
   assert original_events.issubset({(eid,name) for eid,name,_ in events}) and len(events)==len(original_events)+1
   names=[name for _,name,_ in events]
   for name in ['approval.approved','execution.started','execution.outcome_unknown','execution.reconciled']:assert names.count(name)==1
   assert 'execution.verified' not in names and next(actor for _,name,actor in events if name=='execution.reconciled')==requester_id
   assert business_rows()==before and ctx['connector'].count()==1
  stop(second);assert second['exit_code']==130
  record_testsuite_property('unknown_restart.committed_unknown',json.dumps(dict(checkpoint=checkpoint,schema=12,state_before_stop='outcome_unknown',state_after_restart_before_lookup='outcome_unknown',final_status='verified',purchase_attempts_before_after=[1,1],stored_result_rows=1,stored_call_rows=1,call_table_scope='Built-in calls table records inserted effects;deduplicated invoke returns do not append. Not all invocation or network-attempt telemetry.',stored_business_rows_byte_for_row_unchanged=True,exact_original_receipt_and_arguments_verified=True,action_and_approval_hash_unchanged=True,approval_version_unchanged=True,independent_reviewer=True,self_approval_status=403,missing_csrf_reconcile_status=denied_csrf.status_code,reviewer_without_operate_reconcile_status=denied_permission.status_code,reconcile_status=200,repeated_reconcile_status=409,repeated_reconcile_code='NOT_UNKNOWN',purchase_audit_events=names,original_audit_ids_preserved=True,new_reconciliation_audit_entries=1,external_write_automatically_repeated=False,reconciliation_api_seconds=lookup_api_seconds,cycles=[dict(number=row['number'],owned=row['identities'],survivors=row['survivors'],port_closed=row['port_closed'],exit_code=row['exit_code'],startup_observation_seconds=row['startup_observation_seconds'],stop_observation_seconds=row['stop_observation_seconds']) for row in cycles],total_case_seconds=round(time.monotonic()-started,3),scope='Actual Windows local launcher/API/worker gracefully stopped after outcome_unknown is durably recorded,then restarted on same disposable SQLite/config and built-in MockBusiness store. Natural OS worker,real loopback HTTP control API,stub frontend. timeout_after_commit is the explicit local built-in connector simulation. Lookup is an adapter read of that store,not a measured external HTTP GET. No source/auth/database/clock/worker patch. Not a kill during in-flight execution,power loss,lease-expiry crash,independent TLS/customer receiver,UI,backup/restore,failover,SLO/RTO or production acceptance.'),sort_keys=True))
 finally:
  for row in reversed(cycles):
   if row['proc'].poll() is None and not row['handles']:row['handles']=hold_owned(k,descendants(k,row['proc'].pid))
   for handle in reversed(row['handles']):
    try:
     if alive(k,handle):assert k.TerminateProcess(handle,1)
    finally:k.CloseHandle(handle)
   if row['proc'].poll() is None:row['proc'].terminate();row['proc'].wait(timeout=10)
   row['output'].close()
