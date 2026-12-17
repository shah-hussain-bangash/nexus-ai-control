"""Held-dispatch PostgreSQL workspace admission schedules; no representative load claim."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json,threading,time
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select,event,text
from conftest import ctx,assign_staging
from test_flagship_purchase_workflow import login,request_body,decision
from nexus.db import Action,Approval,Audit,User
from nexus.security import password_hash
from nexus.worker import run_once

@pytest.mark.parametrize('round_number',[1,2,3])
@pytest.mark.parametrize('workspace_relation',['same','different'])
def test_workspace_admission_during_held_dispatch(ctx,workspace_relation,round_number,record_testsuite_property):
 assert ctx['app'].state.engine.dialect.name=='postgresql'
 with ctx['db'].begin() as db:
  foreign=User(id='foreign-reviewer',org_id='other',email='foreign-reviewer@test.invalid',name='Synthetic foreign reviewer',role='approver',password_hash=password_hash('not-used-for-login'))
  db.add(foreign);db.flush();assign_staging(db,foreign)
 held=threading.Event();release=threading.Event();attempted=threading.Event();revoked=threading.Event();dispatch_committed=threading.Event();mutex=threading.Lock();sequence=[];pids={};app=ctx['app'];connector=ctx['connector']
 def mark(value):
  with mutex:sequence.append(value)
 with TestClient(app) as owner,TestClient(app) as reviewer,TestClient(app) as other_owner:
  oh=login(owner,'owner@nexus.local');rh=login(reviewer,'reviewer@nexus.local')
  response=other_owner.post('/auth/local/login',json={'email':'other@test.invalid','password':'test'});assert response.status_code==200
  me=other_owner.get('/v1/me').json();context=me['runtime_context'];fh={'X-CSRF-Token':me['csrf'],'X-Nexus-Environment':me['environment'],'X-Nexus-Context-ID':context['binding_id'],'X-Nexus-Context-Revision':str(context['revision'])}
  submitted=owner.post('/v1/console/actions',headers={**oh,'Idempotency-Key':f'workspace-cutoff-{workspace_relation}-{round_number}'},json=request_body(ctx));assert submitted.status_code==202;aid=submitted.json()['id'];approval=next(x for x in reviewer.get('/v1/approvals').json() if x['action_id']==aid)
  assert decision(owner,oh,approval).status_code==403 and decision(reviewer,rh,approval).status_code==200
  with ctx['db']() as db:
   original=db.get(Approval,approval['id']);reviewer_id=original.approver_id;approval_version=original.version;fingerprint=original.payload_hash;version=db.execute(text('SHOW server_version')).scalar_one()
  client,headers,target=(owner,oh,reviewer_id) if workspace_relation=='same' else (other_owner,fh,'foreign-reviewer')
  def before_commit(session):
   names={x.event for x in session.new if isinstance(x,Audit)}
   if 'member.revoked' in names:session.info['admission_probe']='revoke'
   if 'execution.started' in names:
    session.info['admission_probe']='dispatch';pids['dispatch']=session.connection().connection.driver_connection.info.backend_pid;mark('dispatch_checked_and_held_before_commit');held.set();assert release.wait(12),'Owned dispatch release deadline'
  def after_commit(session):
   if session.info.get('admission_probe')=='dispatch':mark('dispatch_commit');dispatch_committed.set()
   if session.info.get('admission_probe')=='revoke':mark('revocation_commit');revoked.set()
  def observe_write(conn,cursor,statement,parameters,context,executemany):
   if held.is_set() and statement.lstrip().lower().startswith('update organizations set name=organizations.name'):
    pids['revocation']=conn.connection.driver_connection.info.backend_pid;attempted.set()
  event.listen(ctx['db'],'before_commit',before_commit);event.listen(ctx['db'],'after_commit',after_commit);event.listen(app.state.engine,'before_cursor_execute',observe_write)
  waits=[];start=time.monotonic()
  try:
   with ThreadPoolExecutor(max_workers=2) as pool:
    worker=pool.submit(run_once,ctx['db'],ctx['settings'],connector)
    try:
     assert held.wait(5),'Owned dispatch did not reach held boundary'
     request_start=time.monotonic();revoke=pool.submit(client.post,'/v1/members/'+target+'/revoke',headers=headers,json={'reason':'Synthetic workspace admission schedule'})
     assert attempted.wait(5),'Revocation did not reach organization admission'
     if workspace_relation=='same':
      deadline=time.monotonic()+5
      while time.monotonic()<deadline:
       with app.state.engine.connect() as connection:
        row=connection.execute(text('SELECT wait_event_type,pg_blocking_pids(pid) AS blockers FROM pg_stat_activity WHERE pid=:pid'),{'pid':pids['revocation']}).mappings().one()
       waits.append(dict(wait_event_type=row['wait_event_type'],blocking_dispatch=pids['dispatch'] in row['blockers']))
       if row['wait_event_type']=='Lock' and pids['dispatch'] in row['blockers']:break
       time.sleep(.02)
      else:raise AssertionError('Expected PostgreSQL admission lock was not observed')
      committed_while_held=revoked.is_set();assert not committed_while_held and not dispatch_committed.is_set()
     else:
      assert revoked.wait(5),'Different workspace did not commit within bounded observation'
      committed_while_held=True;assert not dispatch_committed.is_set()
     observation_seconds=time.monotonic()-request_start
    finally:release.set()
    assert worker.result(timeout=10);response=revoke.result(timeout=10);assert response.status_code==200
  finally:
   release.set();event.remove(ctx['db'],'before_commit',before_commit);event.remove(ctx['db'],'after_commit',after_commit);event.remove(app.state.engine,'before_cursor_execute',observe_write)
  with ctx['db']() as db:
   action=db.get(Action,aid);current=db.get(Approval,approval['id']);target_row=db.get(User,target);a_reviewer=db.get(User,reviewer_id);events=list(db.scalars(select(Audit).where(Audit.action_id==aid)));names=[x.event for x in events];revocations=list(db.scalars(select(Audit).where(Audit.event=='member.revoked')))
   assert action.status=='verified' and action.attempts==1 and action.payload_hash==fingerprint==current.payload_hash and current.version==approval_version and target_row.active==0
   assert bool(a_reviewer.active) is (workspace_relation=='different') and len(revocations)==1 and revocations[0].org_id==('northstar' if workspace_relation=='same' else 'other')
   result=action.verification['result'];assert action.verification['matched'] and names.count('approval.approved')==names.count('execution.started')==names.count('execution.verified')==1
  with closing(connector.connect()) as db:effects=db.execute('SELECT intent,payload FROM results').fetchall();calls=db.execute('SELECT id,intent FROM calls').fetchall()
  assert len(effects)==len(calls)==connector.count()==1 and effects[0][0]==aid and json.loads(effects[0][1])==result
  assert (sequence.index('revocation_commit')<sequence.index('dispatch_commit')) is (workspace_relation=='different')
  record_testsuite_property('workspace_admission.'+workspace_relation+'.'+str(round_number),json.dumps(dict(workspace_relation=workspace_relation,round_number=round_number,database_backend='postgresql',database_version=version,revocation_committed_while_dispatch_held=committed_while_held,postgres_wait_observations=waits,sequence=sequence,bounded_observation_seconds=round(observation_seconds,6),case_seconds=round(time.monotonic()-start,6),revocation_status=response.status_code,independent_approval=True,self_approval_status=403,original_approval_version_and_fingerprint_preserved=True,final_action_status='verified',execution_claims=1,stored_mock_effect_rows=1,stored_mock_call_rows=1,exact_stored_receipt_matches=True,revocation_audit_workspace='northstar' if workspace_relation=='same' else 'other',dispatch_audit_events=names,scope='One deliberately held dispatch precommit with one authenticated same/different-workspace revocation. Separate disposable PostgreSQL schema and MockBusiness SQLite per case. Session hooks hold timing and observe commits;read-only pg_stat_activity/pg_blocking_pids verify the same-workspace lock. Worker/auth/connector/clock implementations unpatched. Different workspace commits while hold remains;no fairness,capacity,representative latency,network/TLS/customer,multi-host or production acceptance.'),sort_keys=True))
