"""Explicit immutable-sample alert delivery with durable no-retry intents."""
import re
from copy import copy
import time
import httpx
from fastapi import Header, Query, Request
from pydantic import Field
from sqlalchemy import func, select, update
from . import operational_alerts as alerts
from .alert_webhook import CONTRACT, deliver, profile, signing_key
from .audit_retention import Note, Recover, lock
from .db import Organization, User, WorkbenchRun, now
from .runtime_context import bind_runtime_context, environment_user_allowed, runtime_environment
from .security import PERMISSIONS, digest, fail
from .service import audit, canonical

POLICY = 'alert_notification_policy'
NOTICE = 'alert_notification'
BOUNDARY = ('Explicit sending of a saved current-policy firing alert to one operator-provisioned scoped HTTPS receiver. '
            'Only coarse firing metrics are sent. Accepted means receiver protocol acknowledgement, not human notification or SLO acceptance. '
            'Automatic periodic sends require a separate owner-reviewed route and worker. No retries, fallback or remediation. Pending/unknown outcomes must be investigated before creating another intent.')


class PolicyInput(Note):
    expected_version: int = Field(strict=True, ge=0)
    enabled: bool = Field(strict=True)
    expected_destination_binding: str = Field(max_length=64, pattern=r'^(?:[a-f0-9]{64})?$')


class SendInput(Note):
    expected_version: int = Field(strict=True, ge=1)
    sample_id: str = Field(min_length=1, max_length=64)


def rows(db, user, kind):
    return select(WorkbenchRun).where(WorkbenchRun.org_id == user.org_id,
        WorkbenchRun.env == runtime_environment(db, user.org_id), WorkbenchRun.kind == kind)


def policy_view(row):
    return {'id': row.id, 'status': row.status, 'created': row.created,
        **{key: row.result[key] for key in ('version', 'enabled', 'destination_binding', 'note')}} if row else {
        'id': None, 'status': 'not_configured', 'created': None, 'version': 0,
        'enabled': False, 'destination_binding': '', 'note': ''}


def current(db, user):
    found = db.scalars(rows(db, user, POLICY).where(WorkbenchRun.status == 'active').limit(2)).all()
    if len(found) > 1:
        fail(409, 'NOTIFICATION_POLICY_INCONSISTENT', 'Multiple active delivery policies require owner review.')
    return found[0] if found else None


def notice_view(row):
    return {'id': row.id, 'status': row.status, 'created': row.created,
        **{key: row.result[key] for key in ('policy_version', 'sample_id', 'payload', 'note')},
        'settled_at': row.result.get('settled_at'), 'source': row.result.get('source', 'manual'),
        'cancel_reason': row.result.get('cancel_reason'), 'boundary': BOUNDARY}


def own_intent(db, user, kind, key):
    return next((row for row in db.scalars(rows(db, user, kind).where(WorkbenchRun.author_id == user.id))
                 if row.result.get('key') == digest(key)), None)


def valid_key(key):
    if not re.fullmatch(r'[A-Za-z0-9_-]{16,100}', key):
        fail(422, 'IDEMPOTENCY_KEY_REQUIRED', 'Use a 16–100 character intent key.')


def register_alert_notifications(app, factory, settings, human):
    @app.get('/v1/alert-notifications')
    def overview(request: Request):
        with factory() as db:
            user = human(request, db)
            env = runtime_environment(db, user.org_id)
            return {'policy': policy_view(current(db, user)), 'receiver': profile(settings, user.org_id, env),
                    'boundary': BOUNDARY}

    @app.get('/v1/alert-notifications/history')
    def history(request: Request, kind: str = Query('notification', pattern='^(policy|notification)$'),
                offset: int = Query(0, ge=0, le=10000), limit: int = Query(20, ge=1, le=50)):
        with factory() as db:
            user = human(request, db)
            found = db.scalars(rows(db, user, POLICY if kind == 'policy' else NOTICE)
                .order_by(WorkbenchRun.created.desc(), WorkbenchRun.id).offset(offset).limit(limit + 1)).all()
            return {'items': [policy_view(row) if kind == 'policy' else notice_view(row) for row in found[:limit]],
                    'next_offset': offset + limit if len(found) > limit else None}

    @app.post('/v1/alert-notifications/{kind}/recover')
    def recover(kind: str, body: Recover, request: Request):
        if kind not in ('policy', 'notification'):
            fail(404, 'NOT_FOUND', 'Unknown notification operation.')
        with factory() as db:
            user = human(request, db, True)
            row = own_intent(db, user, POLICY if kind == 'policy' else NOTICE, body.key)
            if not row:
                fail(404, 'NOTIFICATION_RECEIPT_NOT_FOUND', 'No receipt belongs to this account and environment.')
            return policy_view(row) if kind == 'policy' else notice_view(row)

    @app.put('/v1/alert-notifications/policy', status_code=201)
    def configure(body: PolicyInput, request: Request, idempotency_key: str = Header(default='', alias='Idempotency-Key')):
        with factory.begin() as db:
            user = human(request, db, True, 'members')
            valid_key(idempotency_key)
            lock(db, user)
            fingerprint = digest(canonical(body.model_dump()))
            old = own_intent(db, user, POLICY, idempotency_key)
            if old:
                if old.result['fingerprint'] != fingerprint:
                    fail(409, 'IDEMPOTENCY_CONFLICT', 'This key belongs to another delivery policy.')
                return policy_view(old)
            active = current(db, user)
            view = policy_view(active)
            if body.expected_version != view['version']:
                fail(409, 'STALE_VERSION', 'Reload the current delivery policy.')
            receiver = profile(settings, user.org_id, runtime_environment(db, user.org_id))
            if body.enabled and (not receiver['available'] or body.expected_destination_binding != receiver['destination_binding']):
                fail(409, 'NOTIFICATION_DESTINATION_CHANGED', 'An operator must provision the exact scoped receiver; reload before enabling.')
            count = db.scalar(select(func.count()).select_from(rows(db, user, POLICY).subquery()))
            if count >= 200 or count == 199 and body.enabled:
                fail(429, 'NOTIFICATION_HISTORY_CAPACITY', 'Policy history is bounded to 200 revisions; the final slot is reserved for disabling.')
            if active:
                active.status = 'superseded'
            row = WorkbenchRun(org_id=user.org_id, env=runtime_environment(db, user.org_id), author_id=user.id,
                kind=POLICY, status='active', duration_ms=0,
                result={'version': view['version'] + 1, 'enabled': body.enabled,
                        'destination_binding': receiver['destination_binding'] if body.enabled else '',
                        'note': body.note, 'key': digest(idempotency_key), 'fingerprint': fingerprint})
            db.add(row); db.flush()
            audit(db, user.org_id, user.id, 'operations.notification_policy_changed',
                  detail={'receipt_id': row.id, 'version': row.result['version'], 'enabled': body.enabled})
            return policy_view(row)

    @app.post('/v1/alert-notifications/send', status_code=201)
    def send(body: SendInput, request: Request, idempotency_key: str = Header(default='', alias='Idempotency-Key')):
        with factory.begin() as db:
            user = human(request, db, True, 'operate')
            valid_key(idempotency_key)
            lock(db, user)
            fingerprint = digest(canonical(body.model_dump()))
            old = own_intent(db, user, NOTICE, idempotency_key)
            if old:
                if old.result['fingerprint'] != fingerprint:
                    fail(409, 'IDEMPOTENCY_CONFLICT', 'This key belongs to another immutable notification.')
                return notice_view(old)
            active = current(db, user)
            policy = policy_view(active)
            if body.expected_version != policy['version']:
                fail(409, 'STALE_VERSION', 'Reload the current delivery policy.')
            if not policy['enabled']:
                fail(409, 'NOTIFICATION_DISABLED', 'Owner-reviewed external alert delivery is disabled.')
            env = runtime_environment(db, user.org_id)
            delivery_settings = copy(settings)
            receiver = profile(delivery_settings, user.org_id, env)
            if not receiver['available'] or receiver['destination_binding'] != policy['destination_binding']:
                fail(409, 'NOTIFICATION_DESTINATION_CHANGED', 'The server receiver changed or is unavailable. Owner review is required.')
            owner = db.get(User, active.author_id)
            if not owner or owner.org_id != user.org_id or not owner.active or 'members' not in PERMISSIONS.get(owner.role, set()) or not environment_user_allowed(
                    db, owner.id, owner.org_id, env, allow_non_staging=settings.mode == 'local'):
                fail(403, 'NOTIFICATION_OWNER_REVOKED', 'The configuring owner no longer authorizes delivery.')
            sample = db.scalar(rows(db, user, alerts.SAMPLE).where(WorkbenchRun.id == body.sample_id))
            alert_policy = alerts.policy_view(alerts.current(db, user))
            if not sample or sample.status != 'firing' or sample.result.get('policy_version') != alert_policy['version'] or sample.result.get('policy_id') != alert_policy['id']:
                fail(409, 'NOTIFICATION_SAMPLE_STALE', 'Choose a saved firing check from the current alert policy.')
            if not 0 <= now() - sample.result['sampled_at'] <= 900:
                fail(409, 'NOTIFICATION_SAMPLE_STALE', 'Record a fresh firing check; delivery samples expire after 15 minutes.')
            if db.scalar(select(func.count()).select_from(rows(db, user, NOTICE).subquery())) >= 200:
                fail(429, 'NOTIFICATION_HISTORY_CAPACITY', 'This environment retains at most 200 notification intents. Existing receipts were preserved.')
            already = db.scalar(rows(db, user, NOTICE).where(WorkbenchRun.result['sample_id'].as_string() == sample.id,
                WorkbenchRun.result['destination_binding'].as_string() == policy['destination_binding']).limit(1))
            if already:
                fail(409, 'NOTIFICATION_SAMPLE_ALREADY_SENT', 'This sample was already admitted for this destination. Inspect its ledger; no second request was sent.')
            try:
                key = signing_key(delivery_settings)
            except RuntimeError:
                fail(503, 'NOTIFICATION_SIGNING_UNAVAILABLE', 'Signing input is unavailable. No request was admitted or sent.')
            rules = [{field: rule[field] for field in ('metric', 'value', 'threshold', 'severity')}
                     for rule in sample.result['rules'] if rule['status'] == 'firing']
            if not rules:
                fail(409, 'NOTIFICATION_SAMPLE_STALE', 'No firing rule remains in this saved sample.')
            row = WorkbenchRun(org_id=user.org_id, env=env, author_id=user.id, kind=NOTICE, status='pending', duration_ms=0, result={})
            db.add(row); db.flush()
            payload = {'contract': CONTRACT, 'notification_id': row.id, 'workspace_id': user.org_id,
                       'environment': env, 'sampled_at': sample.result['sampled_at'],
                       'alert_policy_version': alert_policy['version'], 'status': 'firing', 'rules': rules}
            row.result = {'policy_version': policy['version'], 'sample_id': sample.id, 'payload': payload,
                          'note': body.note, 'destination_binding': policy['destination_binding'],
                          'key': digest(idempotency_key), 'fingerprint': fingerprint}
            identifier, org, author = row.id, user.org_id, user.id
            audit(db, org, author, 'operations.notification_admitted', detail={'receipt_id': identifier, 'sample_id': sample.id})
        started = time.monotonic()
        try:
            outcome = deliver(delivery_settings, key, payload, transport=getattr(app.state, 'alert_notification_transport', None))
        except (httpx.HTTPError, ValueError, TypeError, KeyError, RecursionError, UnicodeError, RuntimeError):
            outcome = 'unknown'
        with factory.begin() as db:
            bind_runtime_context(db, org, env)
            row = db.scalar(select(WorkbenchRun).where(WorkbenchRun.id == identifier, WorkbenchRun.org_id == org,
                WorkbenchRun.env == env, WorkbenchRun.kind == NOTICE).with_for_update())
            if row and row.status == 'pending':
                row.status = outcome
                row.duration_ms = round((time.monotonic() - started) * 1000, 3)
                row.result = {**row.result, 'settled_at': now()}
                audit(db, org, author, 'operations.notification_' + outcome, detail={'receipt_id': identifier})
        with factory() as db:
            user = human(request, db, True, 'operate')
            if user.id != author or user.org_id != org or runtime_environment(db, org) != env:
                fail(403, 'NOTIFICATION_SCOPE_CHANGED', 'Delivery finished, but current access changed. Review the notification ledger.')
            row = db.scalar(rows(db, user, NOTICE).where(WorkbenchRun.id == identifier))
            return notice_view(row)
