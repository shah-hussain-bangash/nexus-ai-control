"""Same-state owned local launcher stop/start; no primary workspace or services."""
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

@pytest.mark.parametrize('checkpoint',['verified_purchase','pending_approval'])
def test_same_state_launcher_restart(ctx,tmp_path,checkpoint,record_testsuite_property):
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
  first=start(1);purpose='Synthetic same-state launcher restart purchase';arguments={'supplier_id':'SUP-DEMO-104','amount':'12500.00','currency':'USD','purpose':purpose}
  with httpx.Client(base_url=first['origin'],headers={'Origin':first['origin']},trust_env=False,timeout=3) as owner,httpx.Client(base_url=first['origin'],headers={'Origin':first['origin']},trust_env=False,timeout=3) as reviewer:
   headers=login(owner,'owner@nexus.local');rh=login(reviewer,'reviewer@nexus.local');agents=owner.get('/v1/agents').json();tools=owner.get('/v1/tools').json();agent=next(x for x in agents if x['name']=='Procurement Atlas');tool=next(x for x in tools if x['kind']=='purchase');response=owner.post('/v1/console/actions',headers={**headers,'Idempotency-Key':'same-state-purchase-0001'},json={'agent_id':agent['id'],'tool_id':tool['id'],'request':{'action':'purchase:create','resource':'purchase_requests','tool_version':tool['version'],'arguments':arguments}});assert response.status_code==202 and response.json()['status']=='awaiting_approval';aid=response.json()['id'];approval=approval_for(owner,aid);assert decide(owner,headers,approval).status_code==403 and ctx['connector'].count()==0
   if checkpoint=='verified_purchase':assert decide(reviewer,rh,approval).status_code==200;wait_verified(owner,aid)
  with ctx['db']() as db:
   action=db.get(Action,aid);saved=db.get(Approval,approval['id']);original_hash=action.payload_hash;original_events={(e.id,e.event) for e in db.scalars(select(Audit).where(Audit.action_id==aid))};before_status=action.status;before_attempts=action.attempts;before_approval_version=saved.version;assert action.envelope['arguments']==arguments
   assert (before_status,before_attempts)==(('verified',1) if checkpoint=='verified_purchase' else ('awaiting_approval',0))
  before_calls=ctx['connector'].count();before_result=ctx['connector'].lookup(aid) if checkpoint=='verified_purchase' else None
  stop(first);second=start(2);assert {(x['pid'],x['created']) for x in first['identities']}.isdisjoint({(x['pid'],x['created']) for x in second['identities']})
  with httpx.Client(base_url=second['origin'],headers={'Origin':second['origin']},trust_env=False,timeout=3) as owner,httpx.Client(base_url=second['origin'],headers={'Origin':second['origin']},trust_env=False,timeout=3) as reviewer:
   headers=login(owner,'owner@nexus.local');rh=login(reviewer,'reviewer@nexus.local');response=owner.get('/v1/actions/'+aid);assert response.status_code==200 and response.json()['status']==before_status
   with ctx['db']() as db:
    action=db.get(Action,aid);saved=db.get(Approval,approval['id']);assert action.payload_hash==original_hash and action.attempts==before_attempts and saved.version==before_approval_version;assert {(e.id,e.event) for e in db.scalars(select(Audit).where(Audit.action_id==aid))}==original_events
   if checkpoint=='pending_approval':
    pending=approval_for(owner,aid);assert pending['id']==approval['id'] and pending['payload_hash']==original_hash and ctx['connector'].count()==0;assert decide(owner,headers,pending).status_code==403;assert decide(reviewer,rh,pending).status_code==200;wait_verified(owner,aid)
   time.sleep(1.2)
   with ctx['db']() as db:
    action=db.get(Action,aid);saved=db.get(Approval,approval['id']);events=[(e.id,e.event) for e in db.scalars(select(Audit).where(Audit.action_id==aid))];assert action.status=='verified' and action.attempts==1 and action.payload_hash==original_hash and action.envelope['arguments']==arguments and saved.status=='approved' and saved.approver_id!=action.requester_id and original_events.issubset(set(events))
   names=[event for _,event in events]
   for name in ['approval.approved','execution.started','execution.verified']:assert names.count(name)==1
   assert ctx['connector'].count()==1;result=ctx['connector'].lookup(aid);assert result['amount']=='12500.00'
   if checkpoint=='verified_purchase':assert result==before_result and set(events)==original_events
  stop(second)
  record_testsuite_property('service_restart.'+checkpoint,json.dumps({'checkpoint':checkpoint,'schema':12,'state_before_stop':before_status,'attempts_before_stop':before_attempts,'mock_calls_before_stop':before_calls,'original_action_approval_ids_and_hash_retained':True,'original_audit_ids_preserved':True,'independent_approver_verified':True,'self_approval_denied_before_dispatch':True,'final_status':'verified','final_attempts':1,'final_mock_calls':1,'verified_result_unchanged':checkpoint=='verified_purchase','purchase_audit_events':names,'completed_action_not_redispatched':checkpoint=='verified_purchase','cycles':[{'number':row['number'],'owned':row['identities'],'survivors':row['survivors'],'port_closed':row['port_closed'],'exit_code':row['exit_code'],'startup_observation_seconds':row['startup_observation_seconds'],'stop_observation_seconds':row['stop_observation_seconds']} for row in cycles],'total_case_seconds':round(time.monotonic()-started,3),'scope':'Real unmodified nexus.local launcher main called through isolated bootstrap in hidden owned consoles, same disposable SQLite/config across starts. Stub frontend and HTTP API purchase, no browser/five-step durable UI, database backup/restore/migration surgery, in-flight/uncertain write, independent external receiver, failover or production acceptance. Existing test dependencies reused.'},sort_keys=True))
 finally:
  for row in reversed(cycles):
   if row['proc'].poll() is None and not row['handles']:row['handles']=hold_owned(k,descendants(k,row['proc'].pid))
   for handle in reversed(row['handles']):
    try:
     if alive(k,handle):assert k.TerminateProcess(handle,1)
    finally:k.CloseHandle(handle)
   if row['proc'].poll() is None:row['proc'].terminate();row['proc'].wait(timeout=10)
   row['output'].close()
