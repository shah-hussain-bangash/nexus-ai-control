"""Disposable API/component drill; no UI, OS restart, network or production restore."""
import base64
from dataclasses import replace
import hashlib
import json
import os
import time
from unittest.mock import patch

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import select

from nexus.app import create_app
from nexus.backup_drill import LocalKeyOS,records
from nexus import encrypted_backup as sealed
from nexus.cli import seed
from nexus.config import Settings
from nexus.db import Action,Approval,Audit,User,migrate
from nexus.worker import run_once
from test_business_reference import reference,counts
from test_flagship_purchase_workflow import binding,decision,login,request_body


@pytest.mark.parametrize('checkpoint',['approved_queue','revoked_reviewer','committed_unknown'])
def test_purchase_encrypted_copy_recovery(tmp_path,reference,monkeypatch,checkpoint,record_testsuite_property):
    store,gateway,_=reference
    settings=Settings(database_url='sqlite:///'+(tmp_path/'control.db').as_posix(),mock_database=str(tmp_path/'business.db'),secret='disposable-session-'+os.urandom(32).hex(),agent_secret='disposable-agent-'+os.urandom(32).hex(),frontend_dir=str(tmp_path/'no-ui'),mode='local',policy_mode='reference',business_connector='synthetic',live_inference=0)
    app=create_app(settings);recovered=None;timings={};started=time.monotonic()
    try:
        migrate(app.state.engine,app.state.factory);assert seed(app.state.factory,'Test-Only-Password-123!')
        context={'settings':settings,'app':app,'db':app.state.factory}
        _,connector,calls=binding(context,gateway,monkeypatch,mode='lost_response')
        with TestClient(app) as requester,TestClient(app) as reviewer:
            rh=login(requester,'owner@nexus.local');vh=login(reviewer,'reviewer@nexus.local')
            payload=request_body(context);key={'Idempotency-Key':'restore-purchase-0001'}
            response=requester.post('/v1/console/actions',headers={**rh,**key},json=payload)
            assert response.status_code==202 and response.json()['status']=='awaiting_approval';aid=response.json()['id']
            approval=reviewer.get('/v1/approvals').json()[0]
            assert decision(requester,rh,approval).status_code==403
            assert not run_once(app.state.factory,settings,connector) and counts(store)==(0,0)
            assert decision(reviewer,vh,approval).status_code==200
            with app.state.factory() as db:
                approved=db.scalar(select(Approval).where(Approval.action_id==aid));reviewer_id=approved.approver_id;row=db.get(Action,aid)
                assert reviewer_id!=row.requester_id and approved.payload_hash==row.payload_hash and row.status=='queued'
            if checkpoint=='committed_unknown':
                assert run_once(app.state.factory,settings,connector)
                with app.state.factory() as db:assert db.get(Action,aid).status=='outcome_unknown'
                assert counts(store)==(1,1) and [m for m,_ in calls]==['POST']
                assert not run_once(app.state.factory,settings,connector)
            else:assert counts(store)==(0,0) and calls==[]
        # Every source API TestClient is closed; no source worker thread/process was started.
        app.state.engine.dispose()
        source_records=records(tmp_path/'control.db');business_records=records(tmp_path/'business.db')
        with store.connect() as db:
            receiver_snapshot=([tuple(row) for row in db.execute('SELECT * FROM operations ORDER BY operation')],[tuple(row) for row in db.execute('SELECT * FROM synthetic_purchases ORDER BY operation')])
        with app.state.factory() as db:
            original_events=list(db.scalars(select(Audit).where(Audit.action_id==aid)));audit_ids={e.id for e in original_events}
        app.state.engine.dispose()
        archive=tmp_path/'purchase.enc';target=tmp_path/'restored';key_view={sealed.KEY_ENV:base64.b64encode(os.urandom(32)).decode()}
        with patch.object(sealed,'os',LocalKeyOS(key_view)):
            t=time.monotonic();saved=sealed.encrypted_backup(settings,archive,quiesced=True);timings['encrypted_backup_ms']=round((time.monotonic()-t)*1000,3)
            assert saved['encrypted_by_application'] and not saved['key_stored_in_archive'] and not saved['restore_verified']
            archive_hash=hashlib.sha256(archive.read_bytes()).hexdigest();good_key=key_view[sealed.KEY_ENV]
            key_view[sealed.KEY_ENV]=base64.b64encode(os.urandom(32)).decode()
            with pytest.raises(RuntimeError):sealed.recover_encrypted_sqlite(archive,target)
            assert not target.exists();key_view[sealed.KEY_ENV]=good_key
            t=time.monotonic();copy=sealed.recover_encrypted_sqlite(archive,target);timings['authenticated_copy_ms']=round((time.monotonic()-t)*1000,3)
            assert copy['authenticated'] and copy['isolated_copy_created'] and not any(copy[n] for n in ['active_data_overwritten','application_started','restore_verified','postgresql_restore_verified'])
            with pytest.raises(FileExistsError):sealed.recover_encrypted_sqlite(archive,target)
        assert records(target/'control.sqlite3')==source_records and records(target/'business.sqlite3')==business_records
        receiver_before=counts(store)
        # Receiver storage remains outside the backup/copy and is never rolled back.
        restored_settings=replace(settings,database_url='sqlite:///'+(target/'control.sqlite3').as_posix(),mock_database=str(target/'business.sqlite3'))
        t=time.monotonic();recovered=create_app(restored_settings)
        rctx={'app':recovered,'settings':restored_settings,'db':recovered.state.factory}
        _,new_connector,new_calls=binding(rctx,gateway,monkeypatch,mode='lost_response' if checkpoint=='approved_queue' else 'normal')
        if checkpoint=='revoked_reviewer':
            # Explicit disposable fixture fault injection after copy; not real IdP/offboarding acceptance.
            with recovered.state.factory.begin() as db:db.get(User,reviewer_id).active=0
        with TestClient(recovered) as api:
            ready=api.get('/health/ready');assert ready.status_code==200 and ready.json()['schema_version']==12
            assert api.get('/v1/me').status_code==401
            headers=login(api,'owner@nexus.local');timings['restored_component_ready_login_ms']=round((time.monotonic()-t)*1000,3)
            with recovered.state.factory() as db:
                row=db.get(Action,aid);assert row.status==('outcome_unknown' if checkpoint=='committed_unknown' else 'queued')
                assert {e.id for e in db.scalars(select(Audit).where(Audit.action_id==aid))}==audit_ids
            if checkpoint=='revoked_reviewer':
                assert run_once(recovered.state.factory,restored_settings,new_connector)
                with recovered.state.factory() as db:
                    row=db.get(Action,aid);assert row.status=='blocked' and row.reason=='DISPATCH_AUTHORIZATION_CHANGED'
                assert counts(store)==(0,0) and calls==new_calls==[]
            else:
                if checkpoint=='approved_queue':
                    assert run_once(recovered.state.factory,restored_settings,new_connector)
                    assert counts(store)==(1,1) and [m for m,_ in new_calls]==['POST']
                for _ in range(3):assert not run_once(recovered.state.factory,restored_settings,new_connector)
                assert counts(store)==(1,1)
                t=time.monotonic();response=api.post('/v1/actions/'+aid+'/reconcile',headers=headers);timings['authoritative_lookup_reconciliation_ms']=round((time.monotonic()-t)*1000,3)
                assert response.status_code==200 and response.json()['status']=='verified' and response.json()['verification']['reconciled'] is True
                assert response.json()['verification']['result']['amount']=='12500.00'
                replay=api.post('/v1/console/actions',headers={**headers,**key},json=payload)
                assert replay.status_code==202 and replay.json()['id']==aid
                changed={**payload,'request':{**payload['request'],'arguments':{**payload['request']['arguments'],'amount':'13000.00'}}}
                assert api.post('/v1/console/actions',headers={**headers,**key},json=changed).status_code==409
                assert counts(store)==(1,1)
                assert [m for m,_ in calls+new_calls]==['POST','GET']
            for _ in range(3):assert not run_once(recovered.state.factory,restored_settings,new_connector)
        with recovered.state.factory() as db:
            row=db.get(Action,aid);events=list(db.scalars(select(Audit).where(Audit.action_id==aid)));names=[e.event for e in events]
            assert audit_ids.issubset({e.id for e in events}) and row.attempts==1
            if checkpoint=='revoked_reviewer':assert names.count('execution.blocked')==1 and 'execution.started' not in names
            else:assert row.status=='verified' and names.count('execution.started')==names.count('execution.outcome_unknown')==names.count('execution.reconciled')==1
            final_status=row.status;claims=row.attempts
        with store.connect() as db:
            purchase_rows=db.execute('SELECT * FROM synthetic_purchases').fetchall()
            assert len(purchase_rows)==(0 if checkpoint=='revoked_reviewer' else 1)
            operations=db.execute('SELECT tenant,organization,operation,kind,result FROM operations').fetchall()
            if purchase_rows:
                purchase=purchase_rows[0]
                assert (purchase[0],purchase[1],purchase[2])==('demo-tenant','northstar',aid)
                assert json.loads(purchase[4])==payload['request']['arguments']
                assert len(operations)==1 and operations[0][2]==aid and operations[0][3]=='purchase:create'
                stored_receipt=json.loads(operations[0][4])
                assert stored_receipt['result']==response.json()['verification']['result'] and stored_receipt['result']['external_ref']==purchase[3]
            else:assert not operations
            if checkpoint=='committed_unknown':
                assert receiver_snapshot==([tuple(row) for row in db.execute('SELECT * FROM operations ORDER BY operation')],[tuple(row) for row in db.execute('SELECT * FROM synthetic_purchases ORDER BY operation')])
        assert records(tmp_path/'control.db')==source_records and records(tmp_path/'business.db')==business_records
        assert hashlib.sha256(archive.read_bytes()).hexdigest()==archive_hash
        result={'checkpoint':checkpoint,'final_status':final_status,'schema':12,'independent_reviewer':True,'wrong_key_no_destination':True,'existing_destination_rejected':True,'source_rows_unchanged':True,'all_snapshot_rows_equal_before_activation':True,'original_action_audit_ids_preserved':True,'receiver_outside_snapshot':True,'receiver_counts_before_copy_activation':receiver_before,'receiver_operation_count':counts(store)[0],'receiver_purchase_rows':len(purchase_rows),'transport_methods':[m for m,_ in calls+new_calls],'source_transport_methods':[m for m,_ in calls],'restored_transport_methods':[m for m,_ in new_calls],'worker_claim_attempts':claims,'receiver_exact_arguments_and_receipt_verified':checkpoint!='revoked_reviewer','preexisting_committed_receiver_rows_unchanged':True if checkpoint=='committed_unknown' else None,'audit_events':names,'timings_ms':timings,'encrypted_archive_bytes':archive.stat().st_size,'total_case_ms':round((time.monotonic()-started)*1000,3),'scope':'Synthetic API/MockTransport reference receiver and synchronous worker components; quiesced encrypted SQLite copy, no restored migration/seed, no real network/TLS/UI/OS-process restart or production cutover/RPO/RTO. Revocation case uses explicit restored-fixture DB change; worker claim counter is not external dispatch count.'}
        record_testsuite_property('procurement.encrypted_recovery.'+checkpoint,json.dumps(result,sort_keys=True))
    finally:
        app.state.engine.dispose()
        if recovered:recovered.state.engine.dispose()
