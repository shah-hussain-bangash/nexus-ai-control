"""Exact scoped objectives over matured recorded inference outcomes only."""
from fastapi import Header, Query, Request
from pydantic import Field
from sqlalchemy import case, func, select
from . import alert_notifications as notices
from .audit_retention import Note, Recover, lock
from .db import InferenceCall, WorkbenchRun, now
from .runtime_context import runtime_environment
from .security import digest, fail
from .service import audit, canonical

POLICY = 'inference_service_objective_policy'
SAMPLE = 'inference_service_objective_sample'
MATURITY_SECONDS = 300
BOUNDARY = ('Objectives over recorded inference rows in this workspace/environment only. '
    'The rolling window ends five minutes before sampling; older pending, unknown, reconciled and other '
    'noncompleted rows count as noncompletion. Timing uses saved local durations. Not uptime, delivered-answer '
    'quality, provider-verified performance, continuous monitoring, alert routing or production acceptance.')


class PolicyInput(Note):
    expected_version: int = Field(strict=True, ge=0)
    enabled: bool = Field(strict=True)
    window_days: int = Field(strict=True, ge=1, le=30)
    minimum_calls: int = Field(strict=True, ge=1, le=1000000)
    completion_target_bps: int = Field(strict=True, ge=1, le=10000)
    timely_target_bps: int = Field(strict=True, ge=1, le=10000)
    duration_threshold_ms: int = Field(strict=True, ge=1, le=300000)


class SampleInput(Note):
    expected_version: int = Field(strict=True, ge=0)


def rows(db, user, kind):
    return notices.rows(db, user, kind)


def current(db, user):
    found = db.scalars(rows(db, user, POLICY).where(WorkbenchRun.status == 'active').limit(2)).all()
    if len(found) > 1:
        fail(409, 'SERVICE_OBJECTIVE_POLICY_INCONSISTENT', 'Multiple active objective policies require owner review.')
    return found[0] if found else None


def policy_view(row):
    keys = ('version', 'enabled', 'window_days', 'minimum_calls', 'completion_target_bps',
            'timely_target_bps', 'duration_threshold_ms', 'note')
    return {'id': row.id, 'status': row.status, 'created': row.created,
            **{key: row.result[key] for key in keys}} if row else {
        'id': None, 'status': 'not_configured', 'created': None, 'version': 0, 'enabled': False,
        'window_days': 7, 'minimum_calls': 100, 'completion_target_bps': 9900,
        'timely_target_bps': 9500, 'duration_threshold_ms': 30000, 'note': ''}


def percent(numerator, denominator):
    if not denominator:
        return None
    scaled = numerator * 1000000 // denominator
    return str(scaled // 10000) + '.' + str(scaled % 10000).zfill(4)


def assess(config, counts, timestamp):
    total = counts['total']
    status = ('disabled' if not config['enabled'] else 'no_data' if total == 0 else
              'insufficient_data' if total < config['minimum_calls'] else 'evaluated')
    objectives = []
    for metric, numerator, target in (
        ('recorded_completion', counts['completed'], config['completion_target_bps']),
        ('timely_recorded_completion', counts['timely_completed'], config['timely_target_bps'])):
        result = 'not_evaluated' if status != 'evaluated' else 'met' if numerator * 10000 >= total * target else 'missed'
        objectives.append({'metric': metric, 'numerator': str(numerator), 'denominator': str(total),
                           'percent_floor': percent(numerator, total), 'target_bps': target, 'status': result})
    if status == 'evaluated':
        status = 'missed' if any(row['status'] == 'missed' for row in objectives) else 'met'
    end = timestamp - MATURITY_SECONDS
    return {'sampled_at': timestamp, 'window_start': end - config['window_days'] * 86400,
        'window_end_exclusive': end, 'maturity_seconds': MATURITY_SECONDS, 'status': status,
        'policy_id': config['id'], 'policy_version': config['version'],
        'window_days': config['window_days'], 'minimum_calls': config['minimum_calls'],
        'duration_threshold_ms': config['duration_threshold_ms'],
        'counts': {key: str(value) for key, value in counts.items()}, 'objectives': objectives}


def measure(db, user, config):
    timestamp = now()
    end = timestamp - MATURITY_SECONDS
    completed = InferenceCall.status == 'completed'
    # Zero can be an unmeasured legacy/default duration, so require positive timing.
    timely = completed & (InferenceCall.duration_ms > 0) & (InferenceCall.duration_ms <= config['duration_threshold_ms'])
    valid_timing = completed & (InferenceCall.duration_ms > 0) & (InferenceCall.duration_ms < float('inf'))
    def count(condition):
        return func.coalesce(func.sum(case((condition, 1), else_=0)), 0)
    query = select(func.count(), count(completed), count(timely), count(valid_timing),
        count(InferenceCall.status == 'pending'), count(InferenceCall.status == 'unknown'),
        count(InferenceCall.status == 'reconciled')).where(InferenceCall.org_id == user.org_id,
        InferenceCall.env == runtime_environment(db, user.org_id),
        InferenceCall.created >= max(0, end - config['window_days'] * 86400), InferenceCall.created < end)
    values = db.execute(query).one()
    names = ('total', 'completed', 'timely_completed', 'completed_with_valid_timing', 'pending', 'unknown', 'reconciled')
    counts = dict(zip(names, (int(value) for value in values)))
    counts['other'] = counts['total'] - sum(counts[key] for key in ('completed', 'pending', 'unknown', 'reconciled'))
    counts['completed_without_valid_timing'] = counts['completed'] - counts['completed_with_valid_timing']
    return assess(config, counts, timestamp)


def sample_view(row, version):
    return {'id': row.id, 'status': row.status, 'created': row.created,
        **{key: value for key, value in row.result.items() if key not in ('key', 'fingerprint')},
        'stale_policy': row.result['policy_version'] != version, 'boundary': BOUNDARY}


def register_service_objectives(app, factory, human):
    @app.get('/v1/inference-service-objectives')
    def overview(request: Request):
        with factory() as db:
            user = human(request, db)
            policy = policy_view(current(db, user))
            return {'policy': policy, 'live': measure(db, user, policy), 'boundary': BOUNDARY}

    @app.get('/v1/inference-service-objectives/history')
    def history(request: Request, kind: str = Query('sample', pattern='^(policy|sample)$'),
                offset: int = Query(0, ge=0, le=10000), limit: int = Query(20, ge=1, le=50)):
        with factory() as db:
            user = human(request, db)
            version = policy_view(current(db, user))['version']
            found = db.scalars(rows(db, user, POLICY if kind == 'policy' else SAMPLE)
                .order_by(WorkbenchRun.created.desc(), WorkbenchRun.id).offset(offset).limit(limit + 1)).all()
            return {'items': [policy_view(row) if kind == 'policy' else sample_view(row, version) for row in found[:limit]],
                    'next_offset': offset + limit if len(found) > limit else None}

    @app.post('/v1/inference-service-objectives/{kind}/recover')
    def recover(kind: str, body: Recover, request: Request):
        if kind not in ('policy', 'sample'):
            fail(404, 'NOT_FOUND', 'Unknown objective operation.')
        with factory() as db:
            user = human(request, db, True)
            row = notices.own_intent(db, user, POLICY if kind == 'policy' else SAMPLE, body.key)
            if not row:
                fail(404, 'SERVICE_OBJECTIVE_RECEIPT_NOT_FOUND', 'No receipt belongs to this account and environment.')
            return policy_view(row) if kind == 'policy' else sample_view(row, policy_view(current(db, user))['version'])

    def save(body, request, key, kind):
        with factory.begin() as db:
            user = human(request, db, True, 'members' if kind == POLICY else 'operate')
            notices.valid_key(key)
            lock(db, user)
            fingerprint = digest(canonical(body.model_dump()))
            old = notices.own_intent(db, user, kind, key)
            config_row = current(db, user)
            config = policy_view(config_row)
            if old:
                if old.result['fingerprint'] != fingerprint:
                    fail(409, 'IDEMPOTENCY_CONFLICT', 'This key belongs to a different objective request.')
                return policy_view(old) if kind == POLICY else sample_view(old, config['version'])
            if body.expected_version != config['version']:
                fail(409, 'STALE_VERSION', 'Reload the current objective policy before submitting.')
            count = db.scalar(select(func.count()).select_from(rows(db, user, kind).subquery()))
            capacity = 200 if kind == POLICY else 500
            if count >= capacity or kind == POLICY and count == 199 and body.enabled:
                fail(429, 'SERVICE_OBJECTIVE_HISTORY_CAPACITY', 'Objective history is bounded; the final policy slot is reserved for disabling. Earlier records were preserved.')
            if kind == POLICY:
                if config_row:
                    config_row.status = 'superseded'
                result = {key: value for key, value in body.model_dump().items() if key != 'expected_version'}
                result['version'] = config['version'] + 1
                status = 'active'
            else:
                result = {**measure(db, user, config), 'note': body.note}
                status = result.pop('status')
            row = WorkbenchRun(org_id=user.org_id, env=runtime_environment(db, user.org_id), author_id=user.id,
                kind=kind, status=status, duration_ms=0, result={**result, 'key': digest(key), 'fingerprint': fingerprint})
            db.add(row); db.flush()
            audit(db, user.org_id, user.id, 'operations.service_objective_policy_changed' if kind == POLICY else 'operations.service_objective_sample_recorded',
                detail={'receipt_id': row.id, 'policy_version': row.result.get('version', row.result.get('policy_version')), 'status': status})
            return policy_view(row) if kind == POLICY else sample_view(row, config['version'])

    @app.put('/v1/inference-service-objectives/policy', status_code=201)
    def policy(body: PolicyInput, request: Request, idempotency_key: str = Header(default='', alias='Idempotency-Key')):
        return save(body, request, idempotency_key, POLICY)

    @app.post('/v1/inference-service-objectives/sample', status_code=201)
    def sample(body: SampleInput, request: Request, idempotency_key: str = Header(default='', alias='Idempotency-Key')):
        return save(body, request, idempotency_key, SAMPLE)
