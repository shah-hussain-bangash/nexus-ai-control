"""Saved model output is untrusted input, never an execution instruction."""
import json
from fastapi import Request, Header
from pydantic import Field, ValidationError
from sqlalchemy import select, update
from .schemas import Strict, PurchaseArguments, SupplierArguments
from .db import InferenceCall, Agent, Tool, Grant, Policy, Organization, DurableRun, Audit
from .durable import StepInput, RunInput, create_run, serialize, event
from .inference_evidence import visible_call
from .proposal_evidence import capture
from .runtime_context import runtime_environment
from .service import scoped, canonical
from .security import fail, digest
from .business_connector import connector_identity

BASE = '/v1/agent-plan-proposals'
BOUNDARY = ('Saved model output is an untrusted proposal. Preview performs no inference or business action. '
            'Queuing requires human confirmation; each purchase stops for independent workflow approval. '
            'Current worker permissions and business policy still apply. No autonomous planning loop is provided.')


class Proposal(Strict):
    name: str = Field(min_length=2, max_length=120)
    steps: list[StepInput] = Field(min_length=2, max_length=12)


class Source(Strict):
    call_id: str = Field(min_length=1, max_length=64)
    agent_id: str = Field(min_length=1, max_length=64)


class Queue(Source):
    preview_digest: str = Field(pattern=r'^[a-f0-9]{64}$')
    confirmation: str = Field(max_length=100)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON key')
        result[key] = value
    return result


def inspect(db, settings, user, source):
    # Use the same organization mutex as agent/policy/grant writes and run admission.
    db.execute(update(Organization).where(Organization.id == user.org_id).values(name=Organization.name))
    environment = runtime_environment(db, user.org_id)
    row = scoped(db, InferenceCall, source.call_id, user.org_id)
    if row.author_id != user.id:
        fail(404, 'PROPOSAL_SOURCE_NOT_FOUND', 'Choose your own saved inference call.')
    saved = visible_call(db, row, user).get('result', {})
    answer = saved.get('answer') if type(saved) is dict else None
    if (row.status != 'completed' or type(answer) is not str or saved.get('withheld') or
            saved.get('response_state', 'answer') != 'answer' or
            saved.get('finish_reason') in ('length', 'content_filter') or
            not 2 <= len(answer) <= 32768):
        fail(409, 'PROPOSAL_SOURCE_UNAVAILABLE', 'A visible completed answer of at most 32 KiB is required.')
    try:
        if len(answer.encode('utf-8')) > 32768:
            raise ValueError('Answer too large')
        proposal = Proposal.model_validate(json.loads(answer, object_pairs_hook=unique_object))
        body = RunInput(agent_id=source.agent_id, **proposal.model_dump())
        for position, step in enumerate(body.steps):
            if step.kind != 'governed_action':
                continue
            request = step.request
            if request.simulation != 'normal':
                raise ValueError('Fault injection is not a proposal capability')
            purchase = request.action == 'purchase:create'
            if request.resource != ('purchase_requests' if purchase else 'suppliers'):
                raise ValueError('Action/resource mismatch')
            arguments = (PurchaseArguments if purchase else SupplierArguments).model_validate(request.arguments)
            request.arguments = arguments.model_dump()
            if purchase and (position == 0 or body.steps[position-1].kind != 'approval'):
                raise ValueError('Each purchase needs its own preceding independent approval')
    except (ValueError, TypeError, RecursionError, ValidationError):
        # Do not reflect provider content or validation excerpts into error/audit logs.
        fail(422, 'PROPOSAL_FORMAT', 'Use strict workflow JSON with 2–12 supported steps, valid business arguments and an approval immediately before every purchase. No Markdown, scheduling or fault modes.')
    agent = scoped(db, Agent, source.agent_id, user.org_id)
    if agent.status != 'active':
        fail(409, 'PROPOSAL_AGENT_INACTIVE', 'Choose an active agent.')
    tools = []
    for step in body.steps:
        if step.kind != 'governed_action':
            continue
        tool = scoped(db, Tool, step.tool_id, user.org_id)
        expected_kind = 'purchase' if step.request.action == 'purchase:create' else 'supplier'
        grant = db.scalar(select(Grant).where(Grant.org_id == user.org_id, Grant.env == environment,
            Grant.agent_id == agent.id, Grant.tool_id == tool.id, Grant.scope == step.request.action))
        if tool.kind != expected_kind or tool.status != 'validated' or tool.version != step.request.tool_version or not grant:
            fail(409, 'PROPOSAL_TOOL_UNAVAILABLE', 'Every proposed action needs a currently validated versioned tool and agent grant.')
        tools.append({'id': tool.id, 'version': tool.version, 'grant_id': grant.id})
    policies = db.scalars(select(Policy).where(Policy.org_id == user.org_id, Policy.env == environment,
        Policy.active == 1).order_by(Policy.id)).all()
    evidence = capture(db, user, saved)
    pin = {'proposal_evidence': evidence, 'call_id': row.id, 'answer_digest': digest(answer), 'org_id': user.org_id,
        'environment': environment, 'author_id': user.id, 'agent_generation': agent.generation,
        'workflow': body.model_dump(), 'tools': tools, 'destination': connector_identity(settings),
        'policies': [{'id': p.id, 'version': p.version, 'threshold': p.threshold, 'maximum': p.maximum} for p in policies]}
    return body, {'call_id': row.id, 'agent_generation': agent.generation, 'workflow': body.model_dump(),
        'preview_digest': digest(canonical(pin)), 'proposal_evidence': evidence, 'boundary': BOUNDARY}


def register_plan_proposals(app, factory, settings, human):
    @app.post(BASE+'/preview')
    def preview(request: Request, body: Source):
        with factory.begin() as db:
            user = human(request, db, True, 'operate')
            _, result = inspect(db, settings, user, body)
            return result

    @app.post(BASE+'/queue', status_code=201)
    def queue(request: Request, body: Queue, idempotency_key: str = Header(default='', alias='Idempotency-Key')):
        with factory.begin() as db:
            user = human(request, db, True, 'operate')
            workflow, result = inspect(db, settings, user, body)
            if body.confirmation != 'QUEUE REVIEWED PROPOSAL':
                fail(409, 'PROPOSAL_CONFIRMATION', 'Type QUEUE REVIEWED PROPOSAL after reviewing every step.')
            if body.preview_digest != result['preview_digest']:
                fail(409, 'PROPOSAL_CHANGED', 'The answer, agent, grants, tools, policy or destination changed. Preview again.')
            origin = {'call_id': body.call_id, 'preview_digest': body.preview_digest}
            existing = db.scalar(select(DurableRun).where(DurableRun.org_id == user.org_id,
                DurableRun.env == runtime_environment(db, user.org_id), DurableRun.author_id == user.id,
                DurableRun.idem_key == idempotency_key))
            binding = origin
            if existing:
                if 'proposal_source' in existing.definition:
                    matched = existing.definition['proposal_source'] == origin
                else:
                    # Legacy proposal runs predate immutable provenance. Only
                    # their one original scoped review event can establish it.
                    reviews = db.scalars(select(Audit).where(Audit.org_id == user.org_id,
                        Audit.env == existing.env, Audit.event == 'agent_run.proposal_reviewed',
                        Audit.detail['run_id'].as_string() == existing.id).limit(2)).all()
                    matched = len(reviews) == 1 and all(reviews[0].detail.get(k) == v for k, v in origin.items())
                    binding = None
                if not matched:
                    fail(409, 'PROPOSAL_INTENT_CONFLICT', 'This key is not bound to this reviewed proposal. Recover the existing run using its original key; use a new key only for a separate intentional workflow.')
            run = create_run(db, settings, user, workflow, idempotency_key, proposal_source=binding, proposal_evidence=(existing.definition.get('proposal_evidence') if existing else result['proposal_evidence']))
            # No prompt, answer text, arguments or credentials are copied to the audit event.
            if not existing:
                event(db, run, user.id, 'proposal_reviewed', {'call_id': body.call_id, 'preview_digest': body.preview_digest})
            return serialize(db, run)
