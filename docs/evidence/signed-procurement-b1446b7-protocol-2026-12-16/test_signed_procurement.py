"""One recovered TLS purchase -> scoped signed metadata -> explicit-key offline verification."""
from contextlib import closing
import copy,hashlib,json,os,subprocess,sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from conftest import ctx
from test_business_sandbox import sandbox
from test_flagship_purchase_workflow import login,request_body,decision
from nexus.business_connector import HTTPBusiness
from nexus.audit_signature import canonical,key_id,verify
from nexus.db import Action,Approval,Audit
from nexus.worker import run_once

def stored(ledger):
 with closing(ledger.connect()) as db:return dict(results=db.execute('SELECT intent,payload FROM results ORDER BY intent').fetchall(),calls=db.execute('SELECT id,intent FROM calls ORDER BY id').fetchall())

def test_recovered_tls_purchase_signed_metadata(ctx,sandbox,tmp_path,record_testsuite_property):
 ca,tenant,requests,ledger=sandbox;settings=ctx['settings'];settings.business_connector='http';settings.business_base_url='https://localhost/api/v1';settings.business_host='localhost';settings.business_tenant=tenant;settings.business_ca_bundle=str(ca);connector=HTTPBusiness(settings);ctx['app'].state.connector=connector;owner=ctx['client'];headers=login(owner,'owner@nexus.local')
 assert owner.get('/v1/signed-audit-evidence').json()['enabled'] is False
 key=Ed25519PrivateKey.generate();public=key.public_key().public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo);identity=key_id(key.public_key());private=tmp_path/'fixture-private.pem';private.write_bytes(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()));settings.audit_signing_key_file=str(private)
 body=request_body(ctx);admitted=owner.post('/v1/console/actions',headers={**headers,'Idempotency-Key':'signed-recovered-purchase-0001'},json=body);assert admitted.status_code==202 and admitted.json()['status']=='awaiting_approval';aid=admitted.json()['id'];approval=next(a for a in owner.get('/v1/approvals').json() if a['action_id']==aid);assert decision(owner,headers,approval).status_code==403
 with TestClient(ctx['app']) as reviewer:
  rh=login(reviewer,'reviewer@nexus.local');assert decision(reviewer,rh,approval).status_code==200
 assert run_once(ctx['db'],settings,connector)
 with ctx['db']() as db:
  action=db.get(Action,aid);assert action.status=='outcome_unknown' and action.attempts==1;fingerprint=action.payload_hash;initial_events={(e.id,e.event) for e in db.scalars(select(Audit).where(Audit.action_id==aid))}
 before=stored(ledger);assert len(before['results'])==len(before['calls'])==1 and before['results'][0][0]==before['calls'][0][1]==aid;effect=json.loads(before['results'][0][1]);assert all(effect[k]==v for k,v in body['request']['arguments'].items())
 recovered=owner.post('/v1/actions/'+aid+'/reconcile',headers=headers);assert recovered.status_code==200 and recovered.json()['status']=='verified' and recovered.json()['verification']['result']==effect
 assert requests==[('POST','/api/v1/purchase-requests'),('GET','/api/v1/operations/'+aid)] and stored(ledger)==before
 for _ in range(3):assert not run_once(ctx['db'],settings,connector)
 with ctx['db']() as db:
  a=db.get(Action,aid);approved=db.get(Approval,approval['id']);events=[dict(id=e.id,event=e.event,actor=e.actor,action_id=e.action_id,trace_id=e.trace_id,created_at_us=int(e.created*1000000)) for e in db.scalars(select(Audit).where(Audit.action_id==aid))]
  assert a.status=='verified' and a.attempts==1 and a.payload_hash==approved.payload_hash==fingerprint and approved.approver_id!=a.requester_id and approved.policy_version==a.policy_version
  assert {(e['id'],e['event']) for e in events}.issuperset(initial_events)
  rows=list(db.scalars(select(Audit).where(Audit.org_id=='northstar',Audit.env=='staging')));all_ids={e.id for e in rows};assert len(rows)<200
 overview=owner.get('/v1/signed-audit-evidence').json();assert overview['available'] and overview['key_id']==identity and overview['public_key_pem'].encode()==public
 data=dict(expected_key_id=identity,limit=200,note='Synthetic recovered procurement metadata only.');h={**headers,'Idempotency-Key':'signed-procurement-export-0001'};made=owner.post('/v1/signed-audit-evidence',headers=h,json=data);assert made.status_code==201;receipt=made.json();assert not receipt['truncated'] and receipt['key_id']==identity
 downloaded=owner.get('/v1/signed-audit-evidence/'+receipt['id']);assert downloaded.status_code==200;envelope=downloaded.json();raw=canonical(envelope);assert {e['id'] for e in envelope['payload']['records']}==all_ids
 signed_action=[e for e in envelope['payload']['records'] if e['action_id']==aid];assert sorted(signed_action,key=lambda x:x['id'])==sorted(events,key=lambda x:x['id'])
 assert all(set(e)=={'id','event','actor','action_id','trace_id','created_at_us'} for e in envelope['payload']['records'])
 assert 'detail' not in json.dumps(envelope) and fingerprint not in json.dumps(envelope) and effect['external_ref'] not in json.dumps(envelope)
 assert verify(raw,public,'northstar','staging')['authenticated_signature']
 offline=tmp_path/'offline';offline.mkdir();(offline/'signed.json').write_bytes(raw);(offline/'fixture-trust-anchor.pem').write_bytes(public);other=Ed25519PrivateKey.generate().public_key().public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo);(offline/'wrong-public.pem').write_bytes(other);changed=copy.deepcopy(envelope);changed['payload']['records'][0]['event']='tampered.event';(offline/'tampered.json').write_bytes(canonical(changed))
 env={k:v for k,v in os.environ.items() if not k.startswith('NEXUS_') and k not in ['PYTHONPATH','PYTHONHOME']};backend=Path(__import__('nexus').__file__).resolve().parent.parent;env.update(PYTHONPATH=str(backend),PYTHONDONTWRITEBYTECODE='1');outcomes=[]
 for name,evidence,anchor,workspace,expected in [('valid','signed.json','fixture-trust-anchor.pem','northstar',0),('tampered','tampered.json','fixture-trust-anchor.pem','northstar',1),('wrong_key','signed.json','wrong-public.pem','northstar',1),('wrong_scope','signed.json','fixture-trust-anchor.pem','other',1)]:
  q=subprocess.run([sys.executable,'-B','-m','nexus.audit_signature','--evidence',evidence,'--public-key',anchor,'--workspace',workspace,'--environment','staging'],cwd=offline,env=env,capture_output=True,text=True,encoding='utf-8',timeout=20);assert q.returncode==expected and not q.stderr;result=json.loads(q.stdout);assert result['authenticated_signature'] is (expected==0);outcomes.append(dict(name=name,exit_code=q.returncode,result=result))
 repeated=owner.post('/v1/signed-audit-evidence',headers=h,json=data);assert repeated.status_code==201 and repeated.json()['id']==receipt['id'] and owner.get('/v1/signed-audit-evidence/'+receipt['id']).json()==envelope
 assert stored(ledger)==before and len(requests)==2 and ledger.count()==1
 with ctx['db']() as db:assert db.get(Action,aid).attempts==1 and {(e.id,e.event) for e in db.scalars(select(Audit).where(Audit.action_id==aid))}=={(e['id'],e['event']) for e in events}
 # Public projection is deliberately limited to synthetic rows and public key;no private key/DB/token copy.
 public_record=dict(application_source='b1446b761433e6b5e4e0bcd75f51127e37aa7c4b',action_id=aid,request_fingerprint=fingerprint,receipt=effect,stored_receiver_rows=before,action_audit_records=events,snapshot_receipt=receipt,cli_outcomes=outcomes,scope='Synthetic unsigned join of receipt/fingerprint/rows to signed metadata action IDs;receipt contents and fingerprint are not authenticated by the snapshot signature.')
 destination=Path(os.environ['NEXUS_TEST_PUBLIC_EVIDENCE_DIR']);destination.mkdir(exist_ok=True);(destination/'signed-metadata.json').write_bytes(raw);(destination/'fixture-public-key.pem').write_bytes(public);(destination/'wrong-fixture-public-key.pem').write_bytes(other);(destination/'tampered-metadata.json').write_bytes(canonical(changed));(destination/'selected-synthetic-records.json').write_bytes((json.dumps(public_record,indent=2)+'\n').encode())
 names=[e['event'] for e in events]
 for name in ['approval.approved','execution.started','execution.outcome_unknown','execution.reconciled']:assert names.count(name)==1
 assert names.count('execution.verified')==0
 record_testsuite_property('signed_procurement',json.dumps(dict(action_id=aid,authenticated_independent_approval=True,self_approval_status=403,receiver_methods=['POST','GET'],stored_effects=1,stored_calls=1,execution_claims=1,final_status='verified',original_approval_fingerprint_audit_preserved=True,business_rows_byte_identical=True,signature_key_id=identity,metadata_records=len(envelope['payload']['records']),signed_action_records=len(signed_action),snapshot_untruncated=True,snapshot_intent_replay_same_snapshot=True,offline_cli_outcomes=[dict(name=x['name'],exit_code=x['exit_code']) for x in outcomes],fixture_anchor_generated_before_export=True,production_key_trust_accepted=False,receipt_contents_signed=False,audit_completeness_or_immutability_accepted=False,production_acceptance=False,scope='One synthetic recovered real-TLS purchase through signed bounded metadata export and unchanged standalone CLI. Disposable fixture key/anchor,not independently trusted organization custody. No metadata detail/receipt/fingerprint authentication,DB completeness,pre-export immutability,independent timestamping,retention,universal exactly-once or customer/production acceptance.'),sort_keys=True))
