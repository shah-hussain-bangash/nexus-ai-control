"""Independent human labels on saved answers; no model invocation or certification."""
from typing import Literal
from fastapi import Request, Header, Query
from pydantic import Field
from sqlalchemy import select, func, update
from .db import InferenceCall, WorkbenchRun, Organization
from .schemas import Strict
from .security import PERMISSIONS, fail, digest
from .service import canonical, audit
from .runtime_context import runtime_environment
from .inference_evidence import visible_call
from .alert_notifications import own_intent, valid_key

BASE = '/v1/inference-answer-reviews'
KIND = 'inference_answer_review'
BOUNDARY = ('Human-reported labels on a saved answer, from an account other than its author. '
    'No automated truth check, provider call, benchmark acceptance or production certification. '
    'Different accounts do not establish that reviewers are different people.')


class Source(Strict):
    call_id: str = Field(min_length=1, max_length=64)


class Labels(Strict):
    correctness: Literal['correct', 'incorrect', 'uncertain']
    grounding: Literal['supported', 'unsupported', 'not_applicable', 'uncertain']
    expected_behavior: Literal['answer', 'refuse']
    observed_behavior: Literal['answer', 'refusal', 'mixed', 'uncertain']
    language: Literal['English', 'Arabic', 'Bilingual']
    language_quality: Literal['acceptable', 'unacceptable', 'uncertain']


class Review(Source):
    expected_source_digest: str = Field(pattern=r'^[a-f0-9]{64}$')
    labels: Labels
    reviewed: Literal[True]


class Recover(Strict):
    key: str = Field(pattern=r'^[A-Za-z0-9_-]{16,100}$')


def reviewer(user):
    if not {'operate', 'approve'}.intersection(PERMISSIONS.get(user.role, set())):
        fail(403, 'FORBIDDEN', 'An operator or approver role is required for answer review.')


def rows(db, user):
    return select(WorkbenchRun).where(WorkbenchRun.org_id == user.org_id,
        WorkbenchRun.env == runtime_environment(db, user.org_id),
        WorkbenchRun.kind == KIND, WorkbenchRun.author_id == user.id)


def source(db, user, id):
    row = db.scalar(select(InferenceCall).where(InferenceCall.id == id, InferenceCall.org_id == user.org_id,
        InferenceCall.env == runtime_environment(db, user.org_id)))
    if not row or row.status != 'completed':
        return None
    saved = visible_call(db, row, user).get('result')
    if (type(saved) is not dict or saved.get('withheld') or
            type(saved.get('answer')) is not str or not saved['answer'].strip()):
        return None
    evidence = {'answer': saved['answer'], 'citations': saved.get('citations', []),
        'evidence_source': saved.get('evidence_source'), 'call_id': row.id, 'author_id': row.author_id,
        'model_id': row.asset_id, 'model_version': row.asset_version, 'request_hash': row.request_hash}
    if 'response_state' in saved:
        evidence['response_state'] = saved['response_state']
    return {'call_id': row.id, 'author_id': row.author_id, 'model_id': row.asset_id,
        'model_version': row.asset_version, 'answer': saved['answer'], 'citations': saved.get('citations', []),
        'source_digest': digest(canonical(evidence)), 'independent_account': row.author_id != user.id,
        'boundary': BOUNDARY}


def view(db, user, row):
    if row.status == 'cancelled':
        return {'id': row.id, 'created': row.created, 'status': 'cancelled', 'reviewer_id': row.author_id,
            'call_id': None, 'labels': None, 'source_available': False, 'source_current': False, 'boundary': BOUNDARY}
    current = source(db, user, row.result['call_id'])
    return {'id': row.id, 'created': row.created, 'status': row.status, 'reviewer_id': row.author_id,
        'call_id': row.result['call_id'], 'labels': row.result['labels'] if current else None,
        'source_available': current is not None,
        'source_current': bool(current and current['source_digest'] == row.result['source_digest']),
        'boundary': BOUNDARY}


def register_answer_reviews(app, factory, human):
    @app.post(BASE+'/source')
    def preview(request: Request, body: Source):
        with factory() as db:
            user = human(request, db, True); reviewer(user)
            current = source(db, user, body.call_id)
            if not current:
                fail(404, 'ANSWER_REVIEW_SOURCE_UNAVAILABLE', 'Choose a visible completed answer with current evidence access.')
            return current

    @app.get(BASE)
    def history(request: Request, limit: int = Query(20, ge=1, le=50)):
        with factory() as db:
            user = human(request, db); reviewer(user)
            records = db.scalars(rows(db, user).where(WorkbenchRun.status == 'recorded')
                .order_by(WorkbenchRun.created.desc(), WorkbenchRun.id).limit(limit)).all()
            return {'items': [view(db, user, row) for row in records], 'boundary': BOUNDARY}

    @app.post(BASE+'/recover')
    def recover(request: Request, body: Recover):
        with factory() as db:
            user = human(request, db, True); reviewer(user)
            row = own_intent(db, user, KIND, body.key)
            if not row:
                fail(404, 'ANSWER_REVIEW_NOT_FOUND', 'No review receipt belongs to this account and environment.')
            return view(db, user, row)

    @app.post(BASE+'/cancel-intent')
    def cancel_intent(request: Request, body: Recover):
        with factory.begin() as db:
            user = human(request, db, True); reviewer(user)
            db.execute(update(Organization).where(Organization.id == user.org_id).values(name=Organization.name))
            previous = own_intent(db, user, KIND, body.key)
            if previous:
                return view(db, user, previous)  # Never remove an already recorded review.
            count = db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.org_id == user.org_id,
                WorkbenchRun.env == runtime_environment(db, user.org_id), WorkbenchRun.kind == KIND))
            if count >= 1000:
                fail(429, 'ANSWER_REVIEW_CAPACITY', 'This environment reached its bounded receipt capacity.')
            row = WorkbenchRun(org_id=user.org_id, env=runtime_environment(db, user.org_id), author_id=user.id,
                kind=KIND, status='cancelled', duration_ms=0, result={'key': digest(body.key)})
            db.add(row); db.flush()
            audit(db, user.org_id, user.id, 'inference.answer_review_intent_cancelled', detail={'receipt_id': row.id})
            return view(db, user, row)

    @app.post(BASE, status_code=201)
    def record(request: Request, body: Review, idempotency_key: str = Header(default='', alias='Idempotency-Key')):
        with factory.begin() as db:
            user = human(request, db, True); reviewer(user); valid_key(idempotency_key)
            db.execute(update(Organization).where(Organization.id == user.org_id).values(name=Organization.name))
            fingerprint = digest(canonical(body.model_dump()))
            previous = own_intent(db, user, KIND, idempotency_key)
            if previous:
                if previous.status == 'cancelled':
                    fail(409, 'ANSWER_REVIEW_INTENT_CANCELLED', 'This intent was cancelled before recording. Start a new reviewed assessment.')
                if previous.result['fingerprint'] != fingerprint:
                    fail(409, 'IDEMPOTENCY_CONFLICT', 'This key belongs to another immutable answer review.')
                return view(db, user, previous)
            current = source(db, user, body.call_id)
            if not current:
                fail(409, 'ANSWER_REVIEW_SOURCE_UNAVAILABLE', 'The answer or its source evidence is unavailable. Review a current answer.')
            if not current['independent_account']:
                fail(403, 'ANSWER_REVIEW_SELF', 'The answer author cannot record its independent review.')
            if current['source_digest'] != body.expected_source_digest:
                fail(409, 'ANSWER_REVIEW_SOURCE_CHANGED', 'The saved answer or citations changed. Inspect it again.')
            count = db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.org_id == user.org_id,
                WorkbenchRun.env == runtime_environment(db, user.org_id), WorkbenchRun.kind == KIND))
            if count >= 1000:
                fail(429, 'ANSWER_REVIEW_CAPACITY', 'This environment reached its bounded capacity of 1000 answer reviews.')
            row = WorkbenchRun(org_id=user.org_id, env=runtime_environment(db, user.org_id), author_id=user.id,
                kind=KIND, status='recorded', duration_ms=0, result={'key': digest(idempotency_key),
                    'fingerprint': fingerprint, 'call_id': body.call_id, 'source_digest': current['source_digest'],
                    'labels': body.labels.model_dump()})
            db.add(row); db.flush()
            audit(db, user.org_id, user.id, 'inference.answer_reviewed',
                detail={'review_id': row.id, 'call_id': body.call_id})
            return view(db, user, row)
