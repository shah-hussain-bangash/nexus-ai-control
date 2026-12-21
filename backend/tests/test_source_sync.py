"""Real persisted-source changes against the selected disposable SQL backend."""
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
import pytest
from sqlalchemy import select, func
from conftest import auth, assign_staging
from nexus.db import KnowledgeDocument, DocumentChunk, WorkbenchRun, Audit, User, NeuralIndex, NeuralVector
from nexus.source_sync import BASE, STATE, RECEIPT, SOURCE, snapshot, doc_id
from nexus.security import digest
from test_documents import upload, payload

KEY = 'reference-sync-key-0001'


@pytest.fixture(autouse=True)
def additional_accounts(ctx):
    # The shared seed intentionally omits these roles.
    with ctx['db'].begin() as db:
        for role in ('security', 'engineer'):
            user = User(id='sync-' + role, org_id='northstar', role=role,
                        email='sync-' + role + '@test.invalid', name='Sync ' + role)
            db.add(user); db.flush()
            assign_staging(db, user)



def plan(ctx, role='owner'):
    auth(ctx, role)
    response = ctx['client'].get(BASE)
    assert response.status_code == 200, response.text
    return response.json()


def body(value, **changes):
    return {'expected_cursor': value['cursor'], 'preview_digest': value['preview_digest'],
            'reviewed': True, 'note': 'Reviewed source text and permission changes.', **changes}


def apply(ctx, value, key=KEY, role='owner', **changes):
    headers, _ = auth(ctx, role)
    headers['Idempotency-Key'] = key
    return ctx['client'].post(BASE + '/apply', headers=headers, json=body(value, **changes))


def commit(ctx, key=KEY):
    response = apply(ctx, plan(ctx), key)
    assert response.status_code == 200, response.text
    return response.json()


def counts(ctx):
    with ctx['db']() as db:
        return tuple(db.scalar(select(func.count()).select_from(model)) for model in
                     (KnowledgeDocument, DocumentChunk, WorkbenchRun, Audit))


def test_preview_is_read_only_and_first_snapshot_indexes_real_bilingual_text(ctx):
    initial = counts(ctx)
    value = plan(ctx)
    assert counts(ctx) == initial
    assert value['cursor'] == 0 and len(value['changes']) == 2
    assert {item['operation'] for item in value['changes']} == {'add'}
    result = apply(ctx, value)
    assert result.status_code == 200, result.text
    assert result.json()['committed_cursor'] == 1 and not result.json()['replayed']
    items = ctx['client'].get('/v1/documents/search?q=legacyapproval').json()['items']
    assert len(items) == 1
    assert ctx['client'].get('/v1/documents/search?q=مراجعة').json()['items']
    auth(ctx, 'auditor')
    assert ctx['client'].get('/v1/documents/search?q=legacyapproval').json()['items']
    assert ctx['client'].get('/v1/documents/search?q=supplierlegacy').json()['items']


def test_update_replaces_chunks_revokes_reader_access_and_invalidates_citations(ctx):
    commit(ctx)
    old = ctx['client'].get('/v1/documents/search?q=legacyapproval').json()['items'][0]
    value = plan(ctx)
    assert value['cursor'] == 1 and [c['operation'] for c in value['changes']] == ['update']
    assert apply(ctx, value, 'reference-sync-key-0002').status_code == 200
    assert ctx['client'].get('/v1/documents/search?q=legacyapproval').json()['items'] == []
    hits = ctx['client'].get('/v1/documents/search?q=currentapproval').json()['items']
    assert hits[0]['document_version'] == 2
    assert ctx['client'].get('/v1/documents/' + old['document_id'] + '/citations/1/1').status_code == 409
    auth(ctx, 'auditor')
    assert ctx['client'].get('/v1/documents/search?q=currentapproval').json()['items'] == []
    assert ctx['client'].get('/v1/documents/' + old['document_id']).status_code == 404
    assert ctx['client'].get('/v1/documents/search?q=supplierlegacy').json()['items']


def test_remote_deletion_removes_active_content_and_preserves_tombstone(ctx):
    commit(ctx)
    supplier = ctx['client'].get('/v1/documents/search?q=supplierlegacy').json()['items'][0]['document_id']
    commit(ctx, 'reference-sync-key-0002')
    deleted = commit(ctx, 'reference-sync-key-0003')
    assert deleted['changes'][0]['operation'] == 'delete'
    assert ctx['client'].get('/v1/documents/search?q=supplierlegacy').json()['items'] == []
    assert ctx['client'].get('/v1/documents/' + supplier + '/citations/1/1').status_code == 404
    with ctx['db']() as db:
        source = db.get(KnowledgeDocument, supplier)
        assert source.status == 'deleted' and source.content == '' and source.version == 2
        assert not db.scalars(select(DocumentChunk).where(DocumentChunk.document_id == supplier)).all()
    complete = plan(ctx)
    assert complete['complete'] and complete['changes'] == []
    assert apply(ctx, {**complete, 'cursor': 2}, 'reference-sync-key-0004').status_code == 409


def test_commit_replay_and_key_conflict_are_atomic_and_actor_scoped(ctx):
    value = plan(ctx)
    first = apply(ctx, value).json()
    before = counts(ctx)
    replay = apply(ctx, value)
    assert replay.status_code == 200 and replay.json()['id'] == first['id'] and replay.json()['replayed']
    assert counts(ctx) == before
    assert apply(ctx, value, note='Different review note.').status_code == 409
    headers, _ = auth(ctx)
    recovered = ctx['client'].post(BASE + '/recover', headers=headers, json={'key': KEY})
    assert recovered.json()['id'] == first['id']
    headers, _ = auth(ctx, 'security')
    assert ctx['client'].post(BASE + '/recover', headers=headers, json={'key': KEY}).status_code == 404
    auth(ctx, org='other')
    assert ctx['client'].get(BASE).json()['cursor'] == 0
    assert ctx['client'].get('/v1/documents/search?q=legacyapproval').json()['items'] == []


def test_lost_receipt_can_be_recovered_after_later_checkpoint(ctx):
    first = commit(ctx)
    commit(ctx, 'reference-sync-key-0002')
    headers, _ = auth(ctx)
    recovered = ctx['client'].post(BASE + '/recover', headers=headers, json={'key': KEY}).json()
    assert recovered['committed_cursor'] == 1 and recovered['current_cursor'] == 2
    assert recovered['id'] == first['id']


@pytest.mark.parametrize('field,value', [
    ('content', 'Locally edited source text'), ('allowed_roles', []), ('version', 99),
    ('allowed_users', ['new-reader']), ('content_hash', '0' * 64), ('status', 'deleted'),
])
def test_local_content_acl_deletion_and_integrity_conflicts_never_overwrite(ctx, field, value):
    commit(ctx)
    id = doc_id('northstar', 'staging', 'policy')
    with ctx['db'].begin() as db:
        setattr(db.get(KnowledgeDocument, id), field, value)
    before = counts(ctx)
    auth(ctx)
    assert ctx['client'].get(BASE).status_code == 409
    assert counts(ctx) == before
    with ctx['db']() as db:
        assert getattr(db.get(KnowledgeDocument, id), field) == value


def test_local_edit_between_preview_and_apply_is_detected(ctx):
    commit(ctx)
    value = plan(ctx)
    with ctx['db'].begin() as db:
        db.get(KnowledgeDocument, doc_id('northstar', 'staging', 'policy')).version += 1
    before = counts(ctx)
    assert apply(ctx, value, 'reference-sync-key-0002').status_code == 409
    assert counts(ctx) == before


def test_reserved_identity_collision_never_adopts_local_document(ctx):
    local = upload(ctx)
    with ctx['db'].begin() as db:
        # A collision at a deterministic identity is refused even without a checkpoint.
        original = db.get(KnowledgeDocument, local['id'])
        copied = KnowledgeDocument(id=doc_id('northstar', 'staging', 'policy'),
            org_id='northstar', env='staging', author_id=original.author_id,
            title=original.title, filename=original.filename, content=original.content,
            content_hash=original.content_hash, byte_count=original.byte_count,
            idem_key='reserved-collision', request_digest='test')
        db.add(copied)
    auth(ctx)
    assert ctx['client'].get(BASE).status_code == 409


def test_stale_preview_and_foreign_actor_review_do_not_advance(ctx):
    value = plan(ctx)
    assert apply(ctx, value, role='security').status_code == 409
    assert apply(ctx, value).status_code == 200
    before = counts(ctx)
    assert apply(ctx, value, 'reference-sync-key-0002').status_code == 409
    assert counts(ctx) == before


@pytest.mark.parametrize('role', ['engineer', 'approver', 'auditor'])
def test_non_administrators_cannot_preview_or_apply(ctx, role):
    value = plan(ctx)
    headers, _ = auth(ctx, role)
    assert ctx['client'].get(BASE).status_code == 403
    headers['Idempotency-Key'] = KEY
    assert ctx['client'].post(BASE + '/apply', headers=headers, json=body(value)).status_code == 403


def test_csrf_schema_key_validation_and_no_skip_ahead(ctx):
    value = plan(ctx)
    assert ctx['client'].post(BASE + '/apply', json=body(value), headers={'Idempotency-Key': KEY}).status_code == 403
    for change in ({'expected_cursor': True}, {'expected_cursor': 3}, {'reviewed': False},
                   {'note': '     '}, {'unexpected': 'source'}, {'preview_digest': 'bad'}):
        assert apply(ctx, value, **change).status_code == 422
    assert apply(ctx, value, key='short').status_code == 422
    assert apply(ctx, value, expected_cursor=2).status_code == 409
    auth(ctx)
    assert ctx['client'].get(BASE, headers={'X-Nexus-Environment': 'production'}).status_code == 409


@pytest.mark.parametrize('mode,connector', [('pilot', 'synthetic'), ('local', 'http')])
def test_reference_sync_is_not_available_with_customer_or_pilot_settings(ctx, mode, connector):
    ctx['settings'].mode = mode
    ctx['settings'].business_connector = connector
    auth(ctx)
    assert ctx['client'].get(BASE).status_code == 403


def test_cancelled_intent_blocks_late_apply_and_cancel_after_commit_preserves_result(ctx):
    value = plan(ctx)
    headers, _ = auth(ctx)
    cancelled = ctx['client'].post(BASE + '/cancel-pending', headers=headers, json={'key': KEY})
    assert cancelled.status_code == 200 and cancelled.json()['status'] == 'cancelled'
    assert apply(ctx, value).status_code == 409
    assert plan(ctx)['cursor'] == 0
    committed = apply(ctx, value, 'reference-sync-key-0002').json()
    headers, _ = auth(ctx)
    retained = ctx['client'].post(BASE + '/cancel-pending', headers=headers, json={'key': 'reference-sync-key-0002'}).json()
    assert retained['status'] == 'committed' and retained['id'] == committed['id']


def test_mid_snapshot_failure_rolls_back_docs_chunks_checkpoint_receipt_and_audit(ctx, monkeypatch):
    from nexus import source_sync
    original = source_sync.index_document
    def fail_second(db, doc):
        if doc.filename == 'reference-terms.txt':
            raise RuntimeError('Synthetic transaction interruption')
        return original(db, doc)
    value = plan(ctx)
    before = counts(ctx)
    monkeypatch.setattr(source_sync, 'index_document', fail_second)
    with pytest.raises(RuntimeError, match='Synthetic transaction interruption'):
        apply(ctx, value)
    assert counts(ctx) == before
    monkeypatch.setattr(source_sync, 'index_document', original)
    assert apply(ctx, value).status_code == 200


def test_private_sync_checkpoint_and_receipts_do_not_leak_to_workbench(ctx):
    commit(ctx)
    auth(ctx, 'auditor')
    runs = ctx['client'].get('/v1/workbench').json()['runs']
    assert not any(row['kind'] in (STATE, RECEIPT) for row in runs)


def test_durable_checkpoint_survives_application_restart(ctx):
    from fastapi.testclient import TestClient
    from nexus.app import create_app
    first = commit(ctx)
    restarted = create_app(ctx['settings'])
    try:
        with TestClient(restarted) as client:
            headers, _ = auth(ctx)
            client.cookies.update(ctx['client'].cookies)
            assert client.get(BASE).json()['cursor'] == 1
            response = client.post(BASE + '/recover', headers=headers, json={'key': KEY})
            assert response.json()['id'] == first['id']
    finally:
        restarted.state.engine.dispose()


@pytest.mark.parametrize('external_id,advances', [('policy', 1), ('terms', 2)])
def test_update_and_deletion_invalidate_saved_neural_vectors_in_same_transaction(ctx, external_id, advances):
    commit(ctx)
    id = doc_id('northstar', 'staging', external_id)
    headers, owner = auth(ctx)
    with ctx['db'].begin() as db:
        source = db.get(KnowledgeDocument, id)
        chunk = db.scalar(select(DocumentChunk).where(DocumentChunk.document_id == id))
        index = NeuralIndex(org_id='northstar', env='staging', author_id=owner, name='Synthetic pinned index',
            model='synthetic', model_digest='test', dimensions=2, entry_count=1,
            sources=[{'id': id, 'version': 1, 'sha256': source.content_hash}],
            content_hash='test', idem_key='synthetic-index-source-sync', request_digest='test')
        db.add(index); db.flush()
        index_id = index.id
        db.add(NeuralVector(org_id='northstar', env='staging', index_id=index_id,
            document_id=id, document_version=1, position=chunk.position,
            chunk_hash=chunk.content_hash, vector=[1.0, 0.0]))
    for step in range(advances):
        commit(ctx, 'reference-neural-sync-' + str(step))
    with ctx['db']() as db:
        assert db.get(NeuralIndex, index_id).status == 'invalidated'
        assert not db.scalars(select(NeuralVector).where(NeuralVector.index_id == index_id)).all()


def test_snapshot_capacity_is_checked_for_whole_transaction(ctx):
    headers, owner = auth(ctx)
    with ctx['db'].begin() as db:
        for index in range(199):
            db.add(KnowledgeDocument(org_id='northstar', env='staging', author_id=owner,
                title='Capacity fixture', filename='capacity.txt', content='test', content_hash=digest('test'),
                byte_count=4, idem_key='capacity-' + str(index), request_digest='test'))
    value = plan(ctx)
    before = counts(ctx)
    assert apply(ctx, value).status_code == 429
    assert counts(ctx) == before


def test_checkpoint_corruption_refuses_recovery_without_mutation(ctx):
    commit(ctx)
    with ctx['db'].begin() as db:
        state = db.scalar(select(WorkbenchRun).where(WorkbenchRun.kind == STATE))
        state.result = {'source': SOURCE, 'cursor': True}
        from sqlalchemy.orm.attributes import flag_modified
        flag_modified(state, 'result')  # Python considers True == 1; persist the malformed JSON deliberately.
    before = counts(ctx)
    auth(ctx)
    assert ctx['client'].get(BASE).status_code == 409
    assert counts(ctx) == before


def test_selected_context_state_and_document_ids_are_separate(ctx):
    from nexus.runtime_context import bind_runtime_context
    from nexus.source_sync import preview, apply as apply_internal, Apply
    commit(ctx)
    _, owner = auth(ctx)
    with ctx['db'].begin() as db:
        user = db.get(User, owner)
        bind_runtime_context(db, user.org_id, 'production')
        value = preview(db, user)
        assert value['cursor'] == 0
        result = apply_internal(db, user, Apply(**body(value)), KEY)
        assert result['committed_cursor'] == 1
    assert plan(ctx)['cursor'] == 1
    with ctx['db']() as db:
        docs = db.scalars(select(KnowledgeDocument)).all()
        assert len(docs) == 4 and len({doc.id for doc in docs}) == 4


def test_concurrent_reviews_have_one_atomic_winner(ctx):
    value = plan(ctx)
    headers, _ = auth(ctx)
    def send(key):
        return ctx['client'].post(BASE + '/apply', headers={**headers, 'Idempotency-Key': key}, json=body(value)).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = sorted(pool.map(send, ['parallel-sync-key-0001', 'parallel-sync-key-0002']))
    assert results == [200, 409]
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(KnowledgeDocument)) == 2
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind == RECEIPT)) == 1


def test_permission_revocation_after_preview_prevents_apply_with_same_session(ctx):
    value = plan(ctx)
    headers, owner = auth(ctx)
    headers['Idempotency-Key'] = KEY
    with ctx['db'].begin() as db:
        db.get(User, owner).role = 'engineer'
    before = counts(ctx)
    assert ctx['client'].post(BASE + '/apply', headers=headers, json=body(value)).status_code == 403
    assert counts(ctx) == before
