"""Synthetic saved answers only: no provider, customer or background process."""
import copy
import json
import pytest
from sqlalchemy import select, func
from conftest import auth
from test_durable import body, advance
from test_inference_retention import call
from nexus.db import InferenceCall, DurableRun, Action, Agent, Tool, Grant, Policy, Audit, User

BASE = '/v1/agent-plan-proposals'


def source(ctx, *, purchase=True, review=True):
    workflow = body(ctx, purchase=purchase, review=review)
    agent = workflow.pop('agent_id')
    id = call(ctx, marker=json.dumps(workflow))
    h, _ = auth(ctx)
    return h, {'call_id': id, 'agent_id': agent}, workflow


def preview(ctx, h, source):
    return ctx['client'].post(BASE+'/preview', headers=h, json=source)


def queue(ctx, h, source, receipt, **updates):
    return ctx['client'].post(BASE+'/queue', headers={**h, 'Idempotency-Key': 'reviewed-plan-0001'},
        json={**source, 'preview_digest': receipt['preview_digest'],
              'confirmation': 'QUEUE REVIEWED PROPOSAL', **updates})


def test_preview_is_read_only_and_queue_is_recoverable_with_independent_gate(ctx):
    h, request, _ = source(ctx)
    result = preview(ctx, h, request)
    assert result.status_code == 200, result.text
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(DurableRun)) == 0
        assert db.scalar(select(func.count()).select_from(Action)) == 0
    assert ctx['connector'].count() == 0
    receipt = result.json()
    assert queue(ctx,h,request,receipt,confirmation='yes').status_code == 409
    run = queue(ctx,h,request,receipt)
    assert run.status_code == 201, run.text
    id = run.json()['id']
    assert queue(ctx,h,request,receipt).json()['id'] == id
    assert ctx['connector'].count() == 0
    assert ctx['client'].post('/v1/agent-runs/recover',headers=h,json={'key':'reviewed-plan-0001'}).json()['id'] == id
    current = advance(ctx,id)
    assert current['status'] == 'waiting_review'
    assert ctx['connector'].count() == 1  # Supplier lookup only; purchase has not dispatched.
    denied = ctx['client'].post('/v1/agent-runs/'+id+'/decision',headers=h,
        json={'expected_version':current['version'],'decision':'approve','note':'Attempt to self approve proposal.'})
    assert denied.status_code == 403
    with ctx['db']() as db:
        details = db.scalars(select(Audit.detail).where(Audit.event == 'agent_run.proposal_reviewed')).all()
        assert len(details) == 1 and 'Durable synthetic procurement' not in str(details)


@pytest.mark.parametrize('mutation', ['no_approval','arbitrary_tool','bad_arguments','mismatch','fault',
    'schedule','markdown','duplicate','too_large','bad_shape'])
def test_untrusted_answers_fail_closed_without_echoing_contents(ctx, mutation):
    h, request, workflow = source(ctx)
    action = next(s for s in workflow['steps'] if s['kind']=='governed_action')
    if mutation == 'no_approval': workflow['steps'] = [s for s in workflow['steps'] if s['kind']!='approval']
    if mutation == 'arbitrary_tool': action['request']['action'] = 'shell:execute'
    if mutation == 'bad_arguments': action['request']['arguments']['script'] = 'PRIVATE-UNTRUSTED'
    if mutation == 'mismatch': action['request']['resource'] = 'purchase_requests'
    if mutation == 'fault': action['request']['simulation'] = 'fail_before_commit'
    if mutation == 'schedule': workflow['start_at'] = 1234567890
    if mutation == 'bad_shape': workflow['steps'] = 'PRIVATE-UNTRUSTED'
    answer = json.dumps(workflow)
    if mutation == 'markdown': answer = '```json\n'+answer+'\n```'
    if mutation == 'duplicate': answer = '{"name":"PRIVATE-UNTRUSTED","name":"again","steps":[]}'
    if mutation == 'too_large': answer = 'PRIVATE-UNTRUSTED'*3000
    with ctx['db'].begin() as db: db.get(InferenceCall,request['call_id']).result = {'answer':answer}
    result = preview(ctx,h,request)
    assert result.status_code in (409,422), result.text
    assert 'PRIVATE-UNTRUSTED' not in result.text
    with ctx['db']() as db: assert db.scalar(select(func.count()).select_from(DurableRun)) == 0


@pytest.mark.parametrize('dependency', ['answer','agent','tool','grant','policy'])
def test_queue_rechecks_preview_dependencies(ctx, dependency):
    h, request, workflow = source(ctx)
    receipt = preview(ctx,h,request).json()
    with ctx['db'].begin() as db:
        if dependency == 'answer':
            changed = copy.deepcopy(workflow); changed['name'] = 'Changed after review'
            db.get(InferenceCall,request['call_id']).result = {'answer':json.dumps(changed)}
        if dependency == 'agent': db.get(Agent,request['agent_id']).generation += 1
        tool_id = next(s['tool_id'] for s in workflow['steps'] if s['kind']=='governed_action')
        if dependency == 'tool': db.get(Tool,tool_id).status = 'revoked'
        if dependency == 'grant': db.delete(db.scalar(select(Grant).where(Grant.agent_id==request['agent_id'],Grant.tool_id==tool_id)))
        if dependency == 'policy': db.scalar(select(Policy).where(Policy.org_id=='northstar',Policy.active==1)).threshold = '1.00'
    result = queue(ctx,h,request,receipt)
    assert result.status_code == 409, result.text
    with ctx['db']() as db: assert db.scalar(select(func.count()).select_from(DurableRun)) == 0


@pytest.mark.parametrize('state', ['pending','reconciled','removed','withheld'])
def test_unavailable_source_cannot_be_queued_after_preview(ctx,state):
    h, request, _ = source(ctx)
    receipt = preview(ctx,h,request).json()
    with ctx['db'].begin() as db:
        row = db.get(InferenceCall,request['call_id'])
        if state in ('pending','reconciled'): row.status = state
        if state == 'removed': row.result = {**row.result,'answer_retention':{'removed':True}}
        if state == 'withheld': row.result = {**row.result,'evidence_source':'document_library','citations':[]}
    assert queue(ctx,h,request,receipt).status_code == 409


def test_own_source_role_csrf_and_environment_boundaries(ctx):
    h, request, _ = source(ctx,purchase=False)
    assert ctx['client'].post(BASE+'/preview',json=request).status_code == 403
    with ctx['db'].begin() as db:
        db.scalar(select(User).where(User.org_id=='northstar',User.role=='approver')).role = 'engineer'
    other, _ = auth(ctx,'engineer')
    assert preview(ctx,other,request).status_code == 404
    auditor, _ = auth(ctx,'auditor')
    assert preview(ctx,auditor,request).status_code == 403
    owner, _ = auth(ctx)
    with ctx['db'].begin() as db: db.get(InferenceCall,request['call_id']).env = 'development'
    assert preview(ctx,owner,request).status_code == 404


def test_every_purchase_requires_its_own_preceding_approval(ctx):
    h, request, workflow = source(ctx)
    buy = copy.deepcopy(next(s for s in workflow['steps'] if s.get('request',{}).get('action')=='purchase:create'))
    workflow['steps'].insert(-1,buy)
    with ctx['db'].begin() as db: db.get(InferenceCall,request['call_id']).result = {'answer':json.dumps(workflow)}
    assert preview(ctx,h,request).status_code == 422


def test_small_purchase_also_stops_for_independent_workflow_review(ctx):
    h, request, workflow = source(ctx)
    purchase = next(s for s in workflow['steps'] if s.get('request',{}).get('action')=='purchase:create')
    purchase['request']['arguments']['amount'] = '1.00'
    with ctx['db'].begin() as db: db.get(InferenceCall,request['call_id']).result = {'answer':json.dumps(workflow)}
    receipt = preview(ctx,h,request).json()
    run = queue(ctx,h,request,receipt).json()
    current = advance(ctx,run['id'])
    assert current['status'] == 'waiting_review' and ctx['connector'].count() == 1
    reviewer, _ = auth(ctx,'approver')
    assert ctx['client'].post('/v1/agent-runs/'+run['id']+'/decision',headers=reviewer,
        json={'expected_version':current['version'],'decision':'approve','note':'Independently reviewed small purchase.'}).status_code == 200
    auth(ctx)
    assert advance(ctx,run['id'])['status'] == 'succeeded'
    assert ctx['connector'].count() == 2


@pytest.mark.parametrize('metadata', [
    {'response_state':'truncated'}, {'response_state':'refused'},
    {'response_state':'filtered'}, {'finish_reason':'length'},
    {'finish_reason':'content_filter'},
])
def test_non_answer_completion_cannot_become_workflow(ctx, metadata):
    h, request, _ = source(ctx)
    receipt = preview(ctx,h,request).json()
    with ctx['db'].begin() as db:
        row = db.get(InferenceCall,request['call_id'])
        row.result = {**row.result, **metadata}
    assert preview(ctx,h,request).status_code == 409
    assert queue(ctx,h,request,receipt).status_code == 409
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(DurableRun)) == 0
    assert ctx['connector'].count() == 0
