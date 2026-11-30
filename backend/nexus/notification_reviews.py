"""Append-only owner reports about uncertain delivery; never transport settlement."""
import math
from typing import Literal
from fastapi import Header, Query, Request
from pydantic import Field, field_validator
from sqlalchemy import func, select
from . import alert_notifications as notices
from .audit_retention import Recover, lock
from .db import WorkbenchRun, now
from .schemas import Strict
from .runtime_context import runtime_environment
from .security import digest, fail
from .service import audit, canonical

KIND = 'alert_delivery_review'
BOUNDARY = ('Owner-reported investigation of pending or unknown notification outcomes. '
    'The reference is not fetched or independently verified. Original transport status, payload, '
    'attempt protection and earlier reviews remain unchanged. No retry, requeue, receiver lookup, '
    'human-delivery certification or production acceptance is performed.')


class ReviewInput(Strict):
    notification_id: str = Field(min_length=1, max_length=64)
    expected_review_version: int = Field(strict=True, ge=0)
    expected_snapshot: str = Field(pattern=r'^[a-f0-9]{64}$')
    outcome: Literal['reported_received', 'reported_not_received', 'undetermined']
    reference: str = Field(min_length=3, max_length=200)
    note: str = Field(min_length=20, max_length=1000)

    @field_validator('reference', 'note')
    @classmethod
    def visible(cls, value, info):
        value = value.strip()
        minimum = 3 if info.field_name == 'reference' else 20
        if len(value) < minimum or any(ord(c) < 32 or ord(c) == 127 for c in value):
            raise ValueError('Use a visible reference and investigation reason without control characters.')
        return value


def rows(db, user):
    return notices.rows(db, user, KIND)


def notification(db, user, identifier, locked=False):
    query = notices.rows(db, user, notices.NOTICE).where(WorkbenchRun.id == identifier)
    return db.scalar(query.with_for_update() if locked else query)


def snapshot(row):
    return digest(canonical({'id': row.id, 'created': row.created, 'status': row.status, 'result': row.result}))


def latest(db, user, identifier):
    found = db.scalars(rows(db, user).where(WorkbenchRun.result['notification_id'].as_string() == identifier)
        .order_by(WorkbenchRun.result['version'].as_integer().desc()).limit(2)).all()
    if len(found) > 1 and found[0].result['version'] == found[1].result['version']:
        fail(409, 'NOTIFICATION_REVIEW_INCONSISTENT', 'Duplicate current review revisions require owner investigation.')
    return found[0] if found else None


def reviewable(row, timestamp):
    if row.status == 'unknown':
        return True, None
    if row.status != 'pending':
        return False, 'not_uncertain'
    claimed = row.result.get('claimed_at', row.created)
    if type(claimed) not in (int, float) or not math.isfinite(claimed) or claimed < 0 or timestamp - claimed < 300:
        return False, 'pending_grace_period'
    return True, None


def view(db, user, row, current=None):
    current = current or notification(db, user, row.result['notification_id'])
    return {'id': row.id, 'status': row.status, 'created': row.created,
        **{key: row.result[key] for key in ('version', 'notification_id', 'transport_status', 'outcome', 'reference', 'note', 'previous_review_id')},
        'stale': not current or snapshot(current) != row.result['source_snapshot'], 'boundary': BOUNDARY}


def register_notification_reviews(app, factory, human):
    @app.get('/v1/alert-notification-reviews')
    def detail(request: Request, notification_id: str = Query(min_length=1, max_length=64)):
        with factory() as db:
            user = human(request, db, False, 'members')
            row = notification(db, user, notification_id)
            if not row:
                fail(404, 'NOTIFICATION_NOT_FOUND', 'No notification exists in this environment.')
            previous = latest(db, user, row.id)
            allowed, reason = reviewable(row, now())
            return {'notification': notices.notice_view(row), 'snapshot': snapshot(row),
                'reviewable': allowed, 'blocked_reason': reason,
                'latest_version': previous.result['version'] if previous else 0,
                'latest': view(db, user, previous, row) if previous else None, 'boundary': BOUNDARY}

    @app.get('/v1/alert-notification-reviews/history')
    def history(request: Request, notification_id: str = Query('', max_length=64),
                offset: int = Query(0, ge=0, le=10000), limit: int = Query(20, ge=1, le=50)):
        with factory() as db:
            user = human(request, db, False, 'members')
            query = rows(db, user)
            if notification_id:
                query = query.where(WorkbenchRun.result['notification_id'].as_string() == notification_id)
            found = db.scalars(query.order_by(WorkbenchRun.created.desc(), WorkbenchRun.id).offset(offset).limit(limit + 1)).all()
            return {'items': [view(db, user, row) for row in found[:limit]], 'next_offset': offset + limit if len(found) > limit else None}

    @app.post('/v1/alert-notification-reviews/recover')
    def recover(body: Recover, request: Request):
        with factory() as db:
            user = human(request, db, True, 'members')
            row = notices.own_intent(db, user, KIND, body.key)
            if not row:
                fail(404, 'NOTIFICATION_REVIEW_NOT_FOUND', 'No review receipt belongs to this account and environment.')
            return view(db, user, row)

    @app.post('/v1/alert-notification-reviews', status_code=201)
    def record(body: ReviewInput, request: Request, idempotency_key: str = Header(default='', alias='Idempotency-Key')):
        with factory.begin() as db:
            user = human(request, db, True, 'members')
            notices.valid_key(idempotency_key)
            lock(db, user)
            fingerprint = digest(canonical(body.model_dump()))
            old = notices.own_intent(db, user, KIND, idempotency_key)
            if old:
                if old.result['fingerprint'] != fingerprint:
                    fail(409, 'IDEMPOTENCY_CONFLICT', 'This key belongs to a different investigation report.')
                return view(db, user, old)
            target = notification(db, user, body.notification_id, locked=True)
            if not target:
                fail(404, 'NOTIFICATION_NOT_FOUND', 'No notification exists in this environment.')
            previous = latest(db, user, target.id)
            version = previous.result['version'] if previous else 0
            if body.expected_review_version != version:
                fail(409, 'STALE_VERSION', 'Another owner recorded a review; reload it before adding a correction.')
            if snapshot(target) != body.expected_snapshot:
                fail(409, 'NOTIFICATION_REVIEW_SOURCE_CHANGED', 'The transport receipt changed; review its current state first.')
            if not reviewable(target, now())[0]:
                fail(409, 'NOTIFICATION_REVIEW_UNAVAILABLE', 'Review unknown outcomes or pending attempts after a five-minute grace period.')
            if db.scalar(select(func.count()).select_from(rows(db, user).subquery())) >= 200:
                fail(429, 'NOTIFICATION_REVIEW_CAPACITY', 'This environment retains at most 200 review receipts. Earlier reports were preserved.')
            row = WorkbenchRun(org_id=user.org_id, env=runtime_environment(db, user.org_id), author_id=user.id,
                kind=KIND, status='recorded', duration_ms=0, result={
                    'notification_id': target.id, 'version': version + 1, 'source_snapshot': body.expected_snapshot,
                    'transport_status': target.status, 'outcome': body.outcome, 'reference': body.reference,
                    'note': body.note, 'previous_review_id': previous.id if previous else None,
                    'key': digest(idempotency_key), 'fingerprint': fingerprint})
            db.add(row); db.flush()
            audit(db, user.org_id, user.id, 'operations.notification_review_recorded', detail={
                'receipt_id': row.id, 'notification_id': target.id, 'version': version + 1, 'outcome': body.outcome})
            return view(db, user, row, target)
