"""Opt-in scoped periodic database observations. No delivery or remediation."""
import re
from fastapi import Header, Query, Request
from pydantic import Field
from sqlalchemy import func, select, update
from . import operational_alerts as alerts
from .db import CURRENT_SCHEMA, SchemaVersion, Organization, User, WorkbenchRun, now
from .runtime_context import bind_runtime_context, environment_user_allowed, runtime_environment, validate_context, worker_environment_available
from .security import PERMISSIONS, digest, fail
from .service import audit, canonical

POLICY = 'operational_monitor_policy'
STATE = 'operational_monitor_state'
BOUNDARY = ('Opt-in periodic observations of seven local database signals by a separately started worker. '
            'Latest state and up to 20 recent status transitions are mutable operational records, not immutable evidence. '
            'No direct notification transport or remediation in this monitor process; separate owner-reviewed routing and a delivery worker are required. No process supervision, external telemetry or SLO acceptance. '
            'A recent check does not prove that every service is healthy.')


class MonitorInput(alerts.Note):
    expected_version: int = Field(strict=True, ge=0)
    expected_alert_policy_version: int = Field(strict=True, ge=0)
    enabled: bool = Field(strict=True)
    interval_seconds: int = Field(strict=True, ge=60, le=3600)


def scoped(db, user, kind):
    return select(WorkbenchRun).where(
        WorkbenchRun.org_id == user.org_id,
        WorkbenchRun.env == runtime_environment(db, user.org_id),
        WorkbenchRun.kind == kind)


def current(db, user, kind, status=None):
    query = scoped(db, user, kind)
    if status:
        query = query.where(WorkbenchRun.status == status)
    rows = db.scalars(query.limit(2)).all()
    if len(rows) > 1:
        fail(409, 'MONITOR_STATE_INCONSISTENT', 'Multiple current monitor records require owner review.')
    return rows[0] if rows else None


def policy_view(row):
    if not row:
        return {'id': None, 'version': 0, 'status': 'not_configured',
                'enabled': False, 'interval_seconds': 60,
                'alert_policy_version': 0, 'alert_policy_id': None,
                'note': '', 'created': None}
    return {'id': row.id, 'status': row.status, 'created': row.created,
            **{key: row.result[key] for key in ('version', 'enabled', 'interval_seconds',
                                              'alert_policy_id', 'alert_policy_version', 'note')}}


def blocked_reason(db, settings, policy, owner, alert_policy):
    if not policy['enabled']:
        return 'disabled'
    if not owner or not owner.active or 'members' not in PERMISSIONS.get(owner.role, set()) or not environment_user_allowed(
            db, owner.id, owner.org_id, runtime_environment(db, owner.org_id), allow_non_staging=settings.mode == 'local'):
        return 'configuring_owner_revoked'
    if alert_policy['id'] != policy['alert_policy_id'] or alert_policy['version'] != policy['alert_policy_version']:
        return 'alert_policy_changed'
    if not any(rule['enabled'] for rule in alert_policy['rules']):
        return 'no_enabled_rules'
    return None


def state_view(row, policy, reason, timestamp):
    result = row.result if row else {}
    checked = result.get('checked_at')
    same_version = result.get('monitor_version') == policy['version']
    fresh = (not reason and same_version and type(checked) in (int, float)
             and 0 <= timestamp - checked <= max(120, 2 * policy['interval_seconds'])
             and result.get('sample') is not None and not result.get('blocked_reason'))
    status = 'disabled' if not policy['enabled'] else 'blocked' if reason else 'awaiting_worker' if checked is None or not same_version else 'stale' if not fresh else result['sample']['status']
    return {'status': status, 'fresh': bool(fresh), 'blocked_reason': reason or result.get('blocked_reason'),
            'checked_at': checked, 'next_due_at': result.get('next_due_at'),
            'observed_monitor_version': result.get('monitor_version'),
            'sample': result.get('sample'), 'transitions': result.get('transitions', [])}


def run_monitor_once(factory, settings, org_id, environment):
    """One explicit workspace/environment; serializes with owner policy changes."""
    validate_context(org_id, environment)
    with factory.begin() as db:
        bind_runtime_context(db, org_id, environment)
        if db.scalar(select(func.max(SchemaVersion.version))) != CURRENT_SCHEMA:
            raise RuntimeError('Monitor requires the current database schema; no migration was attempted.')
        locked = db.execute(update(Organization).where(Organization.id == org_id).values(name=Organization.name))
        if not locked.rowcount:
            return {'status': 'workspace_unavailable', 'sampled': False}
        if not worker_environment_available(db, org_id, environment, allow_non_staging=settings.mode == 'local'):
            return {'status': 'environment_unavailable', 'sampled': False}
        context = type('MonitorContext', (), {'org_id': org_id})()
        row = current(db, context, POLICY, 'active')
        policy = policy_view(row)
        if not policy['enabled']:
            return {'status': 'disabled', 'sampled': False}
        state = current(db, context, STATE)
        timestamp = now()
        before = state.result if state else {}
        if before.get('monitor_version') == policy['version'] and before.get('next_due_at', 0) > timestamp:
            return {'status': 'not_due', 'sampled': False}
        owner = db.get(User, row.author_id)
        alert_policy = alerts.policy_view(alerts.current(db, context))
        reason = blocked_reason(db, settings, policy, owner, alert_policy)
        sample = None if reason else alerts.evaluate(alert_policy, alerts.signals(db, context))
        status = 'blocked' if reason else sample['status']
        transitions = list(before.get('transitions', []))
        signature = (status, reason, policy['version'], alert_policy['version'])
        previous = (before.get('status'), before.get('blocked_reason'),
                    before.get('monitor_version'), before.get('observed_alert_policy_version'))
        if signature != previous:
            transitions.append({'at': timestamp, 'status': status, 'reason': reason,
                                'monitor_version': policy['version'],
                                'alert_policy_version': alert_policy['version']})
        payload = {'monitor_version': policy['version'], 'observed_alert_policy_version': alert_policy['version'],
                   'checked_at': timestamp, 'next_due_at': timestamp + policy['interval_seconds'],
                   'status': status, 'blocked_reason': reason, 'sample': sample,
                   'transitions': transitions[-20:]}
        from .alert_routing import enqueue_observation
        payload['routing'] = enqueue_observation(db, settings, context, sample, before, timestamp)
        if state:
            state.status = status
            state.result = payload
        else:
            db.add(WorkbenchRun(org_id=org_id, env=environment, author_id=row.author_id,
                                kind=STATE, status=status, duration_ms=0, result=payload))
        return {'status': status, 'sampled': sample is not None, 'blocked_reason': reason}


def register_operational_monitor(app, factory, settings, human):
    @app.get('/v1/operational-monitor')
    def overview(request: Request):
        with factory() as db:
            user = human(request, db)
            row = current(db, user, POLICY, 'active')
            policy = policy_view(row)
            alert_policy = alerts.policy_view(alerts.current(db, user))
            reason = blocked_reason(db, settings, policy, db.get(User, row.author_id) if row else None, alert_policy)
            return {'policy': policy, 'alert_policy_version': alert_policy['version'],
                    'state': state_view(current(db, user, STATE), policy, reason, now()), 'boundary': BOUNDARY}

    @app.get('/v1/operational-monitor/history')
    def history(request: Request, offset: int = Query(0, ge=0, le=10000), limit: int = Query(20, ge=1, le=50)):
        with factory() as db:
            user = human(request, db)
            found = db.scalars(scoped(db, user, POLICY).order_by(WorkbenchRun.created.desc(), WorkbenchRun.id).offset(offset).limit(limit + 1)).all()
            return {'items': [policy_view(row) for row in found[:limit]], 'next_offset': offset + limit if len(found) > limit else None}

    @app.post('/v1/operational-monitor/recover')
    def recover(body: alerts.Recover, request: Request):
        with factory() as db:
            user = human(request, db, True)
            found = next((row for row in db.scalars(scoped(db, user, POLICY).where(WorkbenchRun.author_id == user.id))
                          if row.result.get('key') == digest(body.key)), None)
            if not found:
                fail(404, 'MONITOR_RECEIPT_NOT_FOUND', 'No monitor receipt belongs to this account and environment.')
            return {**policy_view(found), 'boundary': BOUNDARY}

    @app.put('/v1/operational-monitor', status_code=201)
    def save(body: MonitorInput, request: Request, idempotency_key: str = Header(default='', alias='Idempotency-Key')):
        with factory.begin() as db:
            user = human(request, db, True, 'members')
            if not re.fullmatch(r'[A-Za-z0-9_-]{16,100}', idempotency_key):
                fail(422, 'IDEMPOTENCY_KEY_REQUIRED', 'Use a 16–100 character intent key.')
            db.execute(update(Organization).where(Organization.id == user.org_id).values(name=Organization.name))
            fingerprint = digest(canonical(body.model_dump()))
            previous = next((row for row in db.scalars(scoped(db, user, POLICY).where(WorkbenchRun.author_id == user.id))
                             if row.result.get('key') == digest(idempotency_key)), None)
            if previous:
                if previous.result['fingerprint'] != fingerprint:
                    fail(409, 'IDEMPOTENCY_CONFLICT', 'This key belongs to a different monitor request.')
                return {**policy_view(previous), 'boundary': BOUNDARY}
            active = current(db, user, POLICY, 'active')
            view = policy_view(active)
            if body.expected_version != view['version']:
                fail(409, 'STALE_VERSION', 'Reload the monitor configuration before saving.')
            alert_policy = alerts.policy_view(alerts.current(db, user))
            if body.expected_alert_policy_version != alert_policy['version']:
                fail(409, 'MONITOR_ALERT_POLICY_CHANGED', 'Reload and review the current alert thresholds before saving.')
            if body.enabled and not any(rule['enabled'] for rule in alert_policy['rules']):
                fail(422, 'MONITOR_RULES_REQUIRED', 'Configure at least one enabled alert rule before enabling monitoring.')
            count = db.scalar(select(func.count()).select_from(scoped(db, user, POLICY).subquery()))
            if count >= 200 or count == 199 and body.enabled:
                fail(429, 'MONITOR_HISTORY_CAPACITY', 'Monitor history is bounded to 200 revisions; the final slot is reserved for disabling.')
            if active:
                active.status = 'superseded'
            row = WorkbenchRun(org_id=user.org_id, env=runtime_environment(db, user.org_id), author_id=user.id,
                               kind=POLICY, status='active', duration_ms=0,
                               result={'version': view['version'] + 1, 'enabled': body.enabled, 'interval_seconds': body.interval_seconds,
                                       'alert_policy_id': alert_policy['id'], 'alert_policy_version': alert_policy['version'],
                                       'note': body.note, 'key': digest(idempotency_key), 'fingerprint': fingerprint})
            db.add(row)
            db.flush()
            audit(db, user.org_id, user.id, 'operations.monitor_policy_changed',
                  detail={'receipt_id': row.id, 'version': row.result['version'], 'enabled': body.enabled})
            return {**policy_view(row), 'boundary': BOUNDARY}
