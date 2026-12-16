"""Bounded local approved-action burst, not UI/HTTP-network or load acceptance."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import json,math,os,threading,time

from fastapi.testclient import TestClient
import httpx
import pytest
from sqlalchemy import select
from nexus.app import create_app
from nexus.business_connector import HTTPBusiness
from nexus.cli import seed
from nexus.config import Settings
from nexus.db import Action,Approval,Audit,migrate
from nexus.worker import run_once
from test_business_reference import reference,counts
from test_flagship_purchase_workflow import binding,decision,login,request_body


def sample_summary(values):
    ordered=sorted(values)
    return {'samples':len(ordered),'min':round(min(ordered),3),'mean':round(sum(ordered)/len(ordered),3),'max':round(max(ordered),3),'p95_nearest_rank':round(ordered[max(0,math.ceil(.95*len(ordered))-1)],3)}


@pytest.mark.parametrize('size,workers',[(8,2),(16,4)])
def test_independently_approved_purchase_burst(tmp_path,reference,monkeypatch,size,workers,record_testsuite_property):
    assert size<=16 and workers<=4
    store,gateway,_=reference
    config=Settings(database_url='sqlite:///'+(tmp_path/'control.db').as_posix(),mock_database=str(tmp_path/'unused-business.db'),secret='disposable-session-'+os.urandom(32).hex(),agent_secret='disposable-agent-'+os.urandom(32).hex(),frontend_dir=str(tmp_path/'no-ui'),mode='local',policy_mode='reference',business_connector='synthetic',live_inference=0)
    app=create_app(config);factory=app.state.factory
    try:
        migrate(app.state.engine,factory);assert seed(factory,'Test-Only-Password-123!')
        context={'app':app,'settings':config,'db':factory};settings,_,_=binding(context,gateway,monkeypatch,mode='normal')
        actions={};calls=[];lock=threading.Lock();lost=[False]
        def send(request):
            assert request.url.scheme=='https' and request.url.host=='reference.customer.invalid'
            operation=request.headers['Idempotency-Key'];assert operation in actions
            start=time.monotonic();response=gateway.request(request.method,request.url.path,headers=dict(request.headers),content=request.content)
            with lock:
                calls.append({'method':request.method,'case_index':actions[operation]['index'],'status':response.status_code,'gateway_request_ms':round((time.monotonic()-start)*1000,3)})
                lose=request.method=='POST' and actions[operation]['index']==0 and not lost[0]
                if lose:lost[0]=True
            if request.method=='POST':assert response.status_code==201
            if lose:raise httpx.ReadTimeout('Synthetic response lost after receiver committed purchase',request=request)
            return httpx.Response(response.status_code,headers={'Content-Type':'application/json'},content=response.content)
        connector=HTTPBusiness(settings,transport=httpx.MockTransport(send));app.state.connector=connector
        admission_ms=[];review_ms=[]
        with TestClient(app) as requester,TestClient(app) as reviewer:
            rh=login(requester,'owner@nexus.local');vh=login(reviewer,'reviewer@nexus.local')
            start=time.monotonic()
            for i in range(size):
                payload=request_body(context);payload['request']['arguments']['purpose']='Synthetic bounded approved purchase '+str(i)
                t=time.monotonic();result=requester.post('/v1/console/actions',headers={**rh,'Idempotency-Key':'approved-burst-'+str(i)+'-0001'},json=payload);admission_ms.append((time.monotonic()-t)*1000)
                assert result.status_code==202 and result.json()['status']=='awaiting_approval';aid=result.json()['id'];actions[aid]={'index':i,'payload':payload}
                pending=[p for p in reviewer.get('/v1/approvals').json() if p['action']['id']==aid and p['status']=='pending'];assert len(pending)==1;approval=pending[0]
                if i==0:assert decision(requester,rh,approval).status_code==403
                t=time.monotonic();approved=decision(reviewer,vh,approval);review_ms.append((time.monotonic()-t)*1000);assert approved.status_code==200
            admission_phase=time.monotonic()-start
            assert calls==[] and counts(store)==(0,0)
            with factory() as db:
                queued=list(db.scalars(select(Action)));assert len(queued)==size and all(a.status=='queued' for a in queued)
                for action in queued:
                    approval=db.scalar(select(Approval).where(Approval.action_id==action.id));assert approval.status=='approved' and approval.approver_id!=action.requester_id and approval.payload_hash==action.payload_hash
            before=requester.get('/v1/runtime-operations').json();assert before['actions']=={'queued':size} and before['pending_unexpired_approvals']==0
            barrier=threading.Barrier(workers)
            def drain(index):
                barrier.wait(timeout=10);n=0;deadline=time.monotonic()+30
                while time.monotonic()<deadline:
                    if run_once(factory,settings,connector):n+=1;continue
                    with factory() as db:remaining=db.scalar(select(Action.id).where(Action.status=='queued').limit(1))
                    if remaining is None:return {'worker':index,'claims_completed':n}
                    time.sleep(.002)
                raise AssertionError('Bounded worker burst did not drain within30 seconds')
            t=time.monotonic()
            with ThreadPoolExecutor(max_workers=workers) as pool:claims=list(pool.map(drain,range(workers)))
            burst_seconds=time.monotonic()-t
            assert sum(c['claims_completed'] for c in claims)==size
            with factory() as db:
                rows=list(db.scalars(select(Action)));assert Counter(a.status for a in rows)=={'verified':size-1,'outcome_unknown':1} and all(a.attempts==1 for a in rows)
                unknown=next(a.id for a in rows if a.status=='outcome_unknown');assert actions[unknown]['index']==0
            assert counts(store)==(size,size) and len(calls)==size and all(c['method']=='POST' for c in calls)
            for _ in range(3):assert not run_once(factory,settings,connector)
            uncertain=requester.get('/v1/runtime-operations').json();assert uncertain['actions']=={'verified':size-1,'outcome_unknown':1} and uncertain['recent_execution_failures']==0
            t=time.monotonic();result=requester.post('/v1/actions/'+unknown+'/reconcile',headers=rh);reconciliation_ms=round((time.monotonic()-t)*1000,3)
            assert result.status_code==200 and result.json()['status']=='verified' and result.json()['verification']['reconciled'] is True
            final=requester.get('/v1/runtime-operations').json();assert final['actions']=={'verified':size} and final['expired_executing_claims']==0 and final['recent_execution_failures']==0
        with factory() as db:
            saved=list(db.scalars(select(Action)));events=list(db.scalars(select(Audit)));assert all(a.status=='verified' and a.attempts==1 for a in saved)
            for action in saved:
                names=[e.event for e in events if e.action_id==action.id];assert names.count('approval.approved')==names.count('execution.started')==1
                if action.id==unknown:assert names.count('execution.outcome_unknown')==names.count('execution.reconciled')==1 and 'execution.verified' not in names
                else:assert names.count('execution.verified')==1 and 'execution.outcome_unknown' not in names
        with store.connect() as db:
            purchases=db.execute('SELECT tenant,organization,operation,external_ref,arguments FROM synthetic_purchases').fetchall();operations=db.execute('SELECT operation,result FROM operations').fetchall()
            assert len(purchases)==len(operations)==size and len({p[3] for p in purchases})==size
            receipts={op:json.loads(raw)['result'] for op,raw in operations}
            for tenant,org,operation,ref,raw in purchases:
                assert (tenant,org)==('demo-tenant','northstar') and operation in actions
                arguments=json.loads(raw);assert arguments==actions[operation]['payload']['request']['arguments']
                assert receipts[operation]['external_ref']==ref and all(receipts[operation][k]==v for k,v in arguments.items())
        assert counts(store)==(size,size) and len(calls)==size+1 and sum(c['method']=='POST' for c in calls)==size and sum(c['method']=='GET' for c in calls)==1
        assert all(n==1 for n in Counter(c['case_index'] for c in calls if c['method']=='POST').values())
        report={'actions':size,'amount_per_action_usd':'12500.00','worker_threads':workers,'independent_approvals':size,'initial_queue':size,'initial_receiver_rows':0,'before_reconciliation':{'verified':size-1,'outcome_unknown':1,'actual_receiver_purchase_rows':size},'final':{'verified':size,'actual_receiver_operations':size,'actual_receiver_purchase_rows':size,'claim_attempts_per_action':1,'exact_stored_arguments_receipts_and_audit_verified':True,'unexpected_action_failures':0},'transport_counts':{'POST':size,'GET':1},'per_worker_claim_counts':claims,'measurement':{'serial_admission_and_review_phase_seconds':round(admission_phase,6),'submit_api_ms':sample_summary(admission_ms),'decision_api_ms':sample_summary(review_ms),'approved_queue_worker_phase_seconds':round(burst_seconds,6),'actions_consumed_per_worker_phase_second':round(size/burst_seconds,3),'unknown_reconciliation_api_ms':reconciliation_ms},'operator_signals':{'before':{'actions':before['actions'],'pending_unexpired_approvals':before['pending_unexpired_approvals']},'uncertain':{'actions':uncertain['actions'],'recent_execution_failures':uncertain['recent_execution_failures']},'after':{'actions':final['actions'],'expired_executing_claims':final['expired_executing_claims'],'recent_execution_failures':final['recent_execution_failures']}},'gateway_requests':calls,'scope':'Two bounded synthetic approved-action batches at8/2 and16/4, authenticated in-process API, serial submit/review then concurrent synchronous worker threads and MockTransport receiver. No real network/TLS/UI/OS worker/multi-host/arrival-rate/soak/CPU-RSS/load acceptance. Human think time/login/setup excluded; all24 actions are distinct synthetic purchases, not real money. One injected lost response per batch is expected, not an unexpected failure. Nearest-rank p95 over8/16 samples is descriptive, not tail-SLO evidence.'}
        record_testsuite_property('approved_purchase_burst.'+str(size)+'x'+str(workers),json.dumps(report,sort_keys=True))
    finally:app.state.engine.dispose()
