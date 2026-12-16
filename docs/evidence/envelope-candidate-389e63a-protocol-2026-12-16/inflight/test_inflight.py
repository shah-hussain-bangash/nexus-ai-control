"""Abrupt owned worker loss after receiver commit,while real TLS response is held."""
from contextlib import closing
import hashlib,json,os,secrets,socket,ssl,subprocess,sys,threading,time
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from conftest import ctx
from test_keycloak_integration import make_certificates
from test_flagship_purchase_workflow import login,request_body,decision
from nexus.business_connector import HTTPBusiness,CONTRACT
from nexus.db import Action,Approval,Audit,now
from nexus.mock_connector import MockBusiness

pytestmark=pytest.mark.skipif(os.name!='nt',reason='Owned Windows Popen terminate/crash protocol')

def test_receiver_commit_then_worker_crash_recovers_without_purchase_replay(ctx,tmp_path,monkeypatch,record_testsuite_property):
 ca,certificate,key=make_certificates(tmp_path);tls=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);tls.load_cert_chain(certificate,key)
 token=secrets.token_urlsafe(32);monkeypatch.setenv('NEXUS_BUSINESS_API_KEY',token);tenant='disposable-crash-receiver';ledger=MockBusiness(tmp_path/'receiver.db');committed=threading.Event();release=threading.Event();requests=[];mutex=threading.Lock();processes=[];outputs=[];sequence=[];started=time.monotonic()
 def add(value):
  with mutex:sequence.append(value)
 def stored():
  with closing(ledger.connect()) as db:return {'results':db.execute('SELECT intent,payload FROM results ORDER BY intent').fetchall(),'calls':db.execute('SELECT id,intent FROM calls ORDER BY id').fetchall()}
 class Receiver(BaseHTTPRequestHandler):
  def log_message(self,*a):pass
  def reply(self,status,body=None):
   raw=json.dumps(body).encode() if body is not None else b'';self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
  def operation(self):
   required={'Authorization':'Bearer '+token,'X-Nexus-Contract':CONTRACT,'X-Nexus-Organization':'northstar','X-Nexus-Tenant':tenant}
   if any(self.headers.get(k)!=v for k,v in required.items()):self.reply(403);return None
   intent=self.headers.get('Idempotency-Key')
   if not intent:self.reply(400);return None
   return intent
  def scope(self,intent):return dict(operation_id=intent,organization_id='northstar',tenant_id=tenant)
  def do_POST(self):
   with mutex:requests.append(dict(method='POST',path=self.path))
   if self.path!='/api/v1/purchase-requests':self.reply(404);return
   intent=self.operation()
   if intent is None:return
   body=json.loads(self.rfile.read(int(self.headers['Content-Length'])));args=body.pop('arguments')
   if body!=self.scope(intent):self.reply(403);return
   existing=ledger.lookup(intent)
   if existing is not None:
    self.reply(200 if all(existing.get(k)==v for k,v in args.items()) else 409,{**self.scope(intent),'result':existing});return
   ledger.invoke(intent,dict(action='purchase:create',arguments=args));add('receiver_effect_committed');committed.set()
   # Deliberate receiver fault,after its separate database commit,before HTTP headers/body.
   released=release.wait(25);add('receiver_hold_released' if released else 'receiver_hold_timed_out')
   self.close_connection=True
   try:self.connection.shutdown(socket.SHUT_RDWR)
   except OSError:pass
  def do_GET(self):
   with mutex:requests.append(dict(method='GET',path=self.path))
   intent=self.operation()
   if intent is None:return
   if self.path!='/api/v1/operations/'+intent:self.reply(404);return
   result=ledger.lookup(intent);self.reply(200 if result is not None else 404,{**self.scope(intent),'result':result} if result is not None else None)
 server=ThreadingHTTPServer(('127.0.0.1',0),Receiver);server.daemon_threads=True;server.socket=tls.wrap_socket(server.socket,server_side=True);port=server.server_port;thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();original=socket.getaddrinfo
 def resolve(host,service,*a,**kw):
  if host=='localhost' and service==443:return original('127.0.0.1',port,*a,**kw)
  return original(host,service,*a,**kw)
 monkeypatch.setattr(socket,'getaddrinfo',resolve)
 settings=ctx['settings'];settings.business_connector='http';settings.business_base_url='https://localhost/api/v1';settings.business_host='localhost';settings.business_tenant=tenant;settings.business_ca_bundle=str(ca);settings.business_timeout_seconds=30;ctx['app'].state.connector=HTTPBusiness(settings)
 backend=Path(__import__('nexus').__file__).resolve().parent.parent;bootstrap=tmp_path/'worker_bootstrap.py';bootstrap.write_text("import socket,sys\nsys.path.insert(0,sys.argv[1])\nport=int(sys.argv[2]);original=socket.getaddrinfo\ndef resolve(host,service,*a,**kw):\n if host=='localhost' and service==443:return original('127.0.0.1',port,*a,**kw)\n return original(host,service,*a,**kw)\nsocket.getaddrinfo=resolve\nfrom nexus.worker import main\nmain()\n",encoding='utf-8')
 env={k:v for k,v in os.environ.items() if not k.startswith('NEXUS_') and k not in ['PYTHONPATH','PYTHONHOME']}
 for name in settings.__dataclass_fields__:env['NEXUS_'+name.upper()]=str(getattr(settings,name))
 env.update(NEXUS_BUSINESS_API_KEY=token,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',PYTHONIOENCODING='utf-8')
 def start(number):
  path=tmp_path/('worker-'+str(number)+'.log');output=path.open('w',encoding='utf-8');outputs.append(output);p=subprocess.Popen([sys.executable,'-I',str(bootstrap),str(backend),str(port)],cwd=tmp_path,env=env,stdin=subprocess.DEVNULL,stdout=output,stderr=output,creationflags=subprocess.CREATE_NO_WINDOW);processes.append(p);return p,path
 try:
  with TestClient(ctx['app']) as owner,TestClient(ctx['app']) as reviewer:
   h=login(owner,'owner@nexus.local');rh=login(reviewer,'reviewer@nexus.local');body=request_body(ctx);response=owner.post('/v1/console/actions',headers={**h,'Idempotency-Key':'inflight-crash-purchase-0001'},json=body);assert response.status_code==202 and response.json()['status']=='awaiting_approval';aid=response.json()['id'];approval=next(x for x in reviewer.get('/v1/approvals').json() if x['action_id']==aid)
   assert decision(owner,h,approval).status_code==403 and decision(reviewer,rh,approval).status_code==200 and not requests
   first,first_log=start(1);assert committed.wait(20),'Owned receiver did not commit before release deadline';assert first.poll() is None
   before=stored();assert len(before['results'])==len(before['calls'])==1 and before['results'][0][0]==aid;receipt=json.loads(before['results'][0][1]);assert receipt['state']=='created' and all(receipt[k]==v for k,v in body['request']['arguments'].items())
   with ctx['db']() as db:
    action=db.get(Action,aid);saved=db.get(Approval,approval['id']);lease=action.lease_until;original_hash=action.payload_hash;original_events={(e.id,e.event) for e in db.scalars(select(Audit).where(Audit.action_id==aid))};approval_version=saved.version
    assert action.status=='executing' and action.attempts==1 and lease>now() and not action.external_ref and not action.verification and saved.status=='approved' and saved.approver_id!=action.requester_id and saved.payload_hash==original_hash
   names_before=[name for _,name in original_events];assert names_before.count('execution.started')==1 and not any(name in names_before for name in ['execution.outcome_unknown','execution.verified','execution.lease_expired'])
   t=time.monotonic();first.terminate();first_exit=first.wait(timeout=10);terminate_seconds=round(time.monotonic()-t,6);assert first_exit==1;add('first_worker_terminated_before_response');release.set();assert stored()==before
   with ctx['db']() as db:assert db.get(Action,aid).status=='executing' and db.get(Action,aid).lease_until==lease and {(e.id,e.event) for e in db.scalars(select(Audit).where(Audit.action_id==aid))}==original_events
   second,second_log=start(2);assert second.pid!=first.pid;time.sleep(1.2);assert second.poll() is None and 'NEXUS execution worker started.' in second_log.read_text(encoding='utf-8')
   with ctx['db']() as db:assert db.get(Action,aid).status=='executing' and db.get(Action,aid).attempts==1 and db.get(Action,aid).lease_until==lease
   assert requests==[dict(method='POST',path='/api/v1/purchase-requests')] and stored()==before
   deadline=time.monotonic()+85;wait_start=time.monotonic();observations=[]
   while True:
    assert second.poll() is None,'Owned replacement worker exited before lease recovery'
    with ctx['db']() as db:
     action=db.get(Action,aid);status=action.status;assert action.attempts==1 and action.payload_hash==original_hash
    if not observations or observations[-1]['status']!=status:observations.append(dict(status=status,wall_epoch=now(),elapsed_seconds=round(time.monotonic()-wait_start,3)))
    if status=='outcome_unknown':break
    assert status=='executing' and time.monotonic()<deadline,'Natural60second lease recovery deadline';assert requests==[dict(method='POST',path='/api/v1/purchase-requests')] and stored()==before;time.sleep(.25)
   lease_wait_seconds=round(time.monotonic()-wait_start,3);add('replacement_worker_recorded_natural_lease_expiry');assert now()>lease
   with ctx['db']() as db:
    action=db.get(Action,aid);post_expiry={(e.id,e.event) for e in db.scalars(select(Audit).where(Audit.action_id==aid))};saved=db.get(Approval,approval['id']);assert action.attempts==1 and action.lease_until==lease and saved.version==approval_version and saved.payload_hash==original_hash and saved.status=='approved'
   assert original_events.issubset(post_expiry) and len(post_expiry)==len(original_events)+1 and [name for _,name in post_expiry].count('execution.lease_expired')==1 and stored()==before and len(requests)==1
   denied=reviewer.post('/v1/actions/'+aid+'/reconcile',headers=rh);assert denied.status_code==403;assert len(requests)==1 and stored()==before
   t=time.monotonic();reconciled=owner.post('/v1/actions/'+aid+'/reconcile',headers=h);reconcile_seconds=round(time.monotonic()-t,6);assert reconciled.status_code==200 and reconciled.json()['status']=='verified' and reconciled.json()['verification']==dict(matched=True,result=receipt,reconciled=True);add('owner_reconciled_original_receipt')
   repeated=owner.post('/v1/actions/'+aid+'/reconcile',headers=h);assert repeated.status_code==409 and repeated.json()['error']['code']=='NOT_UNKNOWN';time.sleep(1.2)
   assert requests==[dict(method='POST',path='/api/v1/purchase-requests'),dict(method='GET',path='/api/v1/operations/'+aid)] and stored()==before and second.poll() is None
   with ctx['db']() as db:
    action=db.get(Action,aid);saved=db.get(Approval,approval['id']);events=[(e.id,e.event) for e in db.scalars(select(Audit).where(Audit.action_id==aid))];assert action.status=='verified' and action.attempts==1 and action.payload_hash==original_hash and action.envelope['arguments']==body['request']['arguments'] and action.verification['result']==receipt and action.external_ref==receipt['external_ref'] and saved.status=='approved' and saved.version==approval_version
   names=[name for _,name in events];assert post_expiry.issubset(set(events)) and len(events)==len(original_events)+2
   for name in ['approval.approved','execution.started','execution.lease_expired','execution.reconciled']:assert names.count(name)==1
   assert not any(name in names for name in ['execution.outcome_unknown','execution.verified','execution.late_result_ignored'])
   assert 'receiver_hold_timed_out' not in sequence and sequence.index('first_worker_terminated_before_response')<sequence.index('receiver_hold_released')
   second.terminate();second_exit=second.wait(timeout=10);assert second_exit==1
   record_testsuite_property('inflight_crash.committed_receiver',json.dumps(dict(schema=12,receiver_effect_rows=1,receiver_committed_call_rows=1,receiver_http_requests=requests,first_worker_exit_code=first_exit,replacement_worker_exit_code=second_exit,owned_processes_reaped=True,worker_pids=[first.pid,second.pid],state_when_terminated='executing',state_before_lease_expiry='executing',state_after_natural_lease_expiry='outcome_unknown',final_status='verified',execution_attempts=1,original_lease_epoch=lease,natural_lease_observations=observations,natural_lease_wait_seconds=lease_wait_seconds,first_termination_seconds=terminate_seconds,reconciliation_api_seconds=reconcile_seconds,total_case_seconds=round(time.monotonic()-started,3),sequence=sequence,self_approval_status=403,reviewer_reconcile_status=403,owner_reconcile_status=200,repeated_verified_reconcile_status=409,exact_original_receipt_verified=True,request_and_approval_fingerprint_unchanged=True,approval_version_unchanged=True,original_audit_ids_preserved=True,receiver_rows_byte_for_row_unchanged=True,receiver_rows_before_sha256=hashlib.sha256(json.dumps(before,sort_keys=True,separators=(',',':')).encode()).hexdigest(),receiver_rows_after_sha256=hashlib.sha256(json.dumps(stored(),sort_keys=True,separators=(',',':')).encode()).hexdigest(),audit_events=names,clock_database_lease_worker_auth_patched=False,source_worker_main_unmodified=True,tls_certificate_verification=True,private_ca_generated=True,scope='One abrupt Windows Popen.terminate of an exact owned worker after separate receiver SQLite commit while real TLS response is held. Replacement runs unmodified worker.main on same disposable control state,observes original60second lease naturally,never requeues/purchase-replays,and reconciles with real HTTPS GET. Process-local localhost:443 resolver maps only owned ephemeral listener in parent/bootstrap;private CA/hostname checks intact. Control API is in-process TestClient,receiver is threaded in test parent,worker is separate OS process. Not full launcher/API restart,power loss,multi-host durability,customer receiver,network partition tolerance,universal exactly-once,SLO/RTO or production acceptance.'),sort_keys=True))
 finally:
  release.set()
  for p in reversed(processes):
   if p.poll() is None:p.terminate();p.wait(timeout=10)
  for output in outputs:output.close()
  server.shutdown();thread.join(timeout=5);server.server_close();assert not thread.is_alive()
