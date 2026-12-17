"""Owned loopback HTTPS procurement recovery and a separate receiver-key contract."""
from contextlib import closing
import json,os,ssl
from dataclasses import replace
import httpx,pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from conftest import ctx
from test_business_sandbox import sandbox
from test_flagship_purchase_workflow import login,request_body,decision
from nexus.business_connector import HTTPBusiness,CONTRACT
from nexus.db import Action,Approval,Audit
from nexus.mock_connector import UncertainOutcome
from nexus.worker import run_once

def stored(ledger):
 with closing(ledger.connect()) as db:return db.execute('SELECT intent,payload FROM results ORDER BY intent').fetchall(),db.execute('SELECT id,intent FROM calls ORDER BY id').fetchall()

def configure(ctx,ca,tenant):
 settings=ctx['settings'];settings.business_connector='http';settings.business_base_url='https://localhost/api/v1';settings.business_host='localhost';settings.business_tenant=tenant;settings.business_ca_bundle=str(ca);connector=HTTPBusiness(settings);ctx['app'].state.connector=connector;return settings,connector

def test_governed_tls_lost_response_preserves_effect_and_audit(ctx,sandbox,record_testsuite_property):
 ca,tenant,requests,ledger=sandbox;settings,connector=configure(ctx,ca,tenant);owner=ctx['client'];headers=login(owner,'owner@nexus.local');body=request_body(ctx);key='tls-approved-procurement-0001'
 denied=json.loads(json.dumps(body));denied['request']['arguments']['amount']='25000.01';r=owner.post('/v1/console/actions',headers={**headers,'Idempotency-Key':'tls-policy-denied-0001'},json=denied);assert r.status_code==202 and r.json()['status']=='denied';assert not run_once(ctx['db'],settings,connector) and requests==[] and stored(ledger)==([],[])
 r=owner.post('/v1/console/actions',headers={**headers,'Idempotency-Key':key},json=body);assert r.status_code==202 and r.json()['status']=='awaiting_approval';action=r.json();aid=action['id'];approval=next(x for x in owner.get('/v1/approvals').json() if x['action_id']==aid and x['status']=='pending');assert decision(owner,headers,approval).status_code==403 and not run_once(ctx['db'],settings,connector) and requests==[]
 with TestClient(ctx['app']) as reviewer,TestClient(ctx['app']) as auditor:
  rh=login(reviewer,'reviewer@nexus.local');ah=login(auditor,'auditor@nexus.local');assert decision(reviewer,rh,approval,request_hash='0'*64).status_code==409;assert decision(reviewer,rh,approval).status_code==200
  untrusted=HTTPBusiness(replace(settings,business_ca_bundle=''))
  with pytest.raises(UncertainOutcome):untrusted.lookup(aid,action['envelope'])
  assert requests==[] and ledger.count()==0
  assert run_once(ctx['db'],settings,connector)
  with ctx['db']() as db:
   a=db.get(Action,aid);approved=db.get(Approval,approval['id']);hash_before=a.payload_hash;original_events={(x.id,x.event) for x in db.scalars(select(Audit).where(Audit.action_id==aid))};assert a.status=='outcome_unknown' and a.attempts==1 and a.envelope['arguments']==body['request']['arguments'] and approved.approver_id!=a.requester_id and approved.payload_hash==hash_before
  before=stored(ledger);assert len(before[0])==len(before[1])==1 and before[0][0][0]==before[1][0][1]==aid;effect=json.loads(before[0][0][1]);assert effect['state']=='created' and all(effect[k]==v for k,v in body['request']['arguments'].items());assert requests==[('POST','/api/v1/purchase-requests')]
  repeated=owner.post('/v1/console/actions',headers={**headers,'Idempotency-Key':key},json=body);assert repeated.status_code==202 and repeated.json()['id']==aid
  changed=json.loads(json.dumps(body));changed['request']['arguments']['amount']='13000.00';assert owner.post('/v1/console/actions',headers={**headers,'Idempotency-Key':key},json=changed).status_code==409
  for _ in range(3):assert not run_once(ctx['db'],settings,connector)
  blocked=[]
  for client,h in [(reviewer,rh),(auditor,ah)]:
   response=client.post('/v1/actions/'+aid+'/reconcile',headers=h);assert response.status_code==403 and response.json()['error']['code']=='FORBIDDEN';blocked.append(dict(status=response.status_code,code=response.json()['error']['code']))
  assert stored(ledger)==before and requests==[('POST','/api/v1/purchase-requests')]
  with ctx['db']() as db:assert {(x.id,x.event) for x in db.scalars(select(Audit).where(Audit.action_id==aid))}==original_events
  response=owner.post('/v1/actions/'+aid+'/reconcile',headers=headers);assert response.status_code==200 and response.json()['status']=='verified' and response.json()['verification']['reconciled'] is True and response.json()['verification']['result']==effect
  again=owner.post('/v1/actions/'+aid+'/reconcile',headers=headers);assert again.status_code==409 and again.json()['error']['code']=='NOT_UNKNOWN'
  for _ in range(3):assert not run_once(ctx['db'],settings,connector)
  assert requests==[('POST','/api/v1/purchase-requests'),('GET','/api/v1/operations/'+aid)] and stored(ledger)==before and ledger.count()==1
 with ctx['db']() as db:
  a=db.get(Action,aid);events=[(x.id,x.event) for x in db.scalars(select(Audit).where(Audit.action_id==aid))];assert a.status=='verified' and a.attempts==1 and a.payload_hash==hash_before and a.envelope['arguments']==body['request']['arguments'];assert set(events).issuperset(original_events) and len(events)==len(original_events)+1
 names=[n for _,n in events]
 for name in ['approval.approved','execution.started','execution.outcome_unknown','execution.reconciled']:assert names.count(name)==1
 assert names.count('execution.verified')==0
 record_testsuite_property('tls_procurement.governed',json.dumps(dict(schema=12,policy_denied_before_network=True,authenticated_independent_review=True,wrong_fingerprint_status=409,self_approval_status=403,untrusted_ca_rejected_before_http=True,unknown_after_real_connection_closed=True,duplicate_admission_same_action=True,conflicting_admission_status=409,denied_reconcile=blocked,reconcile_status=200,repeated_verified_reconcile_status=409,receiver_http_methods=['POST','GET'],receiver_result_rows=1,receiver_call_rows=1,stored_receiver_bytes_unchanged=True,exact_arguments_and_original_receipt_verified=True,original_audit_ids_preserved=True,request_fingerprint_unchanged=True,execution_attempts=1,final_status='verified',action_audit_events=names,scope='Authenticated in-process control API and synchronous worker; real loopback HTTPS socket,generated private CA and process-local localhost:443 resolver mapping to owned ephemeral port. Independent local role accounts,not human/customer acceptance. Receiver MockBusiness tables separate from control SQLite; no browser,OS-worker restart,external customer or production acceptance.'),sort_keys=True))

def test_loopback_tls_receiver_duplicate_and_conflicting_key_contract(sandbox,record_testsuite_property):
 ca,tenant,requests,ledger=sandbox;operation='tls-receiver-contract-0001';arguments=dict(supplier_id='SUP-DEMO-104',amount='12500.00',currency='USD',purpose='Synthetic TLS receiver contract');body=dict(operation_id=operation,organization_id='northstar',tenant_id=tenant,arguments=arguments)
 headers={'Authorization':'Bearer '+os.environ['NEXUS_BUSINESS_API_KEY'],'X-Nexus-Contract':CONTRACT,'X-Nexus-Organization':'northstar','X-Nexus-Tenant':tenant,'Idempotency-Key':operation};verify=ssl.create_default_context(cafile=str(ca))
 with httpx.Client(base_url='https://localhost/api/v1',headers=headers,verify=verify,trust_env=False,follow_redirects=False,timeout=3) as client:
  with pytest.raises(httpx.HTTPError):client.post('/purchase-requests',json=body)
  before=stored(ledger);assert len(before[0])==len(before[1])==ledger.count()==1;effect=json.loads(before[0][0][1]);assert effect['state']=='created' and all(effect[k]==v for k,v in arguments.items())
  duplicate=client.post('/purchase-requests',json=body);assert duplicate.status_code==200 and duplicate.json()['result']==effect and stored(ledger)==before
  changed={**body,'arguments':{**arguments,'amount':'13000.00'}};conflict=client.post('/purchase-requests',json=changed);assert conflict.status_code==409 and stored(ledger)==before
  status=client.get('/operations/'+operation);assert status.status_code==200 and status.json()==duplicate.json() and stored(ledger)==before
 assert requests==[('POST','/api/v1/purchase-requests')]*3+[('GET','/api/v1/operations/'+operation)] and ledger.count()==1
 record_testsuite_property('tls_procurement.receiver_contract',json.dumps(dict(first_post_committed_then_connection_closed=True,duplicate_status=200,conflicting_key_status=409,authoritative_lookup_status=200,receiver_http_methods=['POST','POST','POST','GET'],receiver_result_rows=1,receiver_call_rows=1,stored_receiver_bytes_unchanged=True,exact_arguments_and_original_receipt_verified=True,scope='Deliberate duplicate/conflict exercise against owned synthetic HTTPS receiver,not the governed application recovery algorithm or authority to replay uncertain real purchases. One stored MockBusiness result/call despite three explicit contract-test POSTs. No control-plane admission/approval/audit asserted in this separate case.'),sort_keys=True))
