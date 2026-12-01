"""Owner-reviewed removal of completed-call answer/excerpt fields only."""
import math
import re
from typing import Literal
from fastapi import Header, Query, Request
from sqlalchemy import func, or_, select
from .audit_retention import Note, PolicyInput, HoldInput, PlanInput, ApplyInput, Recover, lock
from .db import InferenceCall, WorkbenchRun, now
from .runtime_context import runtime_environment
from .security import digest, fail
from .service import audit, canonical

POLICY = 'inference_answer_retention_policy'
HOLD = 'inference_answer_retention_hold'
PLAN = 'inference_answer_retention_plan'
CONFIRM = 'REMOVE REVIEWED INFERENCE ANSWERS'
BOUNDARY = ('Explicit preview-bound removal of answer text and citation excerpts from old completed inference calls only. '
            'Call identities, idempotency hashes, accounting, provider references, audit events and source documents remain. '
            'Unresolved calls are excluded. Holds apply to this tool only. Downloaded copies and backups are unaffected. '
            'No automatic deletion, provider-side deletion or legal-compliance certification.')


def rows(db, user, kind):
    return select(WorkbenchRun).where(WorkbenchRun.org_id == user.org_id,
        WorkbenchRun.env == runtime_environment(db, user.org_id), WorkbenchRun.kind == kind)


def calls(db, user):
    return select(InferenceCall).where(InferenceCall.org_id == user.org_id,
        InferenceCall.env == runtime_environment(db, user.org_id))


def candidates(db, user):
    return calls(db, user).where(InferenceCall.status == 'completed',
        or_(InferenceCall.result['answer'].as_string().is_not(None),
            InferenceCall.result['citations'].as_string().is_not(None)))


def config_view(row):
    return {'id': row.id, 'status': row.status, 'created': row.created,
        **{key: row.result[key] for key in ('version', 'enabled', 'minimum_age_days', 'note')}} if row else {
        'id': None, 'status': 'not_configured', 'created': None, 'version': 0,
        'enabled': False, 'minimum_age_days': 30, 'note': ''}


def policy(db, user):
    found = db.scalars(rows(db, user, POLICY).where(WorkbenchRun.status == 'active').limit(2)).all()
    if len(found) > 1:
        fail(409, 'ANSWER_RETENTION_POLICY_INCONSISTENT', 'Multiple active policies require owner review.')
    row = found[0] if found else None
    return row, config_view(row)


def holds(db, user):
    found = db.scalars(rows(db, user, HOLD).limit(501)).all()
    if len(found) > 500:
        fail(409, 'ANSWER_RETENTION_HOLD_CAPACITY', 'Hold inventory exceeds its supported bound.')
    result = {}
    for row in found:
        target = row.result['call_id']
        if target in result:
            fail(409, 'ANSWER_RETENTION_HOLD_INCONSISTENT', 'Duplicate holds require owner review.')
        result[target] = row
    return result


def hold_view(row):
    return {'held': row.status == 'active', 'version': row.result['version'], 'note': row.result['note']} if row else {
        'held': False, 'version': 0, 'note': ''}


def has_payload(row):
    return (row.status == 'completed' and type(row.result) is dict and not row.result.get('answer_retention')
            and (type(row.result.get('answer')) is str or type(row.result.get('citations')) is list))


def eligible(row, config, hold, timestamp):
    return (config['enabled'] and not hold['held'] and has_payload(row)
            and type(row.created) in (int, float) and math.isfinite(row.created)
            and 0 <= row.created <= timestamp - config['minimum_age_days'] * 86400)


def snapshot(row):
    return digest(canonical({'created': row.created, 'status': row.status, 'result': row.result,
        'charged': row.charged, 'reserved': row.reserved,
        'input_tokens': row.input_tokens, 'output_tokens': row.output_tokens}))


def plan_view(row):
    return {'id': row.id, 'status': row.status, 'created': row.created,
        'policy_version': row.result['policy_version'], 'expires': row.result['expires'],
        'targets': [{'id': target['id'], 'created': target['created']} for target in row.result['targets']],
        'note': row.result['note'], 'more_candidates': row.result['more_candidates'],
        'removed_count': row.result.get('removed_count', 0),
        'applied_at': row.result.get('applied_at'), 'boundary': BOUNDARY}


def own_intent(db, user, kind, key):
    return next((row for row in db.scalars(rows(db, user, kind).where(WorkbenchRun.author_id == user.id))
                 if row.result.get('key') == digest(key)), None)


def register_inference_retention(app, factory, human):
    @app.get('/v1/inference-answer-retention')
    def overview(request: Request, offset: int = Query(0, ge=0, le=10000), limit: int = Query(25, ge=1, le=50)):
        with factory() as db:
            user = human(request, db, False, 'members')
            _, config = policy(db, user)
            protected = holds(db, user)
            timestamp = now()
            found = db.scalars(candidates(db, user).order_by(InferenceCall.created, InferenceCall.id).offset(offset).limit(limit + 1)).all()
            return {'policy': config, 'sampled_at': timestamp,
                'items': [{'id': row.id, 'created': row.created, 'status': row.status,
                    'hold': hold_view(protected.get(row.id)),
                    'eligible': eligible(row, config, hold_view(protected.get(row.id)), timestamp)} for row in found[:limit]],
                'next_offset': offset + limit if len(found) > limit else None,
                'plans': [plan_view(row) for row in db.scalars(rows(db, user, PLAN).order_by(WorkbenchRun.created.desc(), WorkbenchRun.id).limit(20))],
                'boundary': BOUNDARY}

    @app.get('/v1/inference-answer-retention/history')
    def history(request: Request, kind: Literal['policy', 'plan'] = 'policy', offset: int = Query(0, ge=0, le=10000), limit: int = Query(20, ge=1, le=50)):
        with factory() as db:
            user = human(request, db, False, 'members')
            found = db.scalars(rows(db, user, POLICY if kind == 'policy' else PLAN).order_by(WorkbenchRun.created.desc(), WorkbenchRun.id).offset(offset).limit(limit + 1)).all()
            return {'items': [config_view(row) if kind == 'policy' else plan_view(row) for row in found[:limit]],
                    'next_offset': offset + limit if len(found) > limit else None}

    @app.post('/v1/inference-answer-retention/{kind}/recover')
    def recover(kind: str, body: Recover, request: Request):
        if kind not in ('policy', 'plan'):
            fail(404, 'NOT_FOUND', 'Unknown answer-retention operation.')
        with factory() as db:
            user = human(request, db, True, 'members')
            row = own_intent(db, user, POLICY if kind == 'policy' else PLAN, body.key)
            if not row:
                fail(404, 'ANSWER_RETENTION_RECEIPT_NOT_FOUND', 'No matching receipt belongs to this account and environment.')
            return config_view(row) if kind == 'policy' else plan_view(row)

    @app.put('/v1/inference-answer-retention/holds/{id}')
    def change_hold(id: str, body: HoldInput, request: Request):
        with factory.begin() as db:
            user = human(request, db, True, 'members')
            lock(db, user)
            target = db.scalar(calls(db, user).where(InferenceCall.id == id).with_for_update())
            if not target or not has_payload(target):
                fail(404, 'ANSWER_RETENTION_CALL_UNAVAILABLE', 'Only retained completed-call answer payloads can be held or released.')
            protected = holds(db, user)
            old = protected.get(id)
            version = hold_view(old)['version']
            if body.expected_version != version:
                fail(409, 'STALE_VERSION', 'Reload the hold before changing it.')
            if not old and len(protected) >= 500:
                fail(429, 'ANSWER_RETENTION_HOLD_CAPACITY', 'This environment retains at most 500 hold records; existing holds were preserved.')
            payload = {'call_id': id, 'version': version + 1, 'note': body.note}
            if old:
                old.status = 'active' if body.held else 'released'
                old.result = payload
            else:
                old = WorkbenchRun(org_id=user.org_id, env=runtime_environment(db, user.org_id), author_id=user.id,
                    kind=HOLD, status='active' if body.held else 'released', duration_ms=0, result=payload)
                db.add(old)
            db.flush()
            audit(db, user.org_id, user.id, 'inference.answer_hold_changed',
                detail={'call_id': id, 'held': body.held, 'version': version + 1})
            return {'id': old.id, 'status': old.status, **hold_view(old)}

    def create(body, request, key, kind):
        with factory.begin() as db:
            user = human(request, db, True, 'members')
            if not re.fullmatch(r'[A-Za-z0-9_-]{16,100}', key):
                fail(422, 'IDEMPOTENCY_KEY_REQUIRED', 'Use a 16–100 character intent key.')
            lock(db, user)
            fingerprint = digest(canonical(body.model_dump()))
            old = own_intent(db, user, kind, key)
            if old:
                if old.result['fingerprint'] != fingerprint:
                    fail(409, 'IDEMPOTENCY_CONFLICT', 'This key belongs to a different answer-retention request.')
                return config_view(old) if kind == POLICY else plan_view(old)
            active, config = policy(db, user)
            if body.expected_version != config['version']:
                fail(409, 'STALE_VERSION', 'Reload the answer-retention policy.')
            count = db.scalar(select(func.count()).select_from(rows(db, user, kind).subquery()))
            if count >= 200 or kind == POLICY and body.enabled and count == 199:
                fail(429, 'ANSWER_RETENTION_HISTORY_CAPACITY', 'History is bounded to 200 receipts; the final policy slot is reserved for disabling.')
            if kind == POLICY:
                if active:
                    active.status = 'superseded'
                status = 'active'
                payload = {'version': config['version'] + 1, 'enabled': body.enabled, 'minimum_age_days': body.minimum_age_days, 'note': body.note}
            else:
                if not config['enabled']:
                    fail(409, 'ANSWER_RETENTION_DISABLED', 'Enable and review a policy before previewing removal.')
                protected = holds(db, user)
                timestamp = now()
                held_ids = [id for id, hold in protected.items() if hold.status == 'active']
                query = candidates(db, user).where(InferenceCall.created >= 0,
                    InferenceCall.created <= timestamp - config['minimum_age_days'] * 86400)
                if held_ids:
                    query = query.where(InferenceCall.id.notin_(held_ids))
                found = db.scalars(query.order_by(InferenceCall.created, InferenceCall.id).limit(101)).all()
                targets = []
                for row in found[:100]:
                    hold = hold_view(protected.get(row.id))
                    if eligible(row, config, hold, timestamp):
                        targets.append({'id': row.id, 'created': row.created, 'payload_sha256': snapshot(row), 'hold_version': hold['version']})
                status = 'previewed'
                payload = {'policy_version': config['version'], 'expires': timestamp + 900,
                    'targets': targets, 'more_candidates': len(found) > 100, 'note': body.note}
            row = WorkbenchRun(org_id=user.org_id, env=runtime_environment(db, user.org_id), author_id=user.id,
                kind=kind, status=status, duration_ms=0, result={**payload, 'key': digest(key), 'fingerprint': fingerprint})
            db.add(row)
            db.flush()
            audit(db, user.org_id, user.id, 'inference.answer_retention_policy_changed' if kind == POLICY else 'inference.answer_retention_previewed',
                detail={'receipt_id': row.id, 'policy_version': payload.get('version', payload.get('policy_version')),
                        'targets': len(payload.get('targets', []))})
            return config_view(row) if kind == POLICY else plan_view(row)

    @app.put('/v1/inference-answer-retention/policy', status_code=201)
    def save_policy(body: PolicyInput, request: Request, idempotency_key: str = Header(default='', alias='Idempotency-Key')):
        return create(body, request, idempotency_key, POLICY)

    @app.post('/v1/inference-answer-retention/plans', status_code=201)
    def preview(body: PlanInput, request: Request, idempotency_key: str = Header(default='', alias='Idempotency-Key')):
        return create(body, request, idempotency_key, PLAN)

    @app.post('/v1/inference-answer-retention/plans/{id}/apply')
    def apply(id: str, body: ApplyInput, request: Request):
        with factory.begin() as db:
            user = human(request, db, True, 'members')
            lock(db, user)
            plan = db.scalar(rows(db, user, PLAN).where(WorkbenchRun.id == id).with_for_update())
            if not plan:
                fail(404, 'ANSWER_RETENTION_PLAN_NOT_FOUND', 'No removal plan exists in this environment.')
            fingerprint = digest(canonical(body.model_dump()))
            if plan.status == 'applied':
                if plan.result['apply_fingerprint'] != fingerprint:
                    fail(409, 'IDEMPOTENCY_CONFLICT', 'This plan already applied with different confirmation.')
                return plan_view(plan)
            timestamp = now()
            _, config = policy(db, user)
            if body.confirmation != CONFIRM:
                fail(422, 'ANSWER_RETENTION_CONFIRMATION_REQUIRED', 'Type the exact displayed confirmation.')
            if plan.status != 'previewed' or plan.result['expires'] <= timestamp:
                fail(409, 'ANSWER_RETENTION_PLAN_EXPIRED', 'Create a fresh removal preview.')
            if not config['enabled'] or body.expected_version != config['version'] or plan.result['policy_version'] != config['version']:
                fail(409, 'STALE_VERSION', 'The retention policy changed. Create a fresh preview.')
            protected = holds(db, user)
            selected = []
            for target in plan.result['targets']:
                row = db.scalar(calls(db, user).where(InferenceCall.id == target['id']).with_for_update())
                hold = hold_view(protected.get(target['id']))
                if not row or not eligible(row, config, hold, timestamp) or hold['version'] != target['hold_version'] or snapshot(row) != target['payload_sha256']:
                    fail(409, 'ANSWER_RETENTION_PLAN_STALE', 'A call or hold changed. Nothing was removed; create a fresh preview.')
                selected.append(row)
            for row in selected:
                retained = {key: value for key, value in row.result.items() if key not in ('answer', 'citations')}
                row.result = {**retained, 'answer_retention': {'removed_at': timestamp, 'plan_id': plan.id}}
            plan.status = 'applied'
            plan.result = {**plan.result, 'apply_fingerprint': fingerprint, 'applied_at': timestamp,
                           'removed_count': len(selected), 'apply_note': body.note}
            audit(db, user.org_id, user.id, 'inference.answers_removed',
                detail={'plan_id': plan.id, 'count': len(selected), 'policy_version': config['version']})
            return plan_view(plan)
