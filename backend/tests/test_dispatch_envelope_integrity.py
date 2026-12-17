"""Malformed persisted JSON must be blocked without starving the next approved purchase.

Direct fixture mutation represents stored-state corruption; public APIs do not
admit these malformed envelopes. No authentication bypass is asserted.
"""
from contextlib import closing
import json
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from conftest import ctx
from test_flagship_purchase_workflow import login,request_body,decision
from nexus.db import Action,Approval,Audit
from nexus.worker import run_once

@pytest.mark.parametrize('corruption',['missing_action','array','null'])
def test_malformed_envelope_blocks_and_next_purchase_progresses(ctx,corruption,record_testsuite_property):
    owner=ctx['client'];headers=login(owner,'owner@nexus.local');body=request_body(ctx);actions=[]
    for suffix in ['corrupt','healthy']:
        response=owner.post('/v1/console/actions',headers={**headers,'Idempotency-Key':'envelope-'+corruption+'-'+suffix},json=body)
        assert response.status_code==202 and response.json()['status']=='awaiting_approval'
        actions.append(response.json()['id'])
    approvals={a['action_id']:a for a in owner.get('/v1/approvals').json() if a['action_id'] in actions}
    with TestClient(ctx['app']) as reviewer:
        rh=login(reviewer,'reviewer@nexus.local')
        for aid in actions:assert decision(reviewer,rh,approvals[aid]).status_code==200
    bad_id,healthy_id=actions
    with ctx['db'].begin() as db:
        bad=db.get(Action,bad_id);healthy=db.get(Action,healthy_id)
        assert bad.status==healthy.status=='queued' and bad.created<healthy.created
        original_hash=bad.payload_hash;original_approval=db.get(Approval,approvals[bad_id]['id']);assert original_approval.payload_hash==original_hash
        invalid={k:v for k,v in bad.envelope.items() if k!='action'} if corruption=='missing_action' else ([] if corruption=='array' else None)
        bad.envelope=invalid
    assert ctx['connector'].count()==0
    # Before the fix this raises KeyError/TypeError and rolls back the claim,
    # leaving the same oldest queued row ahead of healthy work on every poll.
    assert run_once(ctx['db'],ctx['settings'],ctx['connector'])
    with ctx['db']() as db:
        bad=db.get(Action,bad_id);healthy=db.get(Action,healthy_id);approval=db.get(Approval,approvals[bad_id]['id'])
        assert bad.status=='blocked' and bad.reason=='DISPATCH_AUTHORIZATION_CHANGED' and bad.attempts==1
        assert bad.envelope==invalid and bad.payload_hash==original_hash and approval.status=='approved' and approval.payload_hash==original_hash
        assert healthy.status=='queued' and healthy.attempts==0
        blocked_names=[x.event for x in db.scalars(select(Audit).where(Audit.action_id==bad_id))]
        assert blocked_names.count('execution.blocked')==1 and 'execution.started' not in blocked_names
    assert ctx['connector'].count()==0
    assert run_once(ctx['db'],ctx['settings'],ctx['connector'])
    with ctx['db']() as db:
        bad=db.get(Action,bad_id);healthy=db.get(Action,healthy_id);approval=db.get(Approval,approvals[healthy_id]['id'])
        assert bad.status=='blocked' and healthy.status=='verified' and healthy.attempts==1
        assert healthy.verification['matched'] is True and approval.status=='approved' and approval.approver_id!=healthy.requester_id and approval.payload_hash==healthy.payload_hash
        effect=healthy.verification['result'];assert all(effect[k]==v for k,v in body['request']['arguments'].items())
        healthy_names=[x.event for x in db.scalars(select(Audit).where(Audit.action_id==healthy_id))]
        assert healthy_names.count('execution.started')==healthy_names.count('execution.verified')==1
    with closing(ctx['connector'].connect()) as receiver:
        effects=receiver.execute('SELECT intent,payload FROM results ORDER BY intent').fetchall();calls=receiver.execute('SELECT intent FROM calls ORDER BY id').fetchall()
    assert len(effects)==len(calls)==ctx['connector'].count()==1 and effects[0][0]==calls[0][0]==healthy_id and json.loads(effects[0][1])==effect
    assert not run_once(ctx['db'],ctx['settings'],ctx['connector']) and ctx['connector'].count()==1
    record_testsuite_property('dispatch_envelope_integrity.'+corruption,json.dumps(dict(corruption=corruption,malformed_status='blocked',malformed_reason='DISPATCH_AUTHORIZATION_CHANGED',malformed_claims=1,malformed_receiver_effects=0,malformed_original_approval_and_fingerprint_preserved=True,healthy_status='verified',healthy_claims=1,healthy_receiver_effects=1,healthy_receipt_exact=True,stored_result_rows=1,stored_call_rows=1,blocked_audit_events=blocked_names,healthy_audit_events=healthy_names,scope='Authenticated independent approvals;explicit direct mutation of disposable stored JSON,not API admission/authentication bypass. In-process worker and separate synthetic MockBusiness store;no OS-worker restart,real TLS/customer,load,arbitrary database-byte corruption or production acceptance.'),sort_keys=True))
