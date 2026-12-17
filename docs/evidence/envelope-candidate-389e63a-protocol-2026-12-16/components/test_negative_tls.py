"""Frozen synthetic HTTPS fault schedules; product code is unmodified."""
from contextlib import closing
import hashlib
import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from conftest import ctx
import test_business_sandbox as receiver
from test_business_sandbox import sandbox
from test_flagship_purchase_workflow import login, request_body, decision
from nexus.business_connector import HTTPBusiness
from nexus.db import Action, Approval, Audit
from nexus.worker import run_once


def stored(ledger):
    with closing(ledger.connect()) as db:
        return dict(results=db.execute('SELECT intent,payload FROM results ORDER BY intent').fetchall(),
                    calls=db.execute('SELECT id,intent FROM calls ORDER BY id').fetchall())


@pytest.fixture
def faulty_lookup_server(monkeypatch):
    """Change only the owned receiver's first GET response, never its stored effect."""
    original = receiver.HTTPServer
    control = dict(mode=None, faults_sent=0, statuses=[])

    def server(address, handler):
        healthy_get = handler.do_GET

        def get(self):
            mode = control['mode']
            if control['faults_sent'] or mode is None:
                control['statuses'].append(200)
                return healthy_get(self)
            control['faults_sent'] += 1
            # The original fixture checks these same authenticated scope headers.
            # Capture its lookup request without invoking the original GET handler.
            intent = self.operation()
            assert intent and self.path == '/api/v1/operations/' + intent
            control['fault_request'] = (self.command, self.path)
            if mode in ('missing', 'unavailable'):
                code = 404 if mode == 'missing' else 503
                control['statuses'].append(code)
                return self.reply(code)
            # A separate read-only SQL connection obtains the committed receipt.
            rows = stored(control['ledger'])['results']
            assert len(rows) == 1 and rows[0][0] == intent
            effect = json.loads(rows[0][1])
            scope = self.response_scope(intent)
            if mode == 'mismatched_receipt':
                effect['amount'] = '13000.00'
            elif mode == 'wrong_tenant':
                scope['tenant_id'] = 'different-synthetic-tenant'
            else:
                raise AssertionError('Unfrozen fault mode')
            control['statuses'].append(200)
            return self.reply(200, {**scope, 'result': effect})

        handler.do_GET = get
        return original(address, handler)

    monkeypatch.setattr(receiver, 'HTTPServer', server)
    return control


@pytest.fixture
def fault_sandbox(faulty_lookup_server, sandbox):
    faulty_lookup_server['ledger'] = sandbox[3]
    return faulty_lookup_server, sandbox


@pytest.mark.parametrize('mode', ['missing', 'mismatched_receipt', 'unavailable', 'wrong_tenant'])
def test_negative_lookup_then_original_receipt(ctx, fault_sandbox, mode, record_testsuite_property):
    control, (ca, tenant, requests, ledger) = fault_sandbox
    control['mode'] = mode
    settings = ctx['settings']
    settings.business_connector = 'http'
    settings.business_base_url = 'https://localhost/api/v1'
    settings.business_host = 'localhost'
    settings.business_tenant = tenant
    settings.business_ca_bundle = str(ca)
    connector = HTTPBusiness(settings)
    ctx['app'].state.connector = connector
    owner = ctx['client']
    headers = login(owner, 'owner@nexus.local')
    body = request_body(ctx)
    response = owner.post('/v1/console/actions', headers={**headers, 'Idempotency-Key': 'negative-lookup-' + mode}, json=body)
    assert response.status_code == 202 and response.json()['status'] == 'awaiting_approval'
    aid = response.json()['id']
    approval = next(a for a in owner.get('/v1/approvals').json() if a['action_id'] == aid)
    assert decision(owner, headers, approval).status_code == 403
    with TestClient(ctx['app']) as reviewer:
        rh = login(reviewer, 'reviewer@nexus.local')
        assert decision(reviewer, rh, approval).status_code == 200
    assert run_once(ctx['db'], settings, connector)
    before = stored(ledger)
    assert len(before['results']) == len(before['calls']) == ledger.count() == 1
    assert before['results'][0][0] == before['calls'][0][1] == aid
    effect = json.loads(before['results'][0][1])
    assert effect['state'] == 'created' and all(effect[k] == v for k, v in body['request']['arguments'].items())
    assert requests == [('POST', '/api/v1/purchase-requests')]
    with ctx['db']() as db:
        a = db.get(Action, aid)
        approved = db.get(Approval, approval['id'])
        assert a.status == 'outcome_unknown' and a.attempts == 1
        assert approved.approver_id != a.requester_id
        fingerprint = a.payload_hash
        version = approved.policy_version
        original_events = {(e.id, e.event) for e in db.scalars(select(Audit).where(Audit.action_id == aid))}
    for _ in range(3):
        assert not run_once(ctx['db'], settings, connector)
    first = owner.post('/v1/actions/' + aid + '/reconcile', headers=headers)
    unmatched = mode in ('missing', 'mismatched_receipt')
    assert first.status_code == (200 if unmatched else 503)
    if unmatched:
        assert first.json()['status'] == 'outcome_unknown'
        assert first.json()['verification']['matched'] is False
    else:
        assert first.json()['error']['code'] == 'RECONCILIATION_UNAVAILABLE'
    with ctx['db']() as db:
        a = db.get(Action, aid)
        assert a.status == 'outcome_unknown' and a.attempts == 1 and a.payload_hash == fingerprint
        intermediate = [(e.id, e.event, e.detail) for e in db.scalars(select(Audit).where(Audit.action_id == aid))]
        reconciled = [x for x in intermediate if x[1] == 'execution.reconciled']
        assert len(reconciled) == int(unmatched)
        if unmatched:
            assert reconciled[0][2]['status'] == 'outcome_unknown'
        else:
            assert {(i, n) for i, n, _ in intermediate} == original_events
    assert stored(ledger) == before
    assert control['faults_sent'] == 1 and control['fault_request'] == ('GET', '/api/v1/operations/' + aid)
    # This failed/missing lookup must not change the next worker poll into a retry.
    for _ in range(3):
        assert not run_once(ctx['db'], settings, connector)
    assert requests == [('POST', '/api/v1/purchase-requests')]
    second = owner.post('/v1/actions/' + aid + '/reconcile', headers=headers)
    assert second.status_code == 200 and second.json()['status'] == 'verified'
    assert second.json()['verification'] == dict(matched=True, result=effect, reconciled=True)
    assert stored(ledger) == before
    # The injected receiver handler records its first GET separately; original fixture records POST and healthy GET.
    assert requests == [('POST', '/api/v1/purchase-requests'), ('GET', '/api/v1/operations/' + aid)]
    assert control['statuses'] == [404 if mode == 'missing' else 503 if mode == 'unavailable' else 200, 200]
    again = owner.post('/v1/actions/' + aid + '/reconcile', headers=headers)
    assert again.status_code == 409 and again.json()['error']['code'] == 'NOT_UNKNOWN'
    for _ in range(3):
        assert not run_once(ctx['db'], settings, connector)
    assert stored(ledger) == before and len(requests) == 2 and control['faults_sent'] == 1
    with ctx['db']() as db:
        a = db.get(Action, aid)
        approved = db.get(Approval, approval['id'])
        events = [(e.id, e.event, e.detail) for e in db.scalars(select(Audit).where(Audit.action_id == aid))]
        assert a.status == 'verified' and a.attempts == 1 and a.payload_hash == fingerprint
        assert approved.payload_hash == fingerprint and approved.policy_version == version
        assert a.envelope['arguments'] == body['request']['arguments']
        assert {(i, n) for i, n, _ in events}.issuperset(original_events)
    names = [n for _, n, _ in events]
    for name in ['approval.approved', 'execution.started', 'execution.outcome_unknown']:
        assert names.count(name) == 1
    assert names.count('execution.verified') == 0
    assert names.count('execution.reconciled') == 1 + int(unmatched)
    receipts_hash = hashlib.sha256(json.dumps(before, sort_keys=True).encode()).hexdigest()
    record_testsuite_property('tls_negative_lookup.' + mode, json.dumps(dict(
        mode=mode, first_reconcile_status=first.status_code, intermediate_status='outcome_unknown',
        first_matched=False if unmatched else None, first_error_code=None if unmatched else 'RECONCILIATION_UNAVAILABLE',
        receiver_get_http_statuses=control['statuses'], receiver_http_methods=['POST', 'GET', 'GET'],
        receiver_post_count=1, receiver_get_count=2, stored_result_rows=1, stored_call_rows=1,
        stored_receiver_sha256_before=receipts_hash, stored_receiver_sha256_after=hashlib.sha256(json.dumps(stored(ledger), sort_keys=True).encode()).hexdigest(),
        authenticated_independent_approval=True, self_approval_status=403, original_approval_and_fingerprint_preserved=True,
        original_audit_ids_preserved=True, intermediate_reconciliation_audit_count=int(unmatched),
        final_reconcile_status=200, final_status='verified', final_original_receipt_matches=True,
        repeated_verified_reconcile_status=409, execution_claims=1, empty_worker_polls=9,
        action_audit_events=names, reconciled_audit_statuses=[d['status'] for _, n, d in events if n == 'execution.reconciled'],
        scope='In-process authenticated API/worker,real loopback HTTPS and generated private CA. Receiver fixture changes only first GET wire response;committed separate SQLite rows remain unchanged. Original POST commits then closes socket. No browser,OS restart,external receiver,real identity provider,model,load or production acceptance.'
    ), sort_keys=True))
