"""Owner-pinned periodic alert queue; one attempt per admitted notification."""
from copy import copy
import time
from types import SimpleNamespace
from fastapi import Header, HTTPException, Query, Request
from pydantic import Field
import httpx
from sqlalchemy import func, select, update
from . import operational_alerts as alerts
from . import operational_monitor as monitor
from . import alert_notifications as notices
from .alert_webhook import CONTRACT, deliver, profile, signing_key
from .audit_retention import Note, Recover, lock
from .db import CURRENT_SCHEMA, SchemaVersion, Organization, User, WorkbenchRun, now, uid
from .runtime_context import bind_runtime_context, environment_user_allowed, runtime_environment, validate_context, worker_environment_available
from .security import PERMISSIONS, digest, fail
from .service import audit, canonical

POLICY = 'automatic_alert_route'
BOUNDARY = ('Opt-in routing of periodic monitor firing episodes through a separately started delivery worker. '
            'The route pins reviewed monitor and delivery revisions; unclaimed work is cancelled when authorization, '
            'configuration or current observations no longer match. One transport attempt per intent; no retries, '
            'fallback or remediation. Receiver acceptance is not human notification or production acceptance.')


class RouteInput(Note):
    expected_version: int = Field(strict=True, ge=0)
    expected_monitor_version: int = Field(strict=True, ge=0)
    expected_delivery_version: int = Field(strict=True, ge=0)
    enabled: bool = Field(strict=True)


def rows(db, user):
    return notices.rows(db, user, POLICY)


def current(db, user):
    found = db.scalars(rows(db, user).where(WorkbenchRun.status == 'active').limit(2)).all()
    if len(found) > 1:
        fail(409, 'ALERT_ROUTE_INCONSISTENT', 'Multiple active alert routes require owner review.')
    return found[0] if found else None


def view(row):
    return {'id': row.id, 'status': row.status, 'created': row.created,
        **{key: row.result[key] for key in ('version', 'enabled', 'monitor_id', 'monitor_version',
            'delivery_id', 'delivery_version', 'destination_binding', 'note')}} if row else {
        'id': None, 'status': 'not_configured', 'created': None, 'version': 0, 'enabled': False,
        'monitor_id': None, 'monitor_version': 0, 'delivery_id': None, 'delivery_version': 0,
        'destination_binding': '', 'note': ''}


def owner_allowed(db, user_id, org, env, settings):
    user = db.get(User, user_id)
    return bool(user and user.org_id == org and user.active and 'members' in PERMISSIONS.get(user.role, set())
        and environment_user_allowed(db, user_id, org, env, allow_non_staging=settings.mode == 'local'))


def guard(db, user, settings, route):
    if not route or not route.result['enabled']:
        return 'disabled'
    org = user.org_id
    env = runtime_environment(db, org)
    if not owner_allowed(db, route.author_id, org, env, settings):
        return 'route_owner_revoked'
    watched = monitor.current(db, user, monitor.POLICY, 'active')
    delivery = notices.current(db, user)
    if not watched or not watched.result['enabled'] or (watched.id, watched.result['version']) != (route.result['monitor_id'], route.result['monitor_version']):
        return 'monitor_policy_changed'
    if not delivery or not delivery.result['enabled'] or (delivery.id, delivery.result['version']) != (route.result['delivery_id'], route.result['delivery_version']):
        return 'delivery_policy_changed'
    if not owner_allowed(db, watched.author_id, org, env, settings) or not owner_allowed(db, delivery.author_id, org, env, settings):
        return 'configuring_owner_revoked'
    alert_policy = alerts.policy_view(alerts.current(db, user))
    if monitor.blocked_reason(db, settings, monitor.policy_view(watched), db.get(User, watched.author_id), alert_policy):
        return 'alert_policy_changed'
    receiver = profile(settings, org, env)
    if not receiver['available'] or receiver['destination_binding'] != route.result['destination_binding'] or delivery.result['destination_binding'] != route.result['destination_binding']:
        return 'destination_changed'
    return None


def enqueue_observation(db, settings, context, sample, before, timestamp):
    """Called under the monitor's workspace lock. Never performs HTTP or reads keys."""
    try:
        route = current(db, context)
        version = route.result['version'] if route else 0
        reason = guard(db, context, settings, route)
    except HTTPException:
        return {'status': 'blocked', 'reason': 'configuration_inconsistent', 'route_version': None}
    if reason:
        return {'status': 'disabled' if reason == 'disabled' else 'blocked', 'reason': reason, 'route_version': version}
    if not sample or sample['status'] != 'firing':
        return {'status': 'not_firing', 'reason': None, 'route_version': version}
    previous = before.get('routing', {})
    if before.get('status') == 'firing' and previous.get('route_version') == version and previous.get('episode_id'):
        return {**previous, 'status': 'episode_recorded'}
    count = db.scalar(select(func.count()).select_from(notices.rows(db, context, notices.NOTICE).subquery()))
    if count >= 200:
        return {'status': 'blocked', 'reason': 'notification_history_capacity', 'route_version': version}
    episode = 'monitor-' + uid()
    payload = {'contract': CONTRACT, 'notification_id': uid(), 'workspace_id': context.org_id,
        'environment': runtime_environment(db, context.org_id), 'sampled_at': sample['sampled_at'],
        'alert_policy_version': sample['policy_version'], 'status': 'firing',
        'rules': [{field: rule[field] for field in ('metric', 'value', 'threshold', 'severity')}
                  for rule in sample['rules'] if rule['status'] == 'firing']}
    row = WorkbenchRun(id=payload['notification_id'], org_id=context.org_id, env=payload['environment'],
        author_id=route.author_id, kind=notices.NOTICE, status='queued', duration_ms=0,
        result={'policy_version': route.result['delivery_version'], 'sample_id': episode, 'payload': payload,
            'note': 'Automatic notification under an owner-reviewed route.', 'source': 'periodic_monitor',
            'destination_binding': route.result['destination_binding'], 'route_id': route.id, 'route_version': version,
            'monitor_id': route.result['monitor_id'], 'monitor_version': route.result['monitor_version'],
            'alert_policy_id': sample['policy_id'], 'expires': timestamp + 900})
    db.add(row)
    audit(db, context.org_id, route.author_id, 'operations.notification_queued',
          detail={'receipt_id': row.id, 'route_version': version})
    return {'status': 'queued', 'reason': None, 'route_version': version,
            'episode_id': episode, 'notification_id': row.id}


def run_delivery_once(factory, settings, org, env, *, transport=None):
    validate_context(org, env)
    with factory.begin() as db:
        bind_runtime_context(db, org, env)
        if db.scalar(select(func.max(SchemaVersion.version))) != CURRENT_SCHEMA:
            raise RuntimeError('Delivery worker requires the current database schema.')
        changed = db.execute(update(Organization).where(Organization.id == org).values(name=Organization.name))
        if not changed.rowcount:
            return {'status': 'workspace_unavailable', 'attempted': False}
        if not worker_environment_available(db, org, env, allow_non_staging=settings.mode == 'local'):
            return {'status': 'environment_unavailable', 'attempted': False}
        context = SimpleNamespace(org_id=org)
        row = db.scalar(notices.rows(db, context, notices.NOTICE).where(WorkbenchRun.status == 'queued')
            .order_by(WorkbenchRun.created, WorkbenchRun.id).limit(1).with_for_update())
        if not row:
            return {'status': 'idle', 'attempted': False}
        fixed = copy(settings)
        timestamp = now()
        try:
            route = current(db, context)
            reason = guard(db, context, fixed, route)
        except HTTPException:
            route, reason = None, 'configuration_inconsistent'
        if not reason and (row.result.get('source') != 'periodic_monitor' or
            (row.result.get('route_id'), row.result.get('route_version')) != (route.id, route.result['version'])):
            reason = 'route_changed'
        state, watched = None, None
        if not reason:
            try:
                state = monitor.current(db, context, monitor.STATE)
                watched = monitor.current(db, context, monitor.POLICY, 'active')
            except HTTPException:
                reason = 'configuration_inconsistent'
        if not reason and (not state or not watched or state.result.get('status') != 'firing'
            or state.result.get('monitor_version') != route.result['monitor_version']
            or state.result.get('routing', {}).get('episode_id') != row.result['sample_id']
            or not 0 <= timestamp - state.result['checked_at'] <= max(120, 2 * watched.result['interval_seconds'])):
            reason = 'observation_no_longer_current'
        if not reason and (row.result['expires'] <= timestamp or
            not 0 <= timestamp - row.result['payload']['sampled_at'] <= 900):
            reason = 'observation_expired'
        if not reason:
            try:
                key = signing_key(fixed)
            except RuntimeError:
                reason = 'signing_input_unavailable'
        if reason:
            row.status = 'cancelled'
            row.result = {**row.result, 'settled_at': timestamp, 'cancel_reason': reason}
            audit(db, org, row.author_id, 'operations.notification_cancelled', detail={'receipt_id': row.id, 'reason': reason})
            return {'id': row.id, 'status': 'cancelled', 'reason': reason, 'attempted': False}
        row.status = 'pending'
        row.result = {**row.result, 'claimed_at': timestamp}
        identifier, author, payload = row.id, row.author_id, row.result['payload']
        audit(db, org, author, 'operations.notification_admitted', detail={'receipt_id': identifier, 'source': 'periodic_monitor'})
    started = time.monotonic()
    try:
        status = deliver(fixed, key, payload, transport=transport)
    except (httpx.HTTPError, ValueError, TypeError, KeyError, RecursionError, UnicodeError, RuntimeError):
        status = 'unknown'
    with factory.begin() as db:
        bind_runtime_context(db, org, env)
        row = db.scalar(notices.rows(db, SimpleNamespace(org_id=org), notices.NOTICE).where(WorkbenchRun.id == identifier).with_for_update())
        if row and row.status == 'pending':
            row.status = status
            row.duration_ms = round((time.monotonic() - started) * 1000, 3)
            row.result = {**row.result, 'settled_at': now()}
            audit(db, org, author, 'operations.notification_' + status, detail={'receipt_id': identifier})
    return {'id': identifier, 'status': status, 'attempted': True}


def register_alert_routing(app, factory, settings, human):
    @app.get('/v1/alert-routing')
    def overview(request: Request):
        with factory() as db:
            user = human(request, db)
            route = current(db, user)
            watched = monitor.policy_view(monitor.current(db, user, monitor.POLICY, 'active'))
            delivery = notices.policy_view(notices.current(db, user))
            state = monitor.current(db, user, monitor.STATE)
            return {'policy': view(route), 'monitor': watched, 'delivery': delivery,
                'blocked_reason': guard(db, user, settings, route),
                'last_routing': state.result.get('routing') if state else None, 'boundary': BOUNDARY}

    @app.get('/v1/alert-routing/history')
    def history(request: Request, offset: int = Query(0, ge=0, le=10000), limit: int = Query(20, ge=1, le=50)):
        with factory() as db:
            user = human(request, db)
            found = db.scalars(rows(db, user).order_by(WorkbenchRun.created.desc(), WorkbenchRun.id).offset(offset).limit(limit + 1)).all()
            return {'items': [view(row) for row in found[:limit]], 'next_offset': offset + limit if len(found) > limit else None}

    @app.post('/v1/alert-routing/recover')
    def recover(body: Recover, request: Request):
        with factory() as db:
            user = human(request, db, True)
            old = notices.own_intent(db, user, POLICY, body.key)
            if not old:
                fail(404, 'ALERT_ROUTE_RECEIPT_NOT_FOUND', 'No route receipt belongs to this account and environment.')
            return view(old)

    @app.put('/v1/alert-routing', status_code=201)
    def configure(body: RouteInput, request: Request, idempotency_key: str = Header(default='', alias='Idempotency-Key')):
        with factory.begin() as db:
            user = human(request, db, True, 'members')
            notices.valid_key(idempotency_key)
            lock(db, user)
            fingerprint = digest(canonical(body.model_dump()))
            old = notices.own_intent(db, user, POLICY, idempotency_key)
            if old:
                if old.result['fingerprint'] != fingerprint:
                    fail(409, 'IDEMPOTENCY_CONFLICT', 'This key belongs to a different route review.')
                return view(old)
            active = current(db, user)
            policy = view(active)
            if body.expected_version != policy['version']:
                fail(409, 'STALE_VERSION', 'Reload the route before reviewing it.')
            watched = monitor.current(db, user, monitor.POLICY, 'active')
            delivery = notices.current(db, user)
            if body.enabled and (not watched or not delivery or
                body.expected_monitor_version != watched.result['version'] or body.expected_delivery_version != delivery.result['version']):
                fail(409, 'ALERT_ROUTE_DEPENDENCY_CHANGED', 'Review the exact current monitor and delivery policies.')
            count = db.scalar(select(func.count()).select_from(rows(db, user).subquery()))
            if count >= 200 or count == 199 and body.enabled:
                fail(429, 'ALERT_ROUTE_HISTORY_CAPACITY', 'Route history is bounded to 200 revisions; the last slot is reserved for disabling.')
            result = {'version': policy['version'] + 1, 'enabled': body.enabled,
                'monitor_id': watched.id if watched else None, 'monitor_version': watched.result['version'] if watched else 0,
                'delivery_id': delivery.id if delivery else None, 'delivery_version': delivery.result['version'] if delivery else 0,
                'destination_binding': delivery.result['destination_binding'] if delivery else '', 'note': body.note,
                'key': digest(idempotency_key), 'fingerprint': fingerprint}
            candidate = WorkbenchRun(org_id=user.org_id, env=runtime_environment(db, user.org_id), author_id=user.id,
                kind=POLICY, status='active', duration_ms=0, result=result)
            if body.enabled and guard(db, user, settings, candidate):
                fail(409, 'ALERT_ROUTE_DEPENDENCY_CHANGED', 'Enable and review current authorized monitor and receiver policies first.')
            if active:
                active.status = 'superseded'
            db.add(candidate); db.flush()
            audit(db, user.org_id, user.id, 'operations.alert_route_changed',
                  detail={'receipt_id': candidate.id, 'version': result['version'], 'enabled': body.enabled})
            return view(candidate)
