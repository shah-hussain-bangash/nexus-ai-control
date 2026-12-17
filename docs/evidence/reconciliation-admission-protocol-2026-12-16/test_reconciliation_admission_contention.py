"""Bounded SQLite characterization, not a capacity or production acceptance test."""
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from collections import Counter
import json,threading,time
from fastapi.testclient import TestClient
import httpx,pytest
from sqlalchemy import event,select
from conftest import ctx
from test_business_reference import reference,counts
from test_flagship_purchase_workflow import binding,decision,login,request_body
from nexus.business_connector import HTTPBusiness
from nexus.db import Action,Approval,Audit
from nexus.worker import run_once

@pytest.mark.parametrize('lookup_outcome',['receipt','unavailable'])
def test_reconciliation_holds_admission_but_preserves_purchase(ctx,reference,monkeypatch,lookup_outcome,record_testsuite_property):
    store,gateway,_=reference
    settings,_,_=binding(ctx,gateway,monkeypatch)
    held=threading.Event();release=threading.Event();write_entered=threading.Event()
    calls=[];marks={};lock=threading.Lock();pause=[True]
    def stamp(name):
        with lock:marks[name]=time.monotonic()
    def send(request):
        assert request.url.host=='reference.customer.invalid'
        with lock:calls.append(request.method)
        if request.method=='GET' and pause[0]:
            stamp('lookup_enter');held.set()
            assert release.wait(10),'Harness failed to release controlled lookup within 10 seconds'
            stamp('lookup_release')
            if lookup_outcome=='unavailable':raise httpx.ReadTimeout('Synthetic unavailable lookup',request=request)
        response=gateway.request(request.method,request.url.path,headers=dict(request.headers),content=request.content)
        if request.method=='POST':
            assert response.status_code==201
            raise httpx.ReadTimeout('Synthetic response loss after actual stored purchase',request=request)
        return httpx.Response(response.status_code,headers={'Content-Type':'application/json'},content=response.content)
    connector=HTTPBusiness(settings,transport=httpx.MockTransport(send));ctx['app'].state.connector=connector
    def before(conn,cursor,statement,parameters,context,many):
        if held.is_set() and not release.is_set() and statement.lstrip().lower().startswith('update organizations'):
            stamp('admission_sql_enter');write_entered.set()
    def after(conn,cursor,statement,parameters,context,many):
        if write_entered.is_set() and statement.lstrip().lower().startswith('update organizations'):
            stamp('admission_sql_exit')
    with TestClient(ctx['app']) as requester,TestClient(ctx['app']) as reviewer,TestClient(ctx['app']) as observer:
        rh=login(requester,'owner@nexus.local');vh=login(reviewer,'reviewer@nexus.local');oh=login(observer,'owner@nexus.local')
        payload=request_body(ctx)
        first=requester.post('/v1/console/actions',headers={**rh,'Idempotency-Key':'contention-initial-0001'},json=payload)
        assert first.status_code==202 and first.json()['status']=='awaiting_approval'
        aid=first.json()['id'];approval=next(x for x in reviewer.get('/v1/approvals').json() if x['action_id']==aid)
        assert decision(requester,rh,approval).status_code==403
        assert decision(reviewer,vh,approval).status_code==200
        assert run_once(ctx['db'],settings,connector) and counts(store)==(1,1)
        with ctx['db']() as db:
            row=db.get(Action,aid);assert row.status=='outcome_unknown' and row.attempts==1
            original_hash=row.payload_hash;original_envelope=row.envelope
        second_payload=json.loads(json.dumps(payload));second_payload['request']['arguments']['purpose']='Synthetic second request while reconciliation is held'
        def reconcile():
            stamp('reconcile_start');response=requester.post('/v1/actions/'+aid+'/reconcile',headers=rh);stamp('reconcile_end');return response
        def submit():
            stamp('admission_start');response=observer.post('/v1/console/actions',headers={**oh,'Idempotency-Key':'contention-follower-0001'},json=second_payload);stamp('admission_end');return response
        event.listen(ctx['app'].state.engine,'before_cursor_execute',before);event.listen(ctx['app'].state.engine,'after_cursor_execute',after)
        try:
            with ThreadPoolExecutor(max_workers=2) as pool:
                recovery=pool.submit(reconcile)
                try:
                    assert held.wait(10)
                    admission=pool.submit(submit)
                    assert write_entered.wait(10),'Concurrent admission did not reach organization write'
                    try:admission.result(timeout=.25)
                    except TimeoutError:pass
                    else:pytest.fail('Expected admission to wait at the observed SQLite organization write')
                    # Read-only API stays available in this one controlled SQLite schedule.
                    t=time.monotonic();visible=reviewer.get('/v1/actions/'+aid);read_ms=(time.monotonic()-t)*1000
                    assert visible.status_code==200 and visible.json()['status']=='outcome_unknown'
                    assert counts(store)==(1,1) and calls==['POST','GET']
                    with ctx['db']() as db:assert len(list(db.scalars(select(Action))))==1
                    stamp('controller_release');release.set()
                    rec=recovery.result(timeout=10);following=admission.result(timeout=10)
                finally:release.set()
        finally:
            event.remove(ctx['app'].state.engine,'before_cursor_execute',before);event.remove(ctx['app'].state.engine,'after_cursor_execute',after)
        assert following.status_code==202 and following.json()['status']=='awaiting_approval'
        bid=following.json()['id'];assert bid!=aid
        assert marks['lookup_enter']<marks['admission_sql_enter']<marks['controller_release']<=marks['lookup_release']<marks['admission_sql_exit']<=marks['admission_end']
        if lookup_outcome=='receipt':assert rec.status_code==200 and rec.json()['status']=='verified'
        else:
            assert rec.status_code==503 and 'RECONCILIATION_UNAVAILABLE' in rec.text
            with ctx['db']() as db:assert db.get(Action,aid).status=='outcome_unknown'
            assert not run_once(ctx['db'],settings,connector) and counts(store)==(1,1)
            pause[0]=False
            retry=requester.post('/v1/actions/'+aid+'/reconcile',headers=rh)
            assert retry.status_code==200 and retry.json()['status']=='verified'
        assert not run_once(ctx['db'],settings,connector)
        with ctx['db']() as db:
            old=db.get(Action,aid);new=db.get(Action,bid)
            assert old.status=='verified' and old.attempts==1 and old.payload_hash==original_hash and old.envelope==original_envelope
            assert old.verification['reconciled'] is True
            assert new.status=='awaiting_approval' and new.attempts==0
            appr=db.scalar(select(Approval).where(Approval.action_id==aid));pending=db.scalar(select(Approval).where(Approval.action_id==bid))
            assert appr.status=='approved' and appr.approver_id!=old.requester_id and appr.payload_hash==original_hash
            assert pending.status=='pending' and pending.payload_hash==new.payload_hash
            names=Counter(x.event for x in db.scalars(select(Audit).where(Audit.action_id==aid)))
            assert names['execution.started']==names['execution.outcome_unknown']==names['execution.reconciled']==1
            assert names['execution.verified']==names['execution.late_result_ignored']==0
            assert not any(x.event=='execution.started' for x in db.scalars(select(Audit).where(Audit.action_id==bid)))
            receipt=old.verification['result'];assert receipt['external_ref']==old.external_ref
        with store.connect() as db:
            rows=db.execute('SELECT operation,external_ref,arguments FROM synthetic_purchases').fetchall()
            assert len(rows)==1 and rows[0][0]==aid and rows[0][1]==receipt['external_ref'] and json.loads(rows[0][2])==payload['request']['arguments']
            persisted=db.execute('SELECT operation,result FROM operations').fetchall()
            assert len(persisted)==1 and persisted[0][0]==aid and json.loads(persisted[0][1])['result']==receipt
        assert counts(store)==(1,1) and calls==(['POST','GET'] if lookup_outcome=='receipt' else ['POST','GET','GET'])
        report=dict(case=lookup_outcome,observation='admission waits for reconciliation write transaction; read-only request completes during held lookup',hold_after_sql_entry_minimum_seconds=.25,measurement_ms={k:round(v,3) for k,v in {'read_during_hold':read_ms,'lookup_held':1000*(marks['lookup_release']-marks['lookup_enter']),'admission_sql':1000*(marks['admission_sql_exit']-marks['admission_sql_enter']),'submit_api':1000*(marks['admission_end']-marks['admission_start']),'reconcile_api':1000*(marks['reconcile_end']-marks['reconcile_start'])}.items()},first_reconcile_http_status=rec.status_code,following_http_status=following.status_code,final_states={'original':'verified','follower':'awaiting_approval'},original_claims=1,follower_claims=0,receiver_operations=1,receiver_purchases=1,transport_counts=dict(Counter(calls)),original_audit_counts=dict(names),stored_arguments_and_receipt_match=True,scope='One controlled same-organization SQLite schedule per outcome; in-process clients and MockTransport. Artificial event gate is not real network latency, HTTP timeout validation, PostgreSQL contention, multi-host capacity, percentile or production acceptance. Unavailable lookup is injected, followed by one explicit read-only reconciliation, never purchase replay.')
        record_testsuite_property('reconciliation_admission.'+lookup_outcome,json.dumps(report,sort_keys=True))
