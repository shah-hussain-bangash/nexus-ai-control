"""Workspace admission fences worker dispatch against authenticated reviewer revocation."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json,threading
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select,event,text
from conftest import ctx
from test_flagship_purchase_workflow import login,request_body,decision
from nexus.db import Action,Approval,Audit,User
from nexus.worker import run_once

@pytest.mark.parametrize('boundary',['revocation_before_claim','before_commit','after_commit_before_invoke'])
def test_reviewer_revocation_cannot_cross_dispatch_commit(ctx,monkeypatch,boundary,record_testsuite_property):
 first=threading.Event();release=threading.Event();revocation_attempted=threading.Event();revocation_committed=threading.Event();sequence=[];mutex=threading.Lock();app=ctx['app'];connector=ctx['connector']
 def add(value):
  with mutex:sequence.append(value)
 with TestClient(app) as owner,TestClient(app) as reviewer:
  oh=login(owner,'owner@nexus.local');rh=login(reviewer,'reviewer@nexus.local');submitted=owner.post('/v1/console/actions',headers={**oh,'Idempotency-Key':'postgres-dispatch-cutoff-0001'},json=request_body(ctx));assert submitted.status_code==202;aid=submitted.json()['id'];approval=next(x for x in reviewer.get('/v1/approvals').json() if x['action_id']==aid);assert decision(owner,oh,approval).status_code==403 and decision(reviewer,rh,approval).status_code==200
  with ctx['db']() as db:
   row=db.get(Approval,approval['id']);reviewer_id=row.approver_id;assert row.status=='approved' and db.get(User,reviewer_id).active==1;version=db.execute(text('SHOW server_version' if app.state.engine.dialect.name=='postgresql' else 'SELECT sqlite_version()')).scalar_one()
  if boundary=='revocation_before_claim':
   response=owner.post('/v1/members/'+reviewer_id+'/revoke',headers=oh,json={'reason':'Synthetic pre-claim revocation'})
   assert response.status_code==200 and run_once(ctx['db'],ctx['settings'],connector)
   with ctx['db']() as db:
    a=db.get(Action,aid);names=[x.event for x in db.scalars(select(Audit).where(Audit.action_id==aid))]
    assert a.status=='blocked' and a.reason=='DISPATCH_AUTHORIZATION_CHANGED' and a.attempts==1 and db.get(User,reviewer_id).active==0
   assert connector.count()==0 and names.count('execution.blocked')==1 and 'execution.started' not in names
   record_testsuite_property('dispatch_cutoff.'+boundary,json.dumps(dict(boundary=boundary,database_backend=app.state.engine.dialect.name,database_version=version,revocation_response_status=200,revocation_committed_before_claim=True,final_action_status='blocked',reason='DISPATCH_AUTHORIZATION_CHANGED',execution_attempts=1,stored_mock_result_rows=0,stored_mock_call_rows=0,independent_approval=True,self_approval_status=403,audit_events=names,scope='Local authenticated API and in-process worker against disposable database;no external receiver or production acceptance.'),sort_keys=True))
   return
  def before_commit(session):
   events={x.event for x in session.new if isinstance(x,Audit)}
   if 'member.revoked' in events:session.info['cutoff_probe_kind']='revocation'
   if 'execution.started' in events:
    session.info['cutoff_probe_kind']='dispatch'
    if boundary=='before_commit':add('worker_checked_authority_before_commit');first.set();assert release.wait(12),'Owned worker commit release deadline'
  def after_commit(session):
   if session.info.get('cutoff_probe_kind')=='dispatch':add('dispatch_commit')
   if session.info.get('cutoff_probe_kind')=='revocation':add('revocation_commit');revocation_committed.set()
  def observe_write(conn,cursor,statement,parameters,context,executemany):
   if first.is_set() and statement.lstrip().lower().startswith('update organizations set name=organizations.name'):revocation_attempted.set()
  invoke=connector.invoke
  def held_invoke(*args,**kwargs):
   if boundary=='after_commit_before_invoke':add('invoke_entered_after_cutoff');first.set();assert release.wait(12),'Owned connector release deadline'
   return invoke(*args,**kwargs)
  event.listen(ctx['db'],'before_commit',before_commit);event.listen(ctx['db'],'after_commit',after_commit);event.listen(app.state.engine,'before_cursor_execute',observe_write);monkeypatch.setattr(connector,'invoke',held_invoke)
  try:
   with ThreadPoolExecutor(max_workers=2) as pool:
    worker=pool.submit(run_once,ctx['db'],ctx['settings'],connector)
    try:
     assert first.wait(10),'Owned worker did not reach cutoff probe boundary'
     revoke=pool.submit(owner.post,'/v1/members/'+reviewer_id+'/revoke',headers=oh,json={'reason':'Synthetic PostgreSQL dispatch-cutoff review'})
     assert revocation_attempted.wait(10),'Owned revocation did not reach workspace write admission'
     revoked_while_held=revocation_committed.wait(1)
    finally:release.set()
    assert worker.result(timeout=10);response=revoke.result(timeout=10);assert response.status_code==200
  finally:
   release.set();event.remove(ctx['db'],'before_commit',before_commit);event.remove(ctx['db'],'after_commit',after_commit);event.remove(app.state.engine,'before_cursor_execute',observe_write)
  with ctx['db']() as db:
   a=db.get(Action,aid);assert a.status=='verified' and a.attempts==1 and db.get(User,reviewer_id).active==0;events=[x.event for x in db.scalars(select(Audit).where(Audit.action_id==aid))];verification=a.verification;status=a.status
  with closing(connector.connect()) as db:effects=db.execute('SELECT intent,payload FROM results').fetchall();calls=db.execute('SELECT id,intent FROM calls').fetchall()
  assert len(effects)==len(calls)==connector.count()==1 and effects[0][0]==aid and json.loads(effects[0][1])==verification['result']
  facts=dict(boundary=boundary,database_backend=app.state.engine.dialect.name,database_version=version,revocation_response_status=response.status_code,revocation_committed_while_worker_held=revoked_while_held,sequence=sequence,final_reviewer_active=False,final_action_status=status,execution_attempts=1,stored_mock_result_rows=len(effects),stored_mock_call_rows=len(calls),audit_events=events,independent_approval=True,self_approval_status=403,scope='Disposable database/schema,local authenticated requester/reviewer/revoker,ThreadPool/Event hooks before dispatch commit or before MockBusiness invoke. No production behavior/auth patched;read-only SQL/session-event observer and held invocation timing only. Not real customer/TLS/IdP,universal exactly-once,load/SLO or production acceptance.')
  record_testsuite_property('dispatch_cutoff.'+boundary,json.dumps(facts,sort_keys=True))
  assert sequence.index('dispatch_commit')<sequence.index('revocation_commit'),facts
  assert revoked_while_held is (boundary=='after_commit_before_invoke'),facts
  assert events.count('approval.approved')==events.count('execution.started')==events.count('execution.verified')==1
