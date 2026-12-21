"""Explicit local reference application entitlements and reviewed-evidence handoff."""
import re
from typing import Literal
from uuid import UUID
from fastapi import Request, Header, Depends
from pydantic import Field, field_validator, model_validator
from sqlalchemy import select, func
from .schemas import Strict, PurchaseArguments
from .db import WorkbenchRun, User, Agent, Tool, Grant, Audit, DurableRun, now
from .runtime_context import runtime_environment, environment_user_allowed
from .security import fail, digest
from .service import canonical, audit, active_policy
from .business_connector import connector_identity

BASE = '/v1/reference-evidence'
ENTITLEMENT = 'reference_evidence_entitlement'
STATE = 'reference_evidence_state'
EVENT = 'reference_evidence_event'
CANCEL = 'reference_evidence_cancel'
BOUNDARY = ('Local synthetic handoff only. Explicit reference-application grants do not establish '
            'native NAWA membership, authenticated external review, or authority to execute a purchase.')


def reference_mode(settings):
    return settings.mode == 'local' and settings.business_connector == 'synthetic'


def enabled(settings):
    if not reference_mode(settings):
        fail(403, 'REFERENCE_HANDOFF_DISABLED', 'Reference evidence requires local mode and the synthetic connector.')


def record_id(org, environment, kind, key):
    return digest(canonical([org, environment, kind, key]))


def record(db, org, environment, kind, key):
    return db.scalar(select(WorkbenchRun).where(
        WorkbenchRun.id == record_id(org, environment, kind, key), WorkbenchRun.org_id == org,
        WorkbenchRun.env == environment, WorkbenchRun.kind == kind).execution_options(populate_existing=True))


def entitled(db, user, org, environment, permission):
    if (not user or not user.active or user.org_id != org or
            not environment_user_allowed(db, user.id, org, environment, allow_non_staging=True)):
        return False
    row = record(db, org, environment, ENTITLEMENT, user.id)
    return bool(row and type(row.result) is dict and row.result.get('user_id') == user.id and
                row.result.get(permission) is True and type(row.result.get('version')) is int and row.result['version'] >= 1)


class GrantInput(Strict):
    expected_version: int = Field(ge=0, strict=True)
    producer: bool = Field(strict=True)
    consumer: bool = Field(strict=True)
    note: str = Field(min_length=5, max_length=500)

    @field_validator('note')
    @classmethod
    def visible(cls, value):
        if len(value.strip()) < 5 or any(ord(c) < 32 or ord(c) == 127 for c in value):
            raise ValueError('Use a visible one-line note.')
        return value.strip()


class Source(Strict):
    system: Literal['nawa-reference']
    document_id: str = Field(pattern=r'^[A-Za-z0-9_-]{1,64}$')
    document_version: int = Field(ge=1, le=2147483647, strict=True)
    document_sha256: str = Field(pattern=r'^[a-f0-9]{64}$')
    chunk: int = Field(ge=1, le=2147483647, strict=True)
    sha256: str = Field(pattern=r'^[a-f0-9]{64}$')


class Message(Strict):
    schema_version: Literal['reference-reviewed-evidence/1']
    event_type: Literal['evidence.reviewed', 'evidence.withdrawn']
    evidence_id: str = Field(min_length=36, max_length=36)
    revision: int = Field(ge=1, le=20, strict=True)
    source: Source
    subject_ids: list[str] = Field(min_length=1, max_length=30)
    issued_at: int = Field(ge=1, strict=True)
    expires_at: int = Field(ge=1, strict=True)
    review_ref: str | None = Field(default=None, pattern=r'^[A-Za-z0-9_-]{1,64}$')
    withdraws_revision: int | None = Field(default=None, ge=1, le=19, strict=True)
    reason: Literal['source_changed', 'access_revoked', 'review_revoked', 'expired', 'other'] | None = None

    @field_validator('evidence_id')
    @classmethod
    def canonical_uuid(cls, value):
        if str(UUID(value)) != value:
            raise ValueError('Use a canonical lowercase UUID.')
        return value

    @field_validator('subject_ids')
    @classmethod
    def subjects(cls, value):
        if len(set(value)) != len(value) or any(not re.fullmatch(r'[A-Za-z0-9_-]{1,64}', id) for id in value):
            raise ValueError('Use distinct reference application subject IDs.')
        return sorted(value)

    @model_validator(mode='after')
    def event_shape(self):
        if not self.issued_at < self.expires_at <= self.issued_at + 3600:
            raise ValueError('Evidence lifetime must be positive and at most one hour.')
        if self.event_type == 'evidence.reviewed':
            if self.review_ref is None or self.withdraws_revision is not None or self.reason is not None:
                raise ValueError('Reviewed evidence requires only a review reference.')
        elif self.withdraws_revision is None or self.reason is None or self.review_ref is not None:
            raise ValueError('Withdrawn evidence requires a prior revision and reason, without a review reference.')
        return self


def source_binding(source):
    value = source.model_dump() if isinstance(source, Source) else dict(source)
    value.pop('system', None)
    return {'version': 1, 'sources': [value]}


def grant_version(db, org, environment, user_id):
    row = record(db, org, environment, ENTITLEMENT, user_id)
    return row.result.get('version') if row and type(row.result) is dict else None


def current(db, user, org, environment, reference, sources):
    row = record(db, org, environment, STATE, reference['evidence_id'])
    if not row or type(row.result) is not dict:
        return False
    value = row.result
    producer = db.get(User, value.get('producer_id'))
    if sources != source_binding(value.get('source', {}))['sources']:
        return False
    if (value.get('revision') != reference['revision'] or value.get('fingerprint') != reference['event_sha256'] or
            value.get('event_type') != 'evidence.reviewed' or type(value.get('expires_at')) is not int or
            value['expires_at'] <= now() or not entitled(db, producer, org, environment, 'producer') or
            not entitled(db, user, org, environment, 'consumer') or user.id not in value.get('subject_ids', [])):
        return False
    if (type(value.get('producer_grant_version')) is not int or
            value['producer_grant_version'] != grant_version(db, org, environment, producer.id) or
            type(value.get('consumer_grant_versions')) is not dict or
            type(value['consumer_grant_versions'].get(user.id)) is not int or
            value['consumer_grant_versions'][user.id] != grant_version(db, org, environment, user.id)):
        return False
    from .proposal_evidence import binding_current
    return binding_current(db, producer, org, environment, source_binding(value['source']))


def require_consumer(db, user, org, environment, state):
    if (not entitled(db, user, org, environment, 'consumer') or
            user.id not in state.result.get('subject_ids', [])):
        fail(404, 'REFERENCE_EVIDENCE_NOT_FOUND', 'Evidence is unavailable in your application scope.')


def view(row):
    value = row.result
    return {'id': row.id, 'evidence_id': value['evidence_id'], 'revision': value['revision'],
            'event_type': value['event_type'], 'expires_at': value['expires_at'],
            'status': 'withdrawn' if value['event_type'] == 'evidence.withdrawn' else 'expired' if value['expires_at'] <= now() else 'reviewed',
            'event_sha256': value['fingerprint'], 'source': value['source'], 'boundary': BOUNDARY}


def consumer_view(db, user, row):
    from .proposal_evidence import binding_current
    environment = runtime_environment(db, user.org_id)
    readable = binding_current(db, user, user.org_id, environment, source_binding(row.result['source']))
    reference = {'evidence_id': row.result['evidence_id'], 'revision': row.result['revision'],
                 'event_sha256': row.result['fingerprint']}
    binding = {**source_binding(row.result['source']), 'version': 2, 'handoff': reference}
    return {**view(row), 'source': row.result['source'] if readable else None, 'source_readable': readable,
            'evidence_current': binding_current(db, user, user.org_id, environment, binding)}


def receive(db, user, body):
    environment = runtime_environment(db, user.org_id)
    value = body.model_dump()
    fingerprint = digest(canonical(value))
    old_event = record(db, user.org_id, environment, EVENT, body.evidence_id + ':' + str(body.revision))
    if old_event:
        if old_event.author_id != user.id or old_event.result.get('fingerprint') != fingerprint:
            fail(409, 'REFERENCE_EVENT_CONFLICT', 'This evidence revision belongs to another immutable event.')
        state = record(db, user.org_id, environment, STATE, body.evidence_id)
        return {**view(old_event), 'replayed': True, 'current_revision': state.result['revision'] if state else None}
    if body.expires_at <= now():
        fail(409, 'REFERENCE_EVENT_EXPIRED', 'The unrecorded evidence event expired and cannot be admitted.')
    if body.issued_at > now() + 5:
        fail(409, 'REFERENCE_EVENT_CLOCK_SKEW', 'The evidence clock is ahead of the permitted reference window.')
    if not entitled(db, user, user.org_id, environment, 'producer'):
        fail(403, 'REFERENCE_PRODUCER_REQUIRED', 'An explicit reference producer grant is required.')
    state = record(db, user.org_id, environment, STATE, body.evidence_id)
    if state and state.author_id != user.id:
        fail(409, 'REFERENCE_PRODUCER_CONFLICT', 'The reserved evidence identity belongs to another producer.')
    previous = state.result if state else None
    expected = previous['revision'] + 1 if previous else 1
    if body.revision != expected:
        fail(409, 'REFERENCE_REVISION_ORDER', 'Events must advance exactly one revision; gaps and reordering are rejected.')
    if body.event_type == 'evidence.withdrawn':
        if (not previous or previous['event_type'] != 'evidence.reviewed' or
                body.withdraws_revision != previous['revision'] or
                value['source'] != previous['source'] or value['subject_ids'] != previous['subject_ids']):
            fail(409, 'REFERENCE_WITHDRAWAL_CONFLICT', 'Withdraw the exact current reviewed revision and scope.')
    else:
        from .proposal_evidence import binding_current
        if not binding_current(db, user, user.org_id, environment, source_binding(body.source)):
            fail(409, 'REFERENCE_SOURCE_UNAVAILABLE', 'The reviewed source must be current and readable by its producer.')
        for id in body.subject_ids:
            if not entitled(db, db.get(User, id), user.org_id, environment, 'consumer'):
                fail(422, 'REFERENCE_SUBJECT_UNAVAILABLE', 'Every subject requires explicit active reference consumer access.')
    if not state:
        count = db.scalar(select(func.count()).select_from(WorkbenchRun).where(
            WorkbenchRun.org_id == user.org_id, WorkbenchRun.env == environment, WorkbenchRun.kind == STATE))
        if count >= 100:
            fail(429, 'REFERENCE_CAPACITY', 'This bounded environment supports 100 reserved evidence identities.')
    saved = {**value, 'fingerprint': fingerprint, 'producer_id': user.id,
             'producer_grant_version': grant_version(db, user.org_id, environment, user.id),
             'consumer_grant_versions': {id: grant_version(db, user.org_id, environment, id) for id in body.subject_ids}}
    event = WorkbenchRun(id=record_id(user.org_id, environment, EVENT, body.evidence_id + ':' + str(body.revision)),
        org_id=user.org_id, env=environment, author_id=user.id, kind=EVENT, status='completed', duration_ms=0, result=saved)
    db.add(event)
    if state is None:
        state = WorkbenchRun(id=record_id(user.org_id, environment, STATE, body.evidence_id),
            org_id=user.org_id, env=environment, author_id=user.id, kind=STATE,
            status='completed', duration_ms=0, result=saved)
        db.add(state)
    else:
        state.result = saved
    db.flush()
    audit(db, user.org_id, user.id, 'reference_evidence.received', detail={
        'evidence_id': body.evidence_id, 'revision': body.revision,
        'event_type': body.event_type, 'event_sha256': fingerprint})
    return {**view(event), 'replayed': False}


class Proposal(Strict):
    agent_id: str = Field(pattern=r'^[A-Za-z0-9_-]{1,64}$')
    tool_id: str = Field(pattern=r'^[A-Za-z0-9_-]{1,64}$')
    arguments: PurchaseArguments


class Queue(Proposal):
    preview_digest: str = Field(pattern=r'^[a-f0-9]{64}$')
    reviewed: bool = Field(strict=True)
    note: str = Field(min_length=5, max_length=500)

    @field_validator('note')
    @classmethod
    def visible(cls, value):
        return GrantInput.visible(value)

    @model_validator(mode='after')
    def confirmed(self):
        if self.reviewed is not True:
            raise ValueError('Explicit review confirmation is required.')
        return self


def proposal(db, settings, user, evidence_id, body):
    from .proposal_evidence import binding_current
    from .durable import RunInput
    environment = runtime_environment(db, user.org_id)
    state = record(db, user.org_id, environment, STATE, evidence_id)
    if not state:
        fail(404, 'REFERENCE_EVIDENCE_NOT_FOUND', 'Evidence is unavailable in your application scope.')
    require_consumer(db, user, user.org_id, environment, state)
    reference = {'evidence_id': evidence_id, 'revision': state.result['revision'], 'event_sha256': state.result['fingerprint']}
    binding = {**source_binding(state.result['source']), 'version': 2, 'handoff': reference}
    if not binding_current(db, user, user.org_id, environment, binding):
        fail(409, 'REFERENCE_EVIDENCE_CHANGED', 'Evidence is withdrawn, expired, stale or no longer authorized.')
    agent = db.scalar(select(Agent).where(Agent.id == body.agent_id, Agent.org_id == user.org_id, Agent.env == environment))
    tool = db.scalar(select(Tool).where(Tool.id == body.tool_id, Tool.org_id == user.org_id, Tool.env == environment))
    if (not agent or agent.status != 'active' or not tool or tool.kind != 'purchase' or
            tool.status != 'validated' or tool.version != '1.0' or
            not db.scalar(select(Grant.id).where(Grant.org_id == user.org_id, Grant.env == environment,
                Grant.agent_id == agent.id, Grant.tool_id == tool.id, Grant.scope == 'purchase:create'))):
        fail(409, 'REFERENCE_TOOL_UNAVAILABLE', 'Choose a currently active agent and authorized purchase tool.')
    workflow = RunInput(name='Reviewed reference evidence action', agent_id=agent.id, steps=[
        {'kind': 'checkpoint', 'label': 'Reference evidence received'},
        {'kind': 'approval', 'label': 'Independent reference evidence review'},
        {'kind': 'governed_action', 'label': 'Governed purchase request', 'tool_id': tool.id,
         'request': {'action': 'purchase:create', 'resource': 'purchase_requests', 'arguments': body.arguments.model_dump()}},
        {'kind': 'output', 'label': 'Collect confirmed operation outcome'}])
    policy = active_policy(db, user.org_id, environment)
    pin = {'workflow': workflow.model_dump(), 'evidence': binding, 'actor_id': user.id,
           'org_id': user.org_id, 'environment': environment, 'agent_generation': agent.generation,
           'policy_version': policy.version, 'policy_threshold': policy.threshold,
           'policy_maximum': policy.maximum, 'destination': connector_identity(settings)}
    return workflow, binding, digest(canonical(pin))


async def strict_json(request: Request):
    from .provider_json import decode
    media = request.headers.getlist('content-type')
    if len(media) != 1 or media[0].split(';', 1)[0].strip().lower() != 'application/json':
        fail(415, 'REFERENCE_JSON_REQUIRED', 'Use one application/json content type.')
    raw = await request.body()
    if len(raw) > 16384:
        fail(413, 'REFERENCE_MESSAGE_TOO_LARGE', 'Reference JSON is limited to 16 KiB.')
    try:
        decode(raw, code='reference_json_invalid')
    except ValueError:
        fail(422, 'REFERENCE_JSON_INVALID', 'Use strict bounded UTF-8 JSON with unique keys and finite numbers.')


class Intent(Strict):
    key: str = Field(min_length=8, max_length=128)

    @field_validator('key')
    @classmethod
    def visible_key(cls, value):
        if any(ord(c) < 32 or ord(c) == 127 for c in value):
            raise ValueError('Use a visible intent key.')
        return value


def prior_intent(db, user, key):
    return db.scalar(select(DurableRun).where(DurableRun.org_id == user.org_id,
        DurableRun.env == runtime_environment(db, user.org_id), DurableRun.author_id == user.id,
        DurableRun.idem_key == key))


def cancellation(db, user, key):
    return record(db, user.org_id, runtime_environment(db, user.org_id), CANCEL, canonical([user.id, key]))


def matching_intent(run, evidence_id, body):
    from .proposal_evidence import origin_current
    source = run.definition.get('handoff_source', {})
    steps = run.definition.get('steps', [])
    action = steps[2] if len(steps) == 4 else {}
    request = action.get('request', {})
    return (digest(canonical(run.definition)) == run.payload_hash == run.request_digest and
            origin_current(run) and source.get('reference', {}).get('evidence_id') == evidence_id and
            source.get('review_digest') == body.preview_digest and source.get('note_sha256') == digest(body.note) and
            run.agent_id == body.agent_id and action.get('tool_id') == body.tool_id and
            request.get('arguments') == body.arguments.model_dump())


def register_reference_handoff(app, factory, settings, human):
    def actor(request, db, write=False, permission=None):
        enabled(settings)
        return human(request, db, write, permission)

    @app.put(BASE + '/entitlements/{user_id}', dependencies=[Depends(strict_json)])
    def grant(user_id: str, body: GrantInput, request: Request):
        with factory.begin() as db:
            user = actor(request, db, True, 'policy')
            environment = runtime_environment(db, user.org_id)
            target = db.get(User, user_id)
            if not target or target.org_id != user.org_id or not target.active:
                fail(404, 'REFERENCE_SUBJECT_NOT_FOUND', 'Select an active workspace member.')
            row = record(db, user.org_id, environment, ENTITLEMENT, user_id)
            version = row.result['version'] if row else 0
            if version != body.expected_version:
                fail(409, 'STALE_VERSION', 'Refresh the reference application entitlement before changing it.')
            if not row:
                count = db.scalar(select(func.count()).select_from(WorkbenchRun).where(
                    WorkbenchRun.org_id == user.org_id, WorkbenchRun.env == environment, WorkbenchRun.kind == ENTITLEMENT))
                if count >= 200:
                    fail(429, 'REFERENCE_ENTITLEMENT_CAPACITY', 'This bounded environment supports 200 reference application grants.')
                row = WorkbenchRun(id=record_id(user.org_id, environment, ENTITLEMENT, user_id),
                    org_id=user.org_id, env=environment, author_id=user.id, kind=ENTITLEMENT,
                    status='completed', duration_ms=0, result={})
                db.add(row)
            row.result = {'user_id': user_id, 'producer': body.producer, 'consumer': body.consumer, 'version': version + 1}
            db.flush()
            audit(db, user.org_id, user.id, 'reference_evidence.entitlement_changed', detail={
                'subject_id': user_id, 'version': version + 1, 'producer': body.producer, 'consumer': body.consumer, 'note': body.note})
            return row.result

    @app.get(BASE + '/entitlements')
    def grants(request: Request):
        with factory() as db:
            user = actor(request, db, False, 'policy')
            return {'items': [row.result for row in db.scalars(select(WorkbenchRun).where(
                WorkbenchRun.org_id == user.org_id, WorkbenchRun.env == runtime_environment(db, user.org_id),
                WorkbenchRun.kind == ENTITLEMENT)).all()], 'boundary': BOUNDARY}

    @app.get(BASE + '/published')
    def published(request: Request):
        with factory() as db:
            user = actor(request, db)
            environment = runtime_environment(db, user.org_id)
            producer = entitled(db, user, user.org_id, environment, 'producer')
            rows = db.scalars(select(WorkbenchRun).where(WorkbenchRun.org_id == user.org_id,
                WorkbenchRun.env == environment, WorkbenchRun.kind == STATE,
                WorkbenchRun.author_id == user.id).order_by(WorkbenchRun.created.desc(), WorkbenchRun.id).limit(100)).all()
            return {'items': [{**view(row), 'producer_id': user.id,
                'subject_ids': row.result['subject_ids'],
                'can_withdraw': producer and row.result['event_type'] == 'evidence.reviewed' and row.result['revision'] < 20}
                for row in rows], 'boundary': 'Own historical reference metadata only; no source text, renewed document access or effect approval.'}

    @app.post(BASE + '/events', dependencies=[Depends(strict_json)])
    def submit(body: Message, request: Request):
        with factory.begin() as db:
            user = actor(request, db, True)
            return receive(db, user, body)

    @app.get(BASE)
    def listing(request: Request):
        with factory() as db:
            user = actor(request, db)
            environment = runtime_environment(db, user.org_id)
            if not entitled(db, user, user.org_id, environment, 'consumer'):
                fail(403, 'REFERENCE_CONSUMER_REQUIRED', 'An explicit reference consumer grant is required.')
            rows = db.scalars(select(WorkbenchRun).where(WorkbenchRun.org_id == user.org_id,
                WorkbenchRun.env == environment, WorkbenchRun.kind == STATE).order_by(WorkbenchRun.created, WorkbenchRun.id)).all()
            return {'items': [consumer_view(db, user, row) for row in rows if user.id in row.result['subject_ids']], 'boundary': BOUNDARY}

    @app.post(BASE + '/cancel-pending', dependencies=[Depends(strict_json)])
    def cancel_pending(body: Intent, request: Request):
        from .durable import serialize
        with factory.begin() as db:
            user = actor(request, db, True, 'operate')
            existing = prior_intent(db, user, body.key)
            if existing:
                if 'handoff_source' not in existing.definition:
                    fail(409, 'REFERENCE_INTENT_CONFLICT', 'This key belongs to a different recorded operation.')
                return {'id': existing.id, 'status': existing.status, 'run': serialize(db, existing)}
            row = cancellation(db, user, body.key)
            if row is None:
                environment = runtime_environment(db, user.org_id)
                count = db.scalar(select(func.count()).select_from(WorkbenchRun).where(
                    WorkbenchRun.org_id == user.org_id, WorkbenchRun.env == environment, WorkbenchRun.kind == CANCEL))
                if count >= 250:
                    fail(429, 'REFERENCE_CANCEL_CAPACITY', 'This reference environment has reached its 250 pending-intent receipt limit.')
                row = WorkbenchRun(id=record_id(user.org_id, environment, CANCEL, canonical([user.id, body.key])),
                    org_id=user.org_id, env=environment, author_id=user.id, kind=CANCEL,
                    status='completed', duration_ms=0, result={'status': 'cancelled'})
                db.add(row); db.flush()
                audit(db, user.org_id, user.id, 'reference_evidence.intent_cancelled', detail={'receipt_id': row.id})
            return {'id': row.id, 'status': 'cancelled', 'run': None}

    @app.get(BASE + '/{evidence_id}')
    def inspect(evidence_id: str, request: Request):
        with factory() as db:
            user = actor(request, db)
            environment = runtime_environment(db, user.org_id)
            row = record(db, user.org_id, environment, STATE, evidence_id)
            if not row:
                fail(404, 'REFERENCE_EVIDENCE_NOT_FOUND', 'Evidence is unavailable in your application scope.')
            require_consumer(db, user, user.org_id, environment, row)
            return consumer_view(db, user, row)

    @app.post(BASE + '/{evidence_id}/proposal/preview', dependencies=[Depends(strict_json)])
    def preview(evidence_id: str, body: Proposal, request: Request):
        with factory.begin() as db:
            user = actor(request, db, True, 'operate')
            workflow, binding, fingerprint = proposal(db, settings, user, evidence_id, body)
            return {'workflow': workflow.model_dump(), 'proposal_evidence': binding,
                    'preview_digest': fingerprint, 'boundary': BOUNDARY}

    @app.post(BASE + '/{evidence_id}/proposal/queue', status_code=201, dependencies=[Depends(strict_json)])
    def queue(evidence_id: str, body: Queue, request: Request,
              idempotency_key: str = Header(default='', alias='Idempotency-Key')):
        from .durable import create_run, serialize, event
        with factory.begin() as db:
            user = actor(request, db, True, 'operate')
            if not 8 <= len(idempotency_key) <= 128 or any(ord(c) < 32 or ord(c) == 127 for c in idempotency_key):
                fail(422, 'IDEMPOTENCY_KEY_REQUIRED', 'Use a visible 8–128 character intent key.')
            existing = prior_intent(db, user, idempotency_key)
            if existing:
                if not matching_intent(existing, evidence_id, body):
                    fail(409, 'REFERENCE_INTENT_CONFLICT', 'This key belongs to a different immutable request. Recover its original outcome.')
                return serialize(db, existing)
            if cancellation(db, user, idempotency_key):
                fail(409, 'REFERENCE_INTENT_CANCELLED', 'This pending key was cancelled and cannot create a workflow.')
            workflow, binding, fingerprint = proposal(db, settings, user, evidence_id, body)
            if body.preview_digest != fingerprint:
                fail(409, 'REFERENCE_EVIDENCE_CHANGED', 'The reviewed evidence or execution context changed. Preview again.')
            run = create_run(db, settings, user, workflow, idempotency_key,
                proposal_evidence=binding, handoff_source={'reference': binding['handoff'],
                    'review_digest': fingerprint, 'note_sha256': digest(body.note)})
            # Shared organization admission makes this audit receipt idempotent.
            if not db.scalar(select(Audit.id).where(Audit.org_id == user.org_id, Audit.env == run.env,
                    Audit.event == 'agent_run.reference_evidence_reviewed',
                    Audit.detail['run_id'].as_string() == run.id)):
                event(db, run, user.id, 'reference_evidence_reviewed', {'evidence_id': evidence_id,
                    'revision': binding['handoff']['revision'], 'preview_digest': fingerprint, 'note': body.note})
            return serialize(db, run)
