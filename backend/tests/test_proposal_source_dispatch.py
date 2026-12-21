"""Synthetic proposal evidence remains authoritative through review and dispatch."""
import json
from copy import deepcopy
import pytest
from sqlalchemy import select, update, func
from conftest import auth, approve
from test_plan_proposals import source, preview, queue
from test_documents import upload
from test_durable import advance
from nexus.db import InferenceCall, KnowledgeDocument, DocumentChunk, DurableRun, DurableStep, Action, User, Approval
from nexus.worker import run_once
from nexus.durable import run_flow_once


def grounded_proposal(ctx, amount='12500.00'):
    document = upload(ctx, allowed_roles=['approver'])
    headers, request, workflow = source(ctx)
    if amount != '12500.00':
        next(step for step in workflow['steps'] if step.get('request', {}).get('action') == 'purchase:create')['request']['arguments']['amount'] = amount
    with ctx['db'].begin() as db:
        chunk = db.scalar(select(DocumentChunk).where(DocumentChunk.document_id == document['id']))
        call = db.get(InferenceCall, request['call_id'])
        call.result = {**call.result, 'answer': json.dumps(workflow), 'evidence_source': 'document_library', 'citations': [{
            'source_kind': 'document_library', 'document_id': document['id'],
            'document_version': document['version'], 'chunk': chunk.position + 1,
            'sha256': chunk.content_hash, 'text': chunk.text, 'excerpt': chunk.text}]}
    result = preview(ctx, headers, request)
    assert result.status_code == 200, result.text
    queued = queue(ctx, headers, request, result.json())
    assert queued.status_code == 201, queued.text
    return document, queued.json(), request, result.json()


def purchase_waiting(ctx):
    document, run, request, receipt = grounded_proposal(ctx)
    current = advance(ctx, run['id'])
    assert current['status'] == 'waiting_review'
    headers, _ = auth(ctx, 'approver')
    response = ctx['client'].post('/v1/agent-runs/' + run['id'] + '/decision', headers=headers,
        json={'expected_version': current['version'], 'decision': 'approve', 'note': 'Simulated independent source and action review.'})
    assert response.status_code == 200, response.text
    auth(ctx)
    current = advance(ctx, run['id'])
    assert current['status'] == 'waiting_action'
    id = current['steps'][current['cursor']]['action_id']
    return document, current, id, request, receipt


def test_changed_evidence_after_approval_blocks_purchase_before_connector(ctx):
    document, run, id, _, _ = purchase_waiting(ctx)
    assert approve(ctx).status_code == 200
    with ctx['db'].begin() as db:
        db.get(KnowledgeDocument, document['id']).version += 1
    run_once(ctx['db'], ctx['settings'], ctx['connector'])
    with ctx['db']() as db:
        assert db.get(Action, id).status == 'blocked'
    assert ctx['connector'].count() == 1  # Only the earlier supplier lookup.


@pytest.mark.parametrize('stage', ['queued_run', 'workflow_review', 'business_review', 'dispatch'])
@pytest.mark.parametrize('change', ['version', 'deleted', 'chunk_hash'])
def test_source_change_at_each_uncommitted_boundary_stops_effect(ctx, stage, change):
    if stage in ('business_review', 'dispatch'):
        document, run, id, _, _ = purchase_waiting(ctx)
        if stage == 'dispatch':
            assert approve(ctx).status_code == 200
    else:
        document, run, _, _ = grounded_proposal(ctx)
        if stage == 'workflow_review':
            run = advance(ctx, run['id'])
    with ctx['db'].begin() as db:
        doc = db.get(KnowledgeDocument, document['id'])
        if change == 'version': doc.version += 1
        elif change == 'deleted': doc.status = 'deleted'
        else:
            db.scalar(select(DocumentChunk).where(DocumentChunk.document_id == doc.id)).content_hash = '0' * 64
    if stage == 'workflow_review':
        headers, _ = auth(ctx, 'approver')
        result = ctx['client'].post('/v1/agent-runs/' + run['id'] + '/decision', headers=headers,
            json={'expected_version': run['version'], 'decision': 'approve', 'note': 'Simulated stale review.'})
        assert result.status_code == 409
    elif stage == 'business_review':
        assert approve(ctx).status_code == 409
    elif stage == 'dispatch':
        run_once(ctx['db'], ctx['settings'], ctx['connector'])
        with ctx['db']() as db:
            assert db.get(Action, id).reason == 'PROPOSAL_EVIDENCE_CHANGED'
    else:
        assert advance(ctx, run['id'])['error'] == 'PROPOSAL_EVIDENCE_CHANGED'
    assert ctx['connector'].count() == (0 if stage == 'queued_run' else 1)


def test_reviewer_cannot_approve_without_current_source_access(ctx):
    document, run, _, _ = grounded_proposal(ctx)
    current = advance(ctx, run['id'])
    with ctx['db'].begin() as db:
        db.get(KnowledgeDocument, document['id']).allowed_roles = []
    headers, _ = auth(ctx, 'approver')
    result = ctx['client'].post('/v1/agent-runs/' + run['id'] + '/decision', headers=headers,
        json={'expected_version': current['version'], 'decision': 'approve', 'note': 'Simulated inaccessible evidence review.'})
    assert result.status_code == 409 and ctx['connector'].count() == 1


def test_revoked_reviewer_source_access_after_approval_stops_dispatch(ctx):
    document, run, id, _, _ = purchase_waiting(ctx)
    assert approve(ctx).status_code == 200
    with ctx['db'].begin() as db:
        db.get(KnowledgeDocument, document['id']).allowed_roles = []
    run_once(ctx['db'], ctx['settings'], ctx['connector'])
    with ctx['db']() as db:
        assert db.get(Action, id).status == 'blocked'
    assert ctx['connector'].count() == 1


def test_immutable_pins_survive_source_call_retention_and_export_no_raw_source(ctx):
    document, run, request, receipt = grounded_proposal(ctx)
    pins = receipt['proposal_evidence']
    assert pins['version'] == 1 and pins['sources'][0]['document_id'] == document['id']
    assert 'text' not in str(pins) and run['definition']['proposal_evidence'] == pins
    with ctx['db'].begin() as db:
        row = db.get(InferenceCall, request['call_id'])
        row.result = {'answer_retention': {'removed': True}}
    # A committed review is bound to source references, not mutable saved answer text.
    assert advance(ctx, run['id'])['status'] == 'waiting_review'
    report = ctx['client'].get('/v1/agent-runs/' + run['id'] + '/evidence')
    assert report.status_code == 200, report.text
    assert 'Restricted procurement' not in report.text


def test_unpinned_legacy_active_model_run_requires_new_review(ctx):
    from nexus.service import canonical
    from nexus.security import digest
    _, run, _, _ = grounded_proposal(ctx)
    with ctx['db'].begin() as db:
        saved = db.get(DurableRun, run['id'])
        definition = deepcopy(saved.definition)
        del definition['proposal_evidence']
        saved.definition = definition
        saved.payload_hash = saved.request_digest = digest(canonical(definition))
    stopped = advance(ctx, run['id'])
    assert stopped['status'] == 'failed' and stopped['error'] == 'PROPOSAL_EVIDENCE_CHANGED'
    assert ctx['connector'].count() == 0


def test_action_cannot_drop_or_replace_immutable_parent_pins(ctx):
    from nexus.security import digest
    from nexus.service import canonical
    _, run, id, _, _ = purchase_waiting(ctx)
    with ctx['db'].begin() as db:
        action = db.get(Action, id)
        value = deepcopy(action.envelope)
        value.pop('proposal_evidence')
        action.envelope = value
        action.payload_hash = digest(canonical(value))
        # A matching recomputed payload alone is not a parent-evidence binding.
        approval = db.scalar(select(Approval).where(Approval.action_id == id))
        approval.payload_hash = action.payload_hash
    assert approve(ctx).status_code == 409
    assert ctx['connector'].count() == 1


def test_generic_api_cannot_supply_server_owned_proposal_evidence(ctx):
    from test_durable import body
    headers, _ = auth(ctx)
    response = ctx['client'].post('/v1/agent-runs', headers={**headers, 'Idempotency-Key': 'forged-proposal-pins'},
        json={**body(ctx), 'proposal_evidence': {'version': 1, 'sources': []}})
    assert response.status_code == 422


def test_unknown_effect_can_be_reconciled_after_source_changes_without_replay(ctx):
    document, run, id, _, _ = purchase_waiting(ctx)
    assert approve(ctx).status_code == 200
    # The simulator commits the effect then loses the response.
    class LostAcknowledgement:
        def invoke(self, intent, envelope, simulation='normal'):
            return ctx['connector'].invoke(intent, envelope, 'timeout_after_commit')
    run_once(ctx['db'], ctx['settings'], LostAcknowledgement())
    assert ctx['connector'].count() == 2
    with ctx['db'].begin() as db:
        db.get(KnowledgeDocument, document['id']).status = 'deleted'
    auth(ctx)
    current = advance(ctx, run['id'])
    assert current['status'] == 'outcome_unknown' and ctx['connector'].count() == 2
    headers, _ = auth(ctx)
    reconciled = ctx['client'].post('/v1/actions/' + id + '/reconcile', headers=headers)
    assert reconciled.status_code == 200, reconciled.text
    assert advance(ctx, run['id'])['status'] == 'succeeded'  # Collecting a recorded outcome creates no new effect.
    with ctx['db']() as db:
        assert db.get(Action, id).status == 'verified'
    assert ctx['connector'].count() == 2


@pytest.mark.parametrize('change', ['source_access', 'role', 'membership'])
def test_policy_allowed_small_purchase_still_requires_current_workflow_reviewer(ctx, change):
    from nexus.db import EnvironmentAssignment
    document, run, _, _ = grounded_proposal(ctx, amount='1.00')
    current = advance(ctx, run['id'])
    headers, reviewer = auth(ctx, 'approver')
    assert ctx['client'].post('/v1/agent-runs/' + run['id'] + '/decision', headers=headers,
        json={'expected_version': current['version'], 'decision': 'approve', 'note': 'Simulated independent low-value review.'}).status_code == 200
    # Admit the action but hold the business worker at its dispatch boundary.
    with ctx['db'].begin() as db:
        db.execute(update(DurableRun).values(next_poll=0))
    assert run_flow_once(ctx['db'], ctx['settings'])
    with ctx['db'].begin() as db:
        step = db.scalar(select(DurableStep).where(DurableStep.run_id == run['id'], DurableStep.position == 3))
        action = db.get(Action, step.action_id)
        id = action.id
        assert action.status == 'queued' and action.decision == 'allow'
        if change == 'source_access':
            db.get(KnowledgeDocument, document['id']).allowed_roles = []
        elif change == 'role':
            db.get(User, reviewer).role = 'auditor'
        else:
            db.delete(db.get(EnvironmentAssignment, (reviewer, 'northstar', 'staging')))
    run_once(ctx['db'], ctx['settings'], ctx['connector'])
    with ctx['db']() as db:
        assert db.get(Action, id).status == 'blocked'
    assert ctx['connector'].count() == 1


@pytest.mark.parametrize('pin', [
    None, {}, {'version': True, 'sources': []},
    {'version': 1, 'sources': [{'document_id': 'foreign'}]},
    {'version': 1, 'sources': [], 'text': 'PRIVATE-SOURCE'},
])
def test_malformed_persisted_evidence_never_reaches_a_connector(ctx, pin):
    from nexus.security import digest
    from nexus.service import canonical
    _, run, _, _ = grounded_proposal(ctx)
    with ctx['db'].begin() as db:
        row = db.get(DurableRun, run['id'])
        row.definition = {**row.definition, 'proposal_evidence': pin}
        row.payload_hash = row.request_digest = digest(canonical(row.definition))
    stopped = advance(ctx, run['id'])
    assert stopped['error'] == 'PROPOSAL_EVIDENCE_CHANGED'
    assert ctx['connector'].count() == 0
