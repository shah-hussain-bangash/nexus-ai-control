import copy
import pytest
from sqlalchemy import select, update, func
from conftest import auth, approve
from test_durable import body, advance, control
from nexus import durable
from nexus.app import create_app
from nexus.db import DurableRun, DurableStep, Action, Agent, User, now


@pytest.fixture
def clock(monkeypatch):
    value = [int(now())]
    monkeypatch.setattr(durable, 'now', lambda: value[0])
    return value


def submit(ctx, delay=60, position=0, key='timed-checkpoint-0001', **kwargs):
    request = body(ctx, **kwargs)
    if position == 0:
        request['steps'][0]['delay_seconds'] = delay
    else:
        request['steps'].insert(position, {'kind': 'checkpoint', 'label': 'Wait before purchase',
                                          'delay_seconds': delay})
    headers, _ = auth(ctx)
    headers['Idempotency-Key'] = key
    return ctx['client'].post('/v1/agent-runs', headers=headers, json=request), request, headers


def detail(ctx, run):
    return ctx['client'].get('/v1/agent-runs/' + run['id']).json()


def wake(ctx, run, factory=None):
    factory = factory or ctx['db']
    with factory.begin() as db:
        db.execute(update(DurableRun).where(DurableRun.id == run['id']).values(next_poll=0))
    return durable.run_flow_once(factory, ctx['settings'])


def test_checkpoint_deadline_survives_new_app_and_cannot_complete_early(ctx, clock):
    response, _, _ = submit(ctx, review=False, purchase=False)
    assert response.status_code == 201, response.text
    run = response.json()
    assert wake(ctx, run)
    waiting = detail(ctx, run)
    deadline = clock[0] + 60
    assert waiting['cursor'] == 0 and waiting['next_checkpoint_at'] == deadline
    assert waiting['steps'][0]['status'] == 'pending'
    restarted = create_app(ctx['settings'])
    try:
        assert wake(ctx, run, restarted.state.factory)
        assert detail(ctx, run)['cursor'] == 0
        clock[0] = deadline
        assert durable.run_flow_once(restarted.state.factory, ctx['settings'])
        completed = detail(ctx, run)
        assert completed['cursor'] == 1 and completed['steps'][0]['status'] == 'completed'
        assert completed['steps'][0]['result']['resume_at'] == deadline
        assert completed['next_checkpoint_at'] is None
    finally:
        restarted.state.engine.dispose()
    assert ctx['connector'].count() == 0


def test_early_polls_keep_deadline_and_review_version(ctx, clock):
    response, _, _ = submit(ctx, review=False, purchase=False)
    run = response.json()
    assert wake(ctx, run)
    waiting = detail(ctx, run)
    for _ in range(3):
        assert wake(ctx, run)
        row = detail(ctx, run)
        assert row['cursor'] == 0 and row['version'] == waiting['version']
        assert row['next_checkpoint_at'] == waiting['next_checkpoint_at']
        assert row['steps'][0]['result'] == waiting['steps'][0]['result']
    assert ctx['connector'].count() == 0


def test_pause_resume_cancel_preserves_deadline_and_prevents_later_effect(ctx, clock):
    response, _, _ = submit(ctx, review=False, purchase=False)
    run = response.json()
    assert wake(ctx, run)
    waiting = detail(ctx, run)
    paused = control(ctx, waiting, 'pause')
    assert paused.status_code == 200
    clock[0] += 10
    resumed = control(ctx, paused.json(), 'resume')
    assert resumed.status_code == 200
    assert wake(ctx, run)
    row = detail(ctx, run)
    assert row['next_checkpoint_at'] == waiting['next_checkpoint_at']
    assert control(ctx, row, 'cancel').json()['status'] == 'cancelled'
    clock[0] += 120
    assert not durable.run_flow_once(ctx['db'], ctx['settings'])
    assert ctx['connector'].count() == 0


def test_expired_claim_recovery_keeps_wait_anchor(ctx, clock):
    response, _, _ = submit(ctx, review=False, purchase=False)
    run = response.json()
    assert wake(ctx, run)
    waiting = detail(ctx, run)
    with ctx['db'].begin() as db:
        row = db.get(DurableRun, run['id'])
        row.status = 'processing'
        row.lease_token = 'expired-wait-worker'
        row.lease_until = clock[0] - 1
    durable.run_flow_once(ctx['db'], ctx['settings'])
    assert wake(ctx, run)
    recovered = detail(ctx, run)
    assert recovered['recoveries'] == 1
    assert recovered['steps'][0]['result'] == waiting['steps'][0]['result']
    assert recovered['cursor'] == 0 and ctx['connector'].count() == 0


def test_middle_checkpoint_waits_then_preserves_purchase_approval(ctx, clock):
    response, _, _ = submit(ctx, delay=30, position=2, review=False)
    assert response.status_code == 201, response.text
    run = advance(ctx, response.json()['id'])
    assert run['cursor'] == 2 and run['next_checkpoint_at'] == clock[0] + 30
    assert ctx['connector'].count() == 1
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(Action)) == 1
    clock[0] += 30
    run = advance(ctx, run['id'])
    assert run['status'] == 'waiting_action' and ctx['connector'].count() == 1
    assert approve(ctx).status_code == 200
    assert advance(ctx, run['id'])['status'] == 'succeeded'
    assert ctx['connector'].count() == 2


@pytest.mark.parametrize('value', [0, -1, 3601, True, '60', 1.5])
def test_delay_requires_a_bounded_strict_integer(ctx, clock, value):
    response, _, _ = submit(ctx, delay=value)
    assert response.status_code == 422
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(DurableRun)) == 0
    assert ctx['connector'].count() == 0


@pytest.mark.parametrize('kind', ['governed_action', 'approval', 'output'])
def test_delay_is_rejected_on_noncheckpoint_steps(ctx, clock, kind):
    request = body(ctx)
    next(step for step in request['steps'] if step['kind'] == kind)['delay_seconds'] = 30
    headers, _ = auth(ctx)
    headers['Idempotency-Key'] = 'invalid-timed-step-001'
    assert ctx['client'].post('/v1/agent-runs', headers=headers, json=request).status_code == 422
    assert ctx['connector'].count() == 0


def test_inconsistent_persisted_deadline_fails_without_dispatch(ctx, clock):
    response, _, _ = submit(ctx, review=False, purchase=False)
    run = response.json()
    assert wake(ctx, run)
    with ctx['db'].begin() as db:
        step = db.scalar(select(DurableStep).where(DurableStep.run_id == run['id'],
                                                  DurableStep.position == 0))
        step.result = {'wait_started_at': clock[0], 'resume_at': clock[0] + 1}
    assert wake(ctx, run)
    row = detail(ctx, run)
    assert row['status'] == 'failed' and row['error'] == 'CHECKPOINT_WAIT_INCONSISTENT'
    assert ctx['connector'].count() == 0


def test_legacy_definition_and_null_delay_keep_idempotency(ctx, clock):
    request = body(ctx, review=False, purchase=False)
    headers, _ = auth(ctx)
    headers['Idempotency-Key'] = 'legacy-timed-null-001'
    first = ctx['client'].post('/v1/agent-runs', headers=headers, json=request)
    assert first.status_code == 201
    assert all('delay_seconds' not in step for step in first.json()['definition']['steps'])
    with_null = copy.deepcopy(request)
    with_null['steps'][0]['delay_seconds'] = None
    replay = ctx['client'].post('/v1/agent-runs', headers=headers, json=with_null)
    assert replay.json()['id'] == first.json()['id']
    with_null['steps'][0]['delay_seconds'] = 30
    assert ctx['client'].post('/v1/agent-runs', headers=headers, json=with_null).status_code == 409


@pytest.mark.parametrize('change', ['author', 'agent'])
def test_authority_is_rechecked_when_wait_finishes(ctx, clock, change):
    response, _, _ = submit(ctx, review=False, purchase=False)
    run = response.json()
    assert wake(ctx, run)
    with ctx['db'].begin() as db:
        if change == 'author':
            db.get(User, run['author_id']).role = 'auditor'
        else:
            db.get(Agent, run['agent_id']).generation += 1
    clock[0] += 60
    assert durable.run_flow_once(ctx['db'], ctx['settings'])
    row = detail(ctx, run)
    assert row['status'] == 'failed'
    assert row['error'] == ('REQUESTER_REVOKED' if change == 'author' else 'AGENT_CHANGED')
    assert ctx['connector'].count() == 0


def test_one_hour_delay_boundary(ctx, clock):
    response, _, _ = submit(ctx, delay=3600, review=False, purchase=False)
    assert response.status_code == 201
    run = response.json()
    assert wake(ctx, run)
    assert detail(ctx, run)['next_checkpoint_at'] == clock[0] + 3600


def test_reviewed_retry_after_revocation_preserves_original_wait_anchor(ctx, clock):
    response, _, _ = submit(ctx, review=False, purchase=False)
    run = response.json()
    assert wake(ctx, run)
    waiting = detail(ctx, run)
    with ctx['db'].begin() as db:
        db.get(User, run['author_id']).role = 'auditor'
    clock[0] += 30
    assert wake(ctx, run)
    failed = detail(ctx, run)
    assert failed['status'] == 'failed'
    assert failed['steps'][0]['result'] == waiting['steps'][0]['result']
    with ctx['db'].begin() as db:
        db.get(User, run['author_id']).role = 'owner'
    clock[0] += 60
    retried = control(ctx, failed, 'retry')
    assert retried.status_code == 200
    assert wake(ctx, run)
    completed = detail(ctx, run)
    assert completed['cursor'] == 1
    assert completed['steps'][0]['result']['resume_at'] == waiting['next_checkpoint_at']
    assert ctx['connector'].count() == 0
