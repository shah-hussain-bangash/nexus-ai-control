"""Own-intent recovery precedes new-source admission; cancellation fences late arrivals."""
import pytest
from sqlalchemy import select, func
from conftest import auth
from test_reference_handoff import reference, publish, proposed, withdrawal, send, grant, BASE
from nexus.db import DurableRun, WorkbenchRun, Audit
from nexus.reference_handoff import CANCEL
from test_durable import create


def resend(ctx, url, body, key='reference-proposal-key-001'):
    headers, _ = auth(ctx)
    return ctx['client'].post(url + '/queue', headers={**headers, 'Idempotency-Key': key}, json=body)


@pytest.mark.parametrize('change', ['withdrawal', 'grant_revocation'])
def test_matching_committed_intent_is_recovered_even_if_new_authority_changed(ctx, reference, change):
    publish(ctx, reference)
    run, body, url = proposed(ctx, reference)
    if change == 'withdrawal':
        assert send(ctx, withdrawal(reference)).status_code == 200
    else:
        grant(ctx, reference['owner'], version=1)
    recovered = resend(ctx, url, body)
    assert recovered.status_code == 201, recovered.text
    assert recovered.json()['id'] == run['id']
    assert ctx['connector'].count() == 0
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(DurableRun)) == 1
        assert db.scalar(select(func.count()).select_from(Audit).where(Audit.event == 'agent_run.reference_evidence_reviewed')) == 1


@pytest.mark.parametrize('change', ['note', 'purpose', 'tool', 'path', 'preview'])
def test_recovery_refuses_changed_original_intent(ctx, reference, change):
    publish(ctx, reference)
    run, body, url = proposed(ctx, reference)
    body = {**body, 'arguments': dict(body['arguments'])}
    if change == 'note': body['note'] = 'A different reviewed request note.'
    if change == 'purpose': body['arguments']['purpose'] = 'A different request purpose'
    if change == 'tool': body['tool_id'] = 'different-tool'
    if change == 'path': url = url.replace(reference['message']['evidence_id'], 'different-evidence')
    if change == 'preview': body['preview_digest'] = 'f' * 64
    assert resend(ctx, url, body).status_code == 409
    assert ctx['connector'].count() == 0


def test_cancel_before_arrival_is_idempotent_and_blocks_late_queue(ctx, reference):
    publish(ctx, reference)
    # Obtain one original request without committing its queue operation.
    from conftest import identifiers
    agent, tool = identifiers(ctx)
    request = {'agent_id': agent, 'tool_id': tool, 'arguments': {
        'supplier_id': 'SUP-DEMO-104', 'amount': '12500.00', 'currency': 'USD', 'purpose': 'Synthetic late request'}}
    headers, _ = auth(ctx)
    url = BASE + '/' + reference['message']['evidence_id'] + '/proposal'
    preview = ctx['client'].post(url + '/preview', headers=headers, json=request).json()
    body = {**request, 'preview_digest': preview['preview_digest'], 'reviewed': True, 'note': 'Original reviewed intent.'}
    key = 'cancel-before-arrival-001'
    response = ctx['client'].post(BASE + '/cancel-pending', headers=headers, json={'key': key})
    assert response.status_code == 200 and response.json()['status'] == 'cancelled' and response.json()['run'] is None
    replay = ctx['client'].post(BASE + '/cancel-pending', headers=headers, json={'key': key})
    assert replay.json()['id'] == response.json()['id']
    rejected = resend(ctx, url, body, key)
    assert rejected.status_code == 409 and rejected.json()['error']['code'] == 'REFERENCE_INTENT_CANCELLED'
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(DurableRun)) == 0
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind == CANCEL)) == 1
    assert ctx['connector'].count() == 0


def test_cancel_after_commit_recovers_without_cancelling_run(ctx, reference):
    publish(ctx, reference)
    run, _, _ = proposed(ctx, reference)
    grant(ctx, reference['owner'], version=1)
    headers, _ = auth(ctx)
    result = ctx['client'].post(BASE + '/cancel-pending', headers=headers, json={'key': 'reference-proposal-key-001'})
    assert result.status_code == 200 and result.json()['run']['id'] == run['id']
    assert result.json()['run']['status'] == 'queued'
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind == CANCEL)) == 0


def test_pending_keys_are_account_scoped_and_manual_runs_are_not_adopted(ctx, reference):
    headers, _ = auth(ctx)
    key = 'independent-pending-key-001'
    assert ctx['client'].post(BASE + '/cancel-pending', headers=headers, json={'key': key}).status_code == 200
    # A different account cannot cancel this account's namespace.
    reviewer, _ = auth(ctx, 'approver')
    assert ctx['client'].post(BASE + '/cancel-pending', headers=reviewer, json={'key': key}).status_code == 403
    manual = create(ctx)
    headers, _ = auth(ctx)
    assert ctx['client'].post(BASE + '/cancel-pending', headers=headers, json={'key': 'durable-test-key-001'}).status_code == 409
    assert ctx['client'].get('/v1/agent-runs/' + manual['id']).json()['status'] == 'queued'


def test_cancellation_requires_csrf(ctx):
    auth(ctx)
    assert ctx['client'].post(BASE + '/cancel-pending', json={'key': 'protected-intent-key-001'}).status_code == 403


def test_concurrent_queue_and_cancel_leave_one_definitive_outcome(ctx, reference):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from conftest import identifiers
    publish(ctx, reference)
    agent, tool = identifiers(ctx)
    headers, _ = auth(ctx)
    request = {'agent_id': agent, 'tool_id': tool, 'arguments': {'supplier_id': 'SUP-DEMO-104',
        'amount': '12500.00', 'currency': 'USD', 'purpose': 'Synthetic queue cancellation race'}}
    url = BASE + '/' + reference['message']['evidence_id'] + '/proposal'
    preview = ctx['client'].post(url + '/preview', headers=headers, json=request)
    assert preview.status_code == 200
    body = {**request, 'preview_digest': preview.json()['preview_digest'], 'reviewed': True, 'note': 'Reviewed exact concurrent intent.'}
    key = 'concurrent-reference-intent-001'
    gate = Barrier(2)
    def queue():
        gate.wait(timeout=10)
        return ctx['client'].post(url + '/queue', headers={**headers, 'Idempotency-Key': key}, json=body)
    def cancel():
        gate.wait(timeout=10)
        return ctx['client'].post(BASE + '/cancel-pending', headers=headers, json={'key': key})
    with ThreadPoolExecutor(max_workers=2) as pool:
        queued, cancelled = pool.submit(queue), pool.submit(cancel)
        queued, cancelled = queued.result(timeout=30), cancelled.result(timeout=30)
    assert cancelled.status_code == 200
    with ctx['db']() as db:
        runs = db.scalar(select(func.count()).select_from(DurableRun))
        fences = db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind == CANCEL))
    if queued.status_code == 201:
        assert cancelled.json()['run']['id'] == queued.json()['id'] and runs == 1 and fences == 0
    else:
        assert queued.status_code == 409 and queued.json()['error']['code'] == 'REFERENCE_INTENT_CANCELLED'
        assert cancelled.json()['run'] is None and runs == 0 and fences == 1
    assert ctx['connector'].count() == 0
