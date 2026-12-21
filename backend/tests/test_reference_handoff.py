"""Reference producer and consumer grants are independent of workspace login."""
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
import uuid
import pytest
from sqlalchemy import select, update, func
from conftest import auth, identifiers, approve, assign_staging
from test_documents import upload
from test_durable import advance
from nexus.db import User, KnowledgeDocument, DocumentChunk, WorkbenchRun, DurableRun, Action, Audit, now
from nexus.reference_handoff import BASE, ENTITLEMENT, STATE, EVENT
from nexus.worker import run_once


def grant(ctx, id, producer=False, consumer=False, version=0):
    headers, _ = auth(ctx)
    response = ctx['client'].put(BASE + '/entitlements/' + id, headers=headers, json={
        'expected_version': version, 'producer': producer, 'consumer': consumer,
        'note': 'Explicit simulated reference application grant.'})
    assert response.status_code == 200, response.text
    return response.json()


@pytest.fixture
def reference(ctx):
    document = upload(ctx, allowed_roles=['approver', 'engineer'])
    _, owner = auth(ctx)
    with ctx['db'].begin() as db:
        approver = db.scalar(select(User).where(User.org_id == 'northstar', User.role == 'approver')).id
        user = User(id='reference-publisher', org_id='northstar', role='engineer',
                    name='Synthetic producer', email='producer@synthetic.invalid')
        db.add(user); db.flush(); assign_staging(db, user)
        chunk = db.scalar(select(DocumentChunk).where(DocumentChunk.document_id == document['id']))
        source = {'system': 'nawa-reference', 'document_id': document['id'], 'document_version': 1,
                  'document_sha256': document['content_hash'], 'chunk': 1, 'sha256': chunk.content_hash}
    for id in (owner, approver):
        grant(ctx, id, consumer=True)
    grant(ctx, 'reference-publisher', producer=True)
    message = {'schema_version': 'reference-reviewed-evidence/1', 'event_type': 'evidence.reviewed',
               'evidence_id': str(uuid.uuid4()), 'revision': 1, 'source': source,
               'subject_ids': sorted([owner, approver]), 'issued_at': int(now()),
               'expires_at': int(now()) + 1800, 'review_ref': 'synthetic-review-1'}
    return {'message': message, 'owner': owner, 'reviewer': approver, 'document': document}


def send(ctx, message, role='engineer'):
    headers, _ = auth(ctx, role)
    return ctx['client'].post(BASE + '/events', headers=headers, json=message)


def publish(ctx, reference):
    response = send(ctx, reference['message'])
    assert response.status_code == 200, response.text
    return response.json()


def withdrawal(reference, revision=2, **changes):
    value = deepcopy(reference['message'])
    value.pop('review_ref')
    return {**value, 'event_type': 'evidence.withdrawn', 'revision': revision,
            'withdraws_revision': revision - 1, 'reason': 'review_revoked', **changes}


def proposed(ctx, reference, key='reference-proposal-key-001'):
    agent, tool = identifiers(ctx)
    request = {'agent_id': agent, 'tool_id': tool, 'arguments': {
        'supplier_id': 'SUP-DEMO-104', 'amount': '12500.00', 'currency': 'USD',
        'purpose': 'Simulated evidence handoff purchase'}}
    headers, _ = auth(ctx)
    url = BASE + '/' + reference['message']['evidence_id'] + '/proposal'
    result = ctx['client'].post(url + '/preview', headers=headers, json=request)
    assert result.status_code == 200, result.text
    body = {**request, 'preview_digest': result.json()['preview_digest'], 'reviewed': True,
            'note': 'Reviewed simulated handoff and exact purchase intent.'}
    queued = ctx['client'].post(url + '/queue', headers={**headers, 'Idempotency-Key': key}, json=body)
    assert queued.status_code == 201, queued.text
    return queued.json(), body, url


def awaiting_purchase(ctx, reference):
    publish(ctx, reference)
    run, body, url = proposed(ctx, reference)
    current = advance(ctx, run['id'])
    assert current['status'] == 'waiting_review' and ctx['connector'].count() == 0
    headers, _ = auth(ctx, 'approver')
    decision = ctx['client'].post('/v1/agent-runs/' + run['id'] + '/decision', headers=headers,
        json={'expected_version': current['version'], 'decision': 'approve',
              'note': 'Simulated independent consumer review.'})
    assert decision.status_code == 200, decision.text
    auth(ctx)
    current = advance(ctx, run['id'])
    assert current['status'] == 'waiting_action'
    id = current['steps'][current['cursor']]['action_id']
    return run, id


def test_workspace_login_is_neither_producer_nor_consumer_access(ctx):
    headers, owner = auth(ctx)
    assert ctx['client'].get(BASE).status_code == 403
    assert ctx['client'].get(BASE + '/entitlements').status_code == 200
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind == ENTITLEMENT)) == 0


def test_strict_receive_idempotency_and_consumer_source_visibility(ctx, reference):
    result = publish(ctx, reference)
    assert result['status'] == 'reviewed' and not result['replayed']
    replay = send(ctx, reference['message'])
    assert replay.json()['id'] == result['id'] and replay.json()['replayed']
    changed = {**reference['message'], 'review_ref': 'changed-review'}
    assert send(ctx, changed).status_code == 409
    auth(ctx)
    assert len(ctx['client'].get(BASE).json()['items']) == 1
    auth(ctx, 'auditor')
    assert ctx['client'].get(BASE).status_code == 403
    assert ctx['client'].get(BASE + '/' + reference['message']['evidence_id']).status_code == 404
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind == EVENT)) == 1


def test_no_producer_grant_even_for_owner_and_no_automatic_source_acl_grant(ctx, reference):
    assert send(ctx, reference['message'], role='owner').status_code == 403
    with ctx['db'].begin() as db:
        db.get(KnowledgeDocument, reference['document']['id']).allowed_roles = ['approver']
    assert send(ctx, reference['message']).status_code == 409


def test_connected_handoff_two_independent_gates_and_single_synthetic_effect(ctx, reference):
    run, id = awaiting_purchase(ctx, reference)
    with ctx['db']() as db:
        action = db.get(Action, id)
        assert action.status == 'awaiting_approval'
        assert action.envelope['proposal_evidence']['version'] == 2
        assert action.envelope['proposal_evidence']['handoff']['revision'] == 1
    assert approve(ctx).status_code == 200
    auth(ctx)
    assert advance(ctx, run['id'])['status'] == 'succeeded'
    assert ctx['connector'].count() == 1
    advance(ctx, run['id'])
    assert ctx['connector'].count() == 1
    assert ctx['client'].get('/v1/agent-runs/' + run['id'] + '/evidence').status_code == 200


@pytest.mark.parametrize('stage', ['before_workflow_review', 'before_business_review', 'before_dispatch'])
def test_withdrawal_stops_new_authority_at_each_boundary(ctx, reference, stage):
    if stage == 'before_workflow_review':
        publish(ctx, reference)
        run, _, _ = proposed(ctx, reference)
        current = advance(ctx, run['id'])
    else:
        run, id = awaiting_purchase(ctx, reference)
        if stage == 'before_dispatch':
            assert approve(ctx).status_code == 200
    assert send(ctx, withdrawal(reference)).status_code == 200
    if stage == 'before_workflow_review':
        headers, _ = auth(ctx, 'approver')
        result = ctx['client'].post('/v1/agent-runs/' + run['id'] + '/decision', headers=headers,
            json={'expected_version': current['version'], 'decision': 'approve', 'note': 'Simulated stale review.'})
        assert result.status_code == 409
    elif stage == 'before_business_review':
        assert approve(ctx).status_code == 409
    else:
        run_once(ctx['db'], ctx['settings'], ctx['connector'])
        with ctx['db']() as db:
            assert db.get(Action, id).status == 'blocked'
    assert ctx['connector'].count() == 0


@pytest.mark.parametrize('change', ['producer_grant', 'consumer_grant', 'reviewer_grant', 'source_version', 'expiry'])
def test_current_entitlements_source_and_expiry_gate_dispatch(ctx, reference, change, monkeypatch):
    run, id = awaiting_purchase(ctx, reference)
    assert approve(ctx).status_code == 200
    if change == 'producer_grant':
        grant(ctx, 'reference-publisher', version=1)
    elif change == 'consumer_grant':
        grant(ctx, reference['owner'], version=1)
    elif change == 'reviewer_grant':
        grant(ctx, reference['reviewer'], version=1)
    elif change == 'source_version':
        with ctx['db'].begin() as db:
            db.get(KnowledgeDocument, reference['document']['id']).version += 1
    else:
        from nexus import reference_handoff
        monkeypatch.setattr(reference_handoff, 'now', lambda: reference['message']['expires_at'] + 1)
    run_once(ctx['db'], ctx['settings'], ctx['connector'])
    with ctx['db']() as db:
        assert db.get(Action, id).reason == 'PROPOSAL_EVIDENCE_CHANGED'
    assert ctx['connector'].count() == 0


def test_superseded_and_replayed_reviews_do_not_reactivate_old_run(ctx, reference):
    publish(ctx, reference)
    run, _, _ = proposed(ctx, reference)
    assert send(ctx, withdrawal(reference)).status_code == 200
    renewed = {**reference['message'], 'revision': 3, 'review_ref': 'new-simulated-review'}
    assert send(ctx, renewed).status_code == 200
    replay = send(ctx, reference['message']).json()
    assert replay['replayed'] and replay['current_revision'] == 3
    auth(ctx)
    assert advance(ctx, run['id'])['error'] == 'PROPOSAL_EVIDENCE_CHANGED'
    assert ctx['connector'].count() == 0


def test_withdrawal_does_not_require_source_to_remain_readable(ctx, reference):
    publish(ctx, reference)
    with ctx['db'].begin() as db:
        db.get(KnowledgeDocument, reference['document']['id']).status = 'deleted'
    assert send(ctx, withdrawal(reference)).status_code == 200
    auth(ctx)
    assert ctx['client'].get(BASE + '/' + reference['message']['evidence_id']).json()['status'] == 'withdrawn'


def test_unknown_effect_reconciles_after_withdrawal_without_replaying(ctx, reference):
    run, id = awaiting_purchase(ctx, reference)
    assert approve(ctx).status_code == 200
    class LostResponse:
        def invoke(self, intent, envelope, simulation='normal'):
            return ctx['connector'].invoke(intent, envelope, 'timeout_after_commit')
    run_once(ctx['db'], ctx['settings'], LostResponse())
    assert ctx['connector'].count() == 1
    assert send(ctx, withdrawal(reference)).status_code == 200
    auth(ctx)
    assert advance(ctx, run['id'])['status'] == 'outcome_unknown'
    headers, _ = auth(ctx)
    assert ctx['client'].post('/v1/actions/' + id + '/reconcile', headers=headers).status_code == 200
    assert advance(ctx, run['id'])['status'] == 'succeeded'
    assert ctx['connector'].count() == 1


def test_preview_and_queued_request_bind_revision_destination_and_review_note(ctx, reference):
    publish(ctx, reference)
    run, body, url = proposed(ctx, reference)
    headers, _ = auth(ctx)
    headers['Idempotency-Key'] = 'reference-proposal-key-001'
    assert ctx['client'].post(url + '/queue', headers=headers, json=body).json()['id'] == run['id']
    assert ctx['client'].post(url + '/queue', headers=headers, json={**body, 'note': 'A different review note.'}).status_code == 409
    assert send(ctx, withdrawal(reference)).status_code == 200
    headers, _ = auth(ctx)
    headers['Idempotency-Key'] = 'reference-proposal-key-002'
    assert ctx['client'].post(url + '/queue', headers=headers, json=body).status_code == 409
    assert ctx['connector'].count() == 0


@pytest.mark.parametrize('change', [
    {'revision': True}, {'revision': 2}, {'subject_ids': []}, {'schema_version': 'nawa-native/1'},
    {'expires_at': 1}, {'review_ref': None}, {'unexpected': 'private'},
])
def test_malformed_stale_or_reordered_events_are_rejected(ctx, reference, change):
    result = send(ctx, {**reference['message'], **change})
    assert result.status_code in (409, 422)
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind == EVENT)) == 0


def test_subjects_and_tenant_context_must_be_explicit(ctx, reference):
    _, foreign = auth(ctx, org='other')
    assert send(ctx, {**reference['message'], 'subject_ids': [foreign]}).status_code == 422
    headers, _ = auth(ctx, 'engineer')
    assert ctx['client'].post(BASE + '/events', headers={**headers, 'X-Nexus-Environment': 'production'},
        json=reference['message']).status_code == 409
    assert ctx['client'].post(BASE + '/events', json=reference['message']).status_code == 403
    publish(ctx, reference)
    auth(ctx, org='other')
    assert ctx['client'].get(BASE + '/' + reference['message']['evidence_id']).status_code == 404


def test_private_application_records_not_in_generic_workbench_history(ctx, reference):
    publish(ctx, reference)
    auth(ctx)
    assert not any(row['kind'] in (ENTITLEMENT, STATE, EVENT) for row in ctx['client'].get('/v1/workbench').json()['runs'])


@pytest.mark.parametrize('mode, connector', [('pilot', 'synthetic'), ('local', 'http')])
def test_reference_handoff_routes_never_enable_native_or_customer_access(ctx, reference, mode, connector):
    ctx['settings'].mode = mode
    ctx['settings'].business_connector = connector
    assert send(ctx, reference['message']).status_code == 403


def test_concurrent_duplicate_events_commit_one_revision_and_receipt(ctx, reference):
    headers, _ = auth(ctx, 'engineer')
    def submit(_):
        return ctx['client'].post(BASE + '/events', headers=headers, json=reference['message'])
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(submit, range(2)))
    assert [response.status_code for response in responses] == [200, 200]
    assert sum(not response.json()['replayed'] for response in responses) == 1
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind == EVENT)) == 1


def test_source_acl_and_reference_consumer_grant_are_both_required(ctx, reference):
    publish(ctx, reference)
    with ctx['db'].begin() as db:
        doc = db.get(KnowledgeDocument, reference['document']['id'])
        doc.allowed_roles = ['engineer']
    run, _, _ = proposed(ctx, reference)
    current = advance(ctx, run['id'])
    headers, _ = auth(ctx, 'approver')
    assert ctx['client'].post('/v1/agent-runs/' + run['id'] + '/decision', headers=headers,
        json={'expected_version': current['version'], 'decision': 'approve', 'note': 'Simulated unreadable source review.'}).status_code == 409
    assert ctx['connector'].count() == 0


def test_queued_handoff_cannot_dispatch_after_switch_to_pilot_mode(ctx, reference):
    run, id = awaiting_purchase(ctx, reference)
    assert approve(ctx).status_code == 200
    ctx['settings'].mode = 'pilot'
    run_once(ctx['db'], ctx['settings'], ctx['connector'])
    with ctx['db']() as db:
        assert db.get(Action, id).status == 'blocked'
        assert db.get(Action, id).reason == 'REFERENCE_HANDOFF_DISABLED'
    assert ctx['connector'].count() == 0


def test_queue_receipt_recovery_survives_application_reload_and_event_withdrawal(ctx, reference):
    publish(ctx, reference)
    run, _, _ = proposed(ctx, reference)
    assert send(ctx, withdrawal(reference)).status_code == 200
    headers, _ = auth(ctx)
    recovered = ctx['client'].post('/v1/agent-runs/recover', headers=headers, json={'key': 'reference-proposal-key-001'})
    assert recovered.status_code == 200 and recovered.json()['id'] == run['id']
    assert ctx['connector'].count() == 0


def test_consumer_grant_does_not_disclose_unreadable_document_metadata(ctx, reference):
    publish(ctx, reference)
    with ctx['db'].begin() as db:
        db.get(KnowledgeDocument, reference['document']['id']).allowed_roles = ['engineer']
    auth(ctx, 'approver')
    detail = ctx['client'].get(BASE + '/' + reference['message']['evidence_id'])
    assert detail.status_code == 200
    assert detail.json()['source'] is None and not detail.json()['source_readable']
    listing = ctx['client'].get(BASE).json()['items'][0]
    assert listing['source'] is None


def test_status_distinguishes_recorded_review_from_current_authority(ctx, reference):
    publish(ctx, reference)
    grant(ctx, 'reference-publisher', version=1)
    auth(ctx)
    response = ctx['client'].get(BASE + '/' + reference['message']['evidence_id'])
    assert response.json()['status'] == 'reviewed'
    assert response.json()['source_readable']
    assert not response.json()['evidence_current']


def test_duplicate_json_keys_are_rejected_before_receipt_mutation(ctx, reference):
    import json
    headers, _ = auth(ctx, 'engineer')
    raw = json.dumps(reference['message'])[:-1] + ', "revision": 1}'
    result = ctx['client'].post(BASE + '/events', headers={**headers, 'Content-Type': 'application/json'}, content=raw)
    assert result.status_code == 422 and result.json()['error']['code'] == 'REFERENCE_JSON_INVALID'
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind == EVENT)) == 0


def test_oversized_raw_metadata_is_rejected_without_a_receipt(ctx, reference):
    import json
    headers, _ = auth(ctx, 'engineer')
    raw = json.dumps(reference['message']) + (' ' * 16384)
    result = ctx['client'].post(BASE + '/events', headers={**headers, 'Content-Type': 'application/json'}, content=raw)
    assert result.status_code == 413
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind == EVENT)) == 0


@pytest.mark.parametrize('field', ['document_version', 'chunk'])
def test_source_numbers_must_fit_portable_database_integer_bounds(ctx, reference, field):
    message = deepcopy(reference['message'])
    message['source'][field] = 10 ** 80
    assert send(ctx, message).status_code == 422
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind == EVENT)) == 0


@pytest.mark.parametrize('subject', ['producer', 'consumer'])
def test_restoring_a_grant_cannot_reactivate_an_old_approved_intent(ctx, reference, subject):
    run, id = awaiting_purchase(ctx, reference)
    assert approve(ctx).status_code == 200
    if subject == 'producer':
        grant(ctx, 'reference-publisher', version=1)
        grant(ctx, 'reference-publisher', producer=True, version=2)
    else:
        grant(ctx, reference['owner'], version=1)
        grant(ctx, reference['owner'], consumer=True, version=2)
    auth(ctx)
    detail = ctx['client'].get(BASE + '/' + reference['message']['evidence_id'])
    assert not detail.json()['evidence_current']
    run_once(ctx['db'], ctx['settings'], ctx['connector'])
    with ctx['db']() as db:
        assert db.get(Action, id).status == 'blocked'
    assert ctx['connector'].count() == 0
    # A fresh review revision can establish new authority, never revive revision 1.
    renewed = {**reference['message'], 'revision': 2, 'review_ref': 'review-after-explicit-restoration'}
    assert send(ctx, renewed).status_code == 200
    auth(ctx)
    fresh = ctx['client'].get(BASE + '/' + reference['message']['evidence_id'])
    assert fresh.json()['evidence_current']
