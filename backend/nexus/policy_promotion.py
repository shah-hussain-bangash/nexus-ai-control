"""Owner-reviewed local reference business policy promotion from staging."""
from decimal import Decimal
from fastapi import Request, Header
from pydantic import Field, field_validator, ValidationError
from sqlalchemy import select, update, func
from .schemas import Strict, PolicyInput
from .db import Policy, Organization, WorkspaceEnvironment, EnvironmentAssignment, WorkbenchRun, uid, now
from .security import fail, digest
from .service import canonical, audit
from .runtime_context import runtime_environment, switching_enabled
from .environment_runtime import runtime_review
from .alert_notifications import valid_key, own_intent
from .policy import reference_policy

BASE = '/v1/environment-policy-promotions'
KIND = 'environment_policy_promotion'
BOUNDARY = 'Local reference business limits only, from staging to an assigned idle active environment. Applying can enable purchasing. No grants, agents, credentials, records, deployment or other runtime configuration are promoted.'


class Target(Strict):
    target_environment: str = Field(pattern=r'^[a-z][a-z0-9-]{1,31}$')


class Apply(Target):
    preview_digest: str = Field(pattern=r'^[a-f0-9]{64}$')
    confirmation: str = Field(max_length=100)
    reason: str = Field(min_length=5, max_length=500)

    @field_validator('reason')
    @classmethod
    def visible(cls, value):
        if len(value.strip()) < 5 or any(ord(c)<32 or ord(c)==127 for c in value):
            raise ValueError('Use a visible review reason on one line.')
        return value.strip()


class Key(Strict):
    key: str = Field(pattern=r'^[A-Za-z0-9_-]{16,100}$')


def lock(db, user):
    db.execute(update(Organization).where(Organization.id == user.org_id).values(name=Organization.name))


def capacity(db, user):
    if db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.org_id == user.org_id,
            WorkbenchRun.kind == KIND)) >= 1000:
        fail(429, 'POLICY_PROMOTION_CAPACITY', 'This workspace reached 1000 promotion/cancellation receipts.')


def snapshot(db, user, target):
    if target == 'staging':
        fail(422, 'POLICY_PROMOTION_TARGET', 'Choose a different local target; staging is protected.')
    environments = {}
    for key in ('staging', target):
        row = db.get(WorkspaceEnvironment, (user.org_id, key))
        if not row or row.state != 'active' or not db.get(EnvironmentAssignment, (user.id, user.org_id, key)):
            fail(403, 'ENVIRONMENT_ACCESS_DENIED', 'An owner must be assigned to both active environments.')
        environments[key] = row.version
    review = runtime_review(db, user.org_id, target)
    if any(review['unfinished_work'].values()) or review['selected_sessions']:
        fail(409, 'POLICY_PROMOTION_TARGET_BUSY', 'The target must have no unfinished work or selected sessions. Finish work and switch its sessions away first.')
    # Deliberate control-plane reads, explicitly scoped to this workspace.
    table = Policy.__table__
    policies = {}
    for key in ('staging', target):
        found = db.execute(select(table).where(table.c.org_id == user.org_id, table.c.env == key,
            table.c.active == 1)).mappings().all()
        if len(found) != 1:
            fail(409, 'POLICY_PROMOTION_POLICY_UNAVAILABLE', 'Each environment must have exactly one active business policy.')
        row = found[0]
        latest = db.scalar(select(func.max(table.c.version)).where(table.c.org_id == user.org_id, table.c.env == key))
        if row['version'] != latest:
            fail(409, 'POLICY_PROMOTION_POLICY_UNAVAILABLE', 'The active policy must be the latest recorded revision.')
        policies[key] = {k: row[k] for k in ('id', 'version', 'threshold', 'maximum', 'name')}
    source, destination = policies['staging'], policies[target]
    try:
        PolicyInput(expected_version=source['version'], threshold=source['threshold'], maximum=source['maximum'], reason='Validate promotion source')
        if Decimal(source['maximum']) <= Decimal(source['threshold']):
            raise ValueError('Invalid limits')
        thresholds = [Decimal(destination['threshold']), Decimal(destination['maximum'])]
        if any(not x.is_finite() or x < 0 for x in thresholds):
            raise ValueError('Invalid target')
        if thresholds[1] < thresholds[0]:
            raise ValueError('Inconsistent target limits')
    except (ValidationError, ValueError, ArithmeticError):
        fail(409, 'POLICY_PROMOTION_INVALID_LIMITS', 'The source must have valid nonnegative approval and higher maximum limits; target limits must be valid.')
    checks = [('supplier:read', '0', 'allow'), ('purchase:create', source['threshold'], 'allow'),
        ('purchase:create', str(Decimal(source['threshold'])+Decimal('.01')), 'require_approval'),
        ('purchase:create', str(Decimal(source['maximum'])+Decimal('.01')), 'deny')]
    if any(reference_policy(action, amount, source['threshold'], source['maximum'])['decision'] != expected
            for action, amount, expected in checks):
        fail(409, 'POLICY_PROMOTION_CHECK_FAILED', 'Reference policy boundary checks failed; no policy was changed.')
    result = {'source_environment': 'staging', 'target_environment': target, 'environment_versions': environments,
        'source_policy': source, 'target_policy': destination,
        'enables_purchasing': Decimal(destination['maximum']) == 0,
        'raises_approval_threshold': Decimal(source['threshold']) > Decimal(destination['threshold']),
        'raises_maximum': Decimal(source['maximum']) > Decimal(destination['maximum']), 'boundary_checks_passed': 4}
    return {**result, 'preview_digest': digest(canonical(result)), 'boundary': BOUNDARY}


def outcome(db, user, row):
    if row.status == 'applied' and not db.get(EnvironmentAssignment, (user.id, user.org_id, row.result['target_environment'])):
        fail(403, 'ENVIRONMENT_ACCESS_DENIED', 'Target membership is required to read this receipt.')
    return {'id': row.id, 'status': row.status, 'created': row.created,
        **{k: v for k, v in row.result.items() if k not in ('key', 'fingerprint')}, 'boundary': BOUNDARY}


def register_policy_promotion(app, factory, settings, human):
    def owner(request, db):
        if not switching_enabled(settings) or settings.policy_mode != 'reference':
            fail(403, 'LOCAL_REFERENCE_ONLY', 'Promotion supports the local reference policy engine only.')
        user = human(request, db, True, 'members')
        if runtime_environment(db, user.org_id) != 'staging':
            fail(409, 'POLICY_PROMOTION_SOURCE', 'Switch to staging before promoting a business policy.')
        return user

    @app.post(BASE+'/preview')
    def preview(request: Request, body: Target):
        with factory.begin() as db:
            user = owner(request, db); lock(db, user)
            return snapshot(db, user, body.target_environment)

    @app.post(BASE+'/recover')
    def recover(request: Request, body: Key):
        with factory() as db:
            user = owner(request, db)
            row = own_intent(db, user, KIND, body.key)
            if not row:
                fail(404, 'POLICY_PROMOTION_NOT_FOUND', 'No receipt matches this account, source environment and key.')
            return outcome(db, user, row)

    @app.post(BASE+'/cancel')
    def cancel(request: Request, body: Key):
        with factory.begin() as db:
            user = owner(request, db); lock(db, user)
            previous = own_intent(db, user, KIND, body.key)
            if previous:
                return outcome(db, user, previous)
            capacity(db, user)
            row = WorkbenchRun(org_id=user.org_id, env='staging', author_id=user.id, kind=KIND,
                status='cancelled', duration_ms=0, result={'key': digest(body.key)})
            db.add(row); db.flush()
            audit(db, user.org_id, user.id, 'environment.policy_promotion_cancelled', detail={'receipt_id': row.id})
            return outcome(db, user, row)

    @app.post(BASE, status_code=201)
    def apply(request: Request, body: Apply, idempotency_key: str = Header(default='', alias='Idempotency-Key')):
        with factory.begin() as db:
            user = owner(request, db); valid_key(idempotency_key); lock(db, user)
            fingerprint = digest(canonical(body.model_dump()))
            previous = own_intent(db, user, KIND, idempotency_key)
            if previous:
                if previous.status == 'cancelled':
                    fail(409, 'POLICY_PROMOTION_CANCELLED', 'This intent was cancelled before promotion.')
                if previous.result['fingerprint'] != fingerprint:
                    fail(409, 'IDEMPOTENCY_CONFLICT', 'This key belongs to a different reviewed promotion.')
                return outcome(db, user, previous)
            current = snapshot(db, user, body.target_environment)
            if body.preview_digest != current['preview_digest']:
                fail(409, 'POLICY_PROMOTION_CHANGED', 'Policy or environment versions changed. Preview again.')
            if body.confirmation != 'APPLY BUSINESS POLICY TO '+body.target_environment:
                fail(409, 'POLICY_PROMOTION_CONFIRMATION', 'Type the exact target confirmation after reviewing changed limits.')
            capacity(db, user)
            source, target = current['source_policy'], current['target_policy']
            table = Policy.__table__
            changed = db.execute(table.update().where(table.c.id == target['id'], table.c.org_id == user.org_id,
                table.c.env == body.target_environment, table.c.active == 1, table.c.version == target['version']).values(active=0))
            if changed.rowcount != 1:
                fail(409, 'POLICY_PROMOTION_CHANGED', 'The target policy changed. Preview again.')
            policy_id = uid()
            db.execute(table.insert().values(id=policy_id, org_id=user.org_id, env=body.target_environment,
                version=target['version']+1, threshold=source['threshold'], maximum=source['maximum'], active=1,
                name='Reviewed local policy from staging', created=now()))
            row = WorkbenchRun(org_id=user.org_id, env='staging', author_id=user.id, kind=KIND, status='applied', duration_ms=0,
                result={'key': digest(idempotency_key), 'fingerprint': fingerprint, 'target_environment': body.target_environment,
                    'source_policy': source, 'previous_target_policy': target, 'target_policy_id': policy_id,
                    'target_policy_version': target['version']+1, 'preview_digest': body.preview_digest})
            db.add(row); db.flush()
            audit(db, user.org_id, user.id, 'environment.policy_promoted', detail={'receipt_id': row.id,
                'target_environment': body.target_environment, 'policy_id': policy_id, 'reason': body.reason})
            return outcome(db, user, row)
