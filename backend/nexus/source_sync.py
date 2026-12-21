"""Reviewed local reference-source synchronization; no external I/O or native-file parsing."""
import re
from typing import Literal
from fastapi import Request, Header
from pydantic import Field, field_validator
from sqlalchemy import select, delete, func
from .schemas import Strict
from .db import WorkbenchRun, KnowledgeDocument, DocumentChunk, now
from .documents import index_document, can_manage
from .neural_index_store import invalidate_source
from .runtime_context import runtime_environment
from .security import fail, digest
from .service import canonical, audit

BASE = '/v1/synthetic-source-sync'
SOURCE = 'procurement-reference-v1'
STATE = 'synthetic_source_sync_state'
RECEIPT = 'synthetic_source_sync_receipt'
BOUNDARY = ('Reviewed local synthetic UTF-8 snapshots only. No external source, file parser, '
            'background polling or customer ACL federation. Source deletions remove active '
            'content and chunks; backup/WAL erasure remains an operational responsibility.')


def snapshot(cursor):
    if cursor == 0:
        return {}
    procurement = {
        'title': 'Synthetic procurement policy', 'filename': 'reference-policy.txt',
        'language': 'Bilingual',
        'content': ('Synthetic procurement legacyapproval reference. Independent review is required. '
                    'مراجعة المشتريات مطلوبة.'),
        'allowed_roles': ['auditor'], 'version': 1,
    }
    supplier = {
        'title': 'Synthetic supplier terms', 'filename': 'reference-terms.txt',
        'language': 'English', 'content': 'Synthetic supplier supplierlegacy reference. Verify the delivery receipt.',
        'allowed_roles': ['auditor'], 'version': 1,
    }
    if cursor >= 2:
        procurement = {**procurement, 'version': 2, 'allowed_roles': [],
            'content': ('Synthetic procurement currentapproval reference. Two independent reviews are required. '
                        'يلزم إجراء مراجعتين مستقلتين للمشتريات.')}
    return {'policy': procurement, **({'terms': supplier} if cursor < 3 else {})}


def identity(org, environment, kind, key):
    return digest(canonical([SOURCE, org, environment, kind, key]))


def doc_id(org, environment, external_id):
    return identity(org, environment, 'document', external_id)


class Apply(Strict):
    expected_cursor: int = Field(ge=0, le=2, strict=True)
    preview_digest: str = Field(pattern=r'^[a-f0-9]{64}$')
    reviewed: Literal[True]
    note: str = Field(min_length=5, max_length=500)

    @field_validator('note')
    @classmethod
    def visible(cls, value):
        if len(value.strip()) < 5 or any(ord(c) < 32 or ord(c) == 127 for c in value):
            raise ValueError('Use a visible one-line review note.')
        return value.strip()


class Recover(Strict):
    key: str = Field(pattern=r'^[A-Za-z0-9_-]{16,100}$')


def enabled(settings):
    if settings.mode != 'local' or settings.business_connector != 'synthetic':
        fail(403, 'SYNTHETIC_SYNC_ONLY', 'Reference synchronization requires local mode and the synthetic connector.')


def state_for(db, user):
    environment = runtime_environment(db, user.org_id)
    row = db.scalar(select(WorkbenchRun).where(
        WorkbenchRun.id == identity(user.org_id, environment, STATE, SOURCE),
        WorkbenchRun.org_id == user.org_id, WorkbenchRun.env == environment, WorkbenchRun.kind == STATE))
    if row and (type(row.result) is not dict or set(row.result) != {'source', 'cursor'} or
                row.result['source'] != SOURCE or type(row.result['cursor']) is not int or
                not 0 <= row.result['cursor'] <= 3 or row.status != 'completed'):
        fail(409, 'SYNC_STATE_INVALID', 'The reference checkpoint needs operator investigation.')
    return row, (row.result['cursor'] if row else 0)


def verify_doc(db, user, external_id, expected):
    environment = runtime_environment(db, user.org_id)
    id = doc_id(user.org_id, environment, external_id)
    doc = db.scalar(select(KnowledgeDocument).where(KnowledgeDocument.id == id,
        KnowledgeDocument.org_id == user.org_id, KnowledgeDocument.env == environment))
    if expected is None:
        if doc:
            fail(409, 'SYNC_LOCAL_CONFLICT', 'A reserved source identity already exists; no document was adopted.')
        return None
    if (not doc or not can_manage(doc, user, environment) or
            any(getattr(doc, field) != expected[field] for field in
                ('title', 'filename', 'language', 'content', 'allowed_roles', 'version')) or
            doc.allowed_users != [] or doc.content_hash != digest(expected['content']) or
            doc.byte_count != len(expected['content'].encode('utf-8'))):
        fail(409, 'SYNC_LOCAL_CONFLICT', 'A synchronized source changed locally. Resolve the conflict before syncing; local edits are never overwritten.')
    return doc


def preview(db, user):
    environment = runtime_environment(db, user.org_id)
    _, cursor = state_for(db, user)
    before = snapshot(cursor)
    after = snapshot(min(cursor + 1, 3))
    changes = []
    for external_id in sorted(set(before) | set(after)):
        old, new = before.get(external_id), after.get(external_id)
        verify_doc(db, user, external_id, old)
        if new == old:
            continue
        changes.append({'external_id': external_id, 'document_id': doc_id(user.org_id, environment, external_id),
            'operation': 'add' if old is None else 'delete' if new is None else 'update',
            'previous_version': old['version'] if old else None,
            'proposed': None if new is None else {**new, 'content_sha256': digest(new['content']),
                                               'allowed_users': []}})
    value = {'source': SOURCE, 'workspace_id': user.org_id, 'environment': environment,
             'cursor': cursor, 'next_cursor': min(cursor + 1, 3), 'complete': cursor == 3,
             'changes': changes}
    # Pin the reviewer as well as all proposed content/permissions and the checkpoint.
    return {**value, 'preview_digest': digest(canonical({'actor_id': user.id, **value})), 'boundary': BOUNDARY}


def receipt_for(db, user, key):
    environment = runtime_environment(db, user.org_id)
    return db.scalar(select(WorkbenchRun).where(
        WorkbenchRun.id == identity(user.org_id, environment, RECEIPT, user.id + ':' + key),
        WorkbenchRun.org_id == user.org_id, WorkbenchRun.env == environment,
        WorkbenchRun.author_id == user.id, WorkbenchRun.kind == RECEIPT))


def outcome(db, user, row, replayed):
    _, cursor = state_for(db, user)
    return {key: value for key, value in row.result.items() if key != 'request_digest'} | {
        'id': row.id, 'current_cursor': cursor, 'replayed': replayed, 'boundary': BOUNDARY}


def capacity(db, user):
    table = WorkbenchRun.__table__
    if db.scalar(select(func.count()).select_from(table).where(
            table.c.org_id == user.org_id, table.c.kind == RECEIPT)) >= 1000:
        fail(429, 'SYNC_RECEIPT_CAPACITY', 'This workspace has reached its 1000 synchronization receipt limit.')


def apply(db, user, body, key):
    # HTTP caller holds the shared organization/session admission lock for the transaction.
    environment = runtime_environment(db, user.org_id)
    fingerprint = digest(canonical(body.model_dump()))
    previous = receipt_for(db, user, key)
    if previous:
        if previous.result.get('status') == 'cancelled':
            fail(409, 'SYNC_INTENT_CANCELLED', 'This synchronization key was cancelled and cannot apply a snapshot.')
        if previous.result.get('request_digest') != fingerprint:
            fail(409, 'IDEMPOTENCY_CONFLICT', 'This key belongs to a different synchronization review.')
        return outcome(db, user, previous, True)
    capacity(db, user)
    plan = preview(db, user)
    if plan['complete']:
        fail(409, 'SYNC_COMPLETE', 'All three reference snapshots are already committed.')
    if plan['cursor'] != body.expected_cursor or plan['preview_digest'] != body.preview_digest:
        fail(409, 'SYNC_REVIEW_CHANGED', 'The checkpoint or review changed. Preview again before applying.')
    active = db.scalar(select(func.count()).select_from(KnowledgeDocument).where(
        KnowledgeDocument.org_id == user.org_id, KnowledgeDocument.env == environment,
        KnowledgeDocument.status == 'indexed'))
    net = sum(1 if c['operation'] == 'add' else -1 if c['operation'] == 'delete' else 0 for c in plan['changes'])
    if active + net > 200:
        fail(429, 'DOCUMENT_CAPACITY', 'The entire reviewed snapshot must fit the 200-document workspace limit.')
    for change in plan['changes']:
        external_id = change['external_id']
        doc = verify_doc(db, user, external_id, snapshot(plan['cursor']).get(external_id))
        proposed = change['proposed']
        if doc is None:
            fields = {k: proposed[k] for k in ('title', 'filename', 'language', 'content', 'allowed_roles', 'allowed_users')}
            doc = KnowledgeDocument(id=change['document_id'], org_id=user.org_id, env=environment,
                author_id=user.id, **fields, content_hash=proposed['content_sha256'],
                byte_count=len(proposed['content'].encode('utf-8')),
                idem_key='synthetic-sync-' + SOURCE + '-' + external_id,
                request_digest=digest(canonical(proposed)))
            db.add(doc)
            db.flush()
            index_document(db, doc)
        else:
            invalidate_source(db, user.org_id, environment, doc.id)
            db.execute(delete(DocumentChunk).where(DocumentChunk.document_id == doc.id,
                DocumentChunk.org_id == user.org_id, DocumentChunk.env == environment))
            doc.version += 1
            doc.updated = now()
            if proposed is None:
                doc.content = ''
                doc.status = 'deleted'
                doc.allowed_roles = []
                doc.allowed_users = []
            else:
                for field in ('title', 'filename', 'language', 'content', 'allowed_roles', 'allowed_users'):
                    setattr(doc, field, proposed[field])
                doc.content_hash = proposed['content_sha256']
                doc.byte_count = len(doc.content.encode('utf-8'))
                index_document(db, doc)
    state, _ = state_for(db, user)
    if state is None:
        state = WorkbenchRun(id=identity(user.org_id, environment, STATE, SOURCE),
            org_id=user.org_id, env=environment, kind=STATE, status='completed',
            author_id=user.id, duration_ms=0, result={})
        db.add(state)
    state.result = {'source': SOURCE, 'cursor': plan['next_cursor']}
    receipt = WorkbenchRun(id=identity(user.org_id, environment, RECEIPT, user.id + ':' + key),
        org_id=user.org_id, env=environment, kind=RECEIPT, status='completed', author_id=user.id,
        duration_ms=0, result={'status': 'committed', 'source': SOURCE, 'committed_cursor': plan['next_cursor'],
            'request_digest': fingerprint, 'review_digest': body.preview_digest,
            'changes': [{k: c[k] for k in ('external_id', 'document_id', 'operation', 'previous_version')}
                        for c in plan['changes']]})
    db.add(receipt)
    db.flush()
    audit(db, user.org_id, user.id, 'document.synthetic_source_synchronized',
          detail={'source': SOURCE, 'cursor': plan['next_cursor'], 'receipt_id': receipt.id,
                  'review_digest': body.preview_digest, 'note': body.note, 'changes': receipt.result['changes']})
    return outcome(db, user, receipt, False)


def register_source_sync(app, factory, settings, human):
    def actor(request, db, write=False):
        enabled(settings)
        return human(request, db, write, 'policy')

    @app.get(BASE)
    def inspect(request: Request):
        with factory() as db:
            user = actor(request, db)
            return preview(db, user)

    @app.post(BASE + '/apply')
    def synchronize(request: Request, body: Apply,
                    idempotency_key: str = Header(default='', alias='Idempotency-Key')):
        if not re.fullmatch(r'[A-Za-z0-9_-]{16,100}', idempotency_key):
            fail(422, 'IDEMPOTENCY_KEY_REQUIRED', 'Use a 16–100 character synchronization key.')
        with factory.begin() as db:
            user = actor(request, db, True)
            return apply(db, user, body, idempotency_key)

    @app.post(BASE + '/recover')
    def recover(request: Request, body: Recover):
        with factory.begin() as db:
            user = actor(request, db, True)
            row = receipt_for(db, user, body.key)
            if not row:
                fail(404, 'SYNC_RECEIPT_NOT_FOUND', 'No synchronization receipt matches this account and key.')
            return outcome(db, user, row, True)

    @app.post(BASE + '/cancel-pending')
    def cancel(request: Request, body: Recover):
        with factory.begin() as db:
            user = actor(request, db, True)
            row = receipt_for(db, user, body.key)
            if row:
                return outcome(db, user, row, True)
            capacity(db, user)
            environment = runtime_environment(db, user.org_id)
            row = WorkbenchRun(id=identity(user.org_id, environment, RECEIPT, user.id + ':' + body.key),
                org_id=user.org_id, env=environment, kind=RECEIPT, status='completed',
                author_id=user.id, duration_ms=0,
                result={'status': 'cancelled', 'source': SOURCE, 'request_digest': None})
            db.add(row)
            db.flush()
            audit(db, user.org_id, user.id, 'document.synthetic_sync_intent_cancelled', detail={'receipt_id': row.id})
            return outcome(db, user, row, False)
