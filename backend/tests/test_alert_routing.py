"""Disposable monitor-to-queue-to-mocked-receiver routing only."""
from concurrent.futures import ThreadPoolExecutor
import json
from types import SimpleNamespace
import pytest
from sqlalchemy import select, func, delete
from conftest import auth
from test_alert_notifications import receiver, configure as delivery_policy
from test_operational_alerts import save as alert_policy, call, operating_roles
from test_operational_monitor import configure as monitor_policy
from nexus import alert_routing as routes
from nexus import operational_monitor as monitor
from nexus import operational_alerts as alerts
from nexus import alert_notifications as notices
from nexus.db import WorkbenchRun, InferenceCall, User, SchemaVersion, CURRENT_SCHEMA
from nexus.alert_delivery_worker import arguments

BASE = '/v1/alert-routing'
NOTE = 'Reviewed synthetic automatic route.'


def configure(ctx, version=0, monitor_version=1, delivery_version=1, enabled=True, key='automatic-route-intent-0001', role='owner'):
    headers, _ = auth(ctx, role); headers['Idempotency-Key'] = key
    return ctx['client'].put(BASE, headers=headers, json={
        'expected_version':version, 'expected_monitor_version':monitor_version,
        'expected_delivery_version':delivery_version, 'enabled':enabled, 'note':NOTE})


@pytest.fixture
def configured(ctx, monkeypatch):
    clock = [1000000000]
    for module in (routes, monitor, alerts):
        monkeypatch.setattr(module, 'now', lambda:clock[0])
    sent = receiver(ctx, monkeypatch)
    assert alert_policy(ctx).status_code == 201
    assert monitor_policy(ctx).status_code == 201
    assert delivery_policy(ctx).status_code == 201
    assert configure(ctx).status_code == 201
    call(ctx, 'unknown', clock[0]-10)
    return clock, sent


def tick(ctx):
    return monitor.run_monitor_once(ctx['db'], ctx['settings'], 'northstar', 'staging')


def dispatch(ctx, env='staging'):
    return routes.run_delivery_once(ctx['db'], ctx['settings'], 'northstar', env,
        transport=getattr(ctx['app'].state, 'alert_notification_transport', None))


def records(ctx):
    with ctx['db']() as db:
        return db.scalars(select(WorkbenchRun).where(WorkbenchRun.kind==notices.NOTICE).order_by(WorkbenchRun.created,WorkbenchRun.id)).all()


def test_default_off_reads_and_idle_dispatch_do_not_create_work(ctx):
    auth(ctx)
    assert ctx['client'].get(BASE).json()['policy']['enabled'] is False
    assert ctx['client'].get(BASE+'/history').json()['items']==[]
    assert dispatch(ctx)=={'status':'idle','attempted':False}
    assert not records(ctx)


def test_monitor_only_queues_and_dispatch_claims_before_transport(ctx,configured):
    _, sent = configured
    assert tick(ctx)['status']=='firing' and not sent
    row=records(ctx)[0]
    assert row.status=='queued' and row.result['source']=='periodic_monitor'
    assert row.result['payload']['rules'][0]['value']==1
    assert dispatch(ctx)['status']=='accepted' and len(sent)==1
    assert dispatch(ctx)['status']=='idle' and len(sent)==1
    auth(ctx)
    history=ctx['client'].get('/v1/alert-notifications/history').json()['items']
    assert history[0]['source']=='periodic_monitor' and history[0]['status']=='accepted'
    assert 'DO NOT EXPORT' not in str(history)
    assert row.id not in str(ctx['client'].get('/v1/workbench').json()['runs'])


def test_unchanged_episode_does_not_repeat_but_clear_then_refire_queues_new_episode(ctx,configured):
    clock, sent=configured
    tick(ctx); dispatch(ctx)
    for _ in range(3):clock[0]+=60;tick(ctx)
    assert len(records(ctx))==1 and len(sent)==1
    with ctx['db'].begin() as db:db.scalar(select(InferenceCall)).status='completed'
    clock[0]+=60; assert tick(ctx)['status']=='clear'
    with ctx['db'].begin() as db:db.scalar(select(InferenceCall)).status='unknown'
    clock[0]+=60;tick(ctx)
    assert len(records(ctx))==2
    assert dispatch(ctx)['status']=='accepted' and len(sent)==2


@pytest.mark.parametrize('change',['disable','monitor','delivery','threshold','destination','owner','clear','stale','secret'])
def test_claim_rechecks_current_dependencies_and_cancels_without_http(ctx,configured,monkeypatch,change):
    clock,sent=configured
    tick(ctx)
    if change=='disable':assert configure(ctx,version=1,enabled=False,key='automatic-route-disable-0002').status_code==201
    elif change=='monitor':assert monitor_policy(ctx,version=1,key='monitor-policy-intent-0002').status_code==201
    elif change=='delivery':assert delivery_policy(ctx,version=1,key='notice-policy-intent-0002').status_code==201
    elif change=='threshold':assert alert_policy(ctx,version=1,key='alert-policy-intent-0002').status_code==201
    elif change=='destination':ctx['settings'].alert_webhook_url='https://alerts.synthetic.invalid/changed'
    elif change=='owner':
        _,owner=auth(ctx)
        with ctx['db'].begin() as db:db.get(User,owner).active=0
    elif change=='clear':
        with ctx['db'].begin() as db:db.scalar(select(InferenceCall)).status='completed'
        clock[0]+=60;tick(ctx)
    elif change=='stale':clock[0]+=121
    else:monkeypatch.delenv('NEXUS_ALERT_WEBHOOK_KEY')
    result=dispatch(ctx)
    assert result['status']=='cancelled' and not result['attempted'] and not sent
    assert dispatch(ctx)['status']=='idle'


def test_old_episode_cannot_send_after_clear_and_refire(ctx,configured):
    clock,sent=configured
    tick(ctx); old=records(ctx)[0].id
    with ctx['db'].begin() as db:db.scalar(select(InferenceCall)).status='completed'
    clock[0]+=60;tick(ctx)
    with ctx['db'].begin() as db:db.scalar(select(InferenceCall)).status='unknown'
    clock[0]+=60;tick(ctx)
    with ctx['db'].begin() as db:db.get(WorkbenchRun,old).created=0
    assert dispatch(ctx)['status']=='cancelled' and not sent
    assert dispatch(ctx)['status']=='accepted' and len(sent)==1


def test_unknown_and_interrupted_pending_are_not_retried(ctx,configured,monkeypatch):
    clock,sent=configured
    tick(ctx)
    def unknown(*args,**kwargs):raise RuntimeError('PRIVATE-TRANSPORT-ERROR')
    monkeypatch.setattr(routes,'deliver',unknown)
    result=dispatch(ctx)
    assert result['status']=='unknown' and result['attempted'] and not sent
    clock[0]+=60;tick(ctx)
    assert len(records(ctx))==1 and dispatch(ctx)['status']=='idle'
    with ctx['db'].begin() as db:db.get(WorkbenchRun,result['id']).status='pending'
    assert dispatch(ctx)['status']=='idle'


def test_queued_payload_is_immutable_while_later_observation_counts_change(ctx,configured):
    clock,sent=configured
    tick(ctx)
    call(ctx,'unknown',clock[0],key='second-unknown')
    clock[0]+=60;tick(ctx)
    assert records(ctx)[0].result['payload']['rules'][0]['value']==1
    assert dispatch(ctx)['status']=='accepted' and len(sent)==1


def test_concurrent_dispatchers_attempt_a_queued_intent_once(ctx,configured):
    _,sent=configured;tick(ctx)
    with ThreadPoolExecutor(max_workers=2) as pool:result=list(pool.map(lambda _:dispatch(ctx),range(2)))
    assert sorted(row['status'] for row in result)==['accepted','idle'] and len(sent)==1


def test_replay_recovery_and_new_review_do_not_activate_old_route(ctx,configured):
    clock,sent=configured
    first=configure(ctx).json()
    assert configure(ctx).json()['id']==first['id']
    assert configure(ctx,enabled=False).status_code==409
    tick(ctx)
    assert configure(ctx,version=1,enabled=False,key='automatic-route-intent-0002').status_code==201
    headers,_=auth(ctx)
    old=ctx['client'].post(BASE+'/recover',headers=headers,json={'key':'automatic-route-intent-0001'}).json()
    assert old['id']==first['id'] and old['status']=='superseded'
    assert ctx['client'].get(BASE).json()['policy']['enabled'] is False
    assert len(ctx['client'].get(BASE+'/history').json()['items'])==2
    assert dispatch(ctx)['status']=='cancelled' and not sent
    assert configure(ctx,version=2,key='automatic-route-intent-0003').status_code==201
    clock[0]+=60;tick(ctx)
    assert len(records(ctx))==2  # An explicit new review starts a new firing episode.


@pytest.mark.parametrize('role',['engineer','security','approver','auditor'])
def test_only_owner_configures_but_authenticated_members_can_read(ctx,configured,role):
    assert configure(ctx,role=role).status_code==403
    assert ctx['client'].get(BASE).status_code==200


def test_dependency_versions_csrf_and_scope_are_enforced(ctx,configured):
    assert configure(ctx,version=1,monitor_version=0,key='automatic-route-stale-dependency').json()['error']['code']=='ALERT_ROUTE_DEPENDENCY_CHANGED'
    headers,_=auth(ctx)
    body={'expected_version':1,'expected_monitor_version':1,'expected_delivery_version':1,'enabled':False,'note':NOTE}
    assert ctx['client'].put(BASE,json=body,headers={'Idempotency-Key':'automatic-route-without-csrf'}).status_code==403
    auth(ctx,org='other')
    assert ctx['client'].get(BASE).json()['policy']['version']==0
    assert ctx['client'].get(BASE+'/history').json()['items']==[]
    assert dispatch(ctx,env='development')['status']=='environment_unavailable'


def test_capacity_preserves_monitor_reading_and_reserves_policy_disable(ctx,configured):
    with ctx['db'].begin() as db:
        for _ in range(200):db.add(WorkbenchRun(org_id='northstar',env='staging',author_id='synthetic',kind=notices.NOTICE,status='unknown',duration_ms=0,result={}))
        for _ in range(198):db.add(WorkbenchRun(org_id='northstar',env='staging',author_id='synthetic',kind=routes.POLICY,status='superseded',duration_ms=0,result={}))
    assert tick(ctx)['status']=='firing'
    auth(ctx)
    assert ctx['client'].get(BASE).json()['last_routing']['reason']=='notification_history_capacity'
    assert len(records(ctx))==200
    assert configure(ctx,version=1,key='automatic-route-capacity-enable').status_code==429
    assert configure(ctx,version=1,enabled=False,key='automatic-route-capacity-disable').status_code==201


def test_dispatch_refuses_other_schema_without_migration(ctx,configured):
    tick(ctx)
    with ctx['db'].begin() as db:db.execute(delete(SchemaVersion).where(SchemaVersion.version>=CURRENT_SCHEMA))
    with pytest.raises(RuntimeError,match='current database schema'):dispatch(ctx)
    assert records(ctx)[0].status=='queued'


@pytest.mark.parametrize('kind',[routes.POLICY,monitor.STATE])
def test_conflicting_configuration_cancels_unclaimed_work_without_transport(ctx,configured,kind):
    _,sent=configured;tick(ctx)
    with ctx['db'].begin() as db:
        original=db.scalar(select(WorkbenchRun).where(WorkbenchRun.kind==kind,WorkbenchRun.status=='active')) if kind==routes.POLICY else db.scalar(select(WorkbenchRun).where(WorkbenchRun.kind==kind))
        db.add(WorkbenchRun(org_id='northstar',env='staging',author_id=original.author_id,kind=kind,status=original.status,duration_ms=0,result=dict(original.result)))
    result=dispatch(ctx)
    assert result['status']=='cancelled' and result['reason']=='configuration_inconsistent' and not sent


def test_old_event_expires_even_when_latest_monitor_observation_is_fresh(ctx,configured):
    clock,sent=configured;tick(ctx)
    for _ in range(15):clock[0]+=60;tick(ctx)
    clock[0]+=1
    result=dispatch(ctx)
    assert result['status']=='cancelled' and result['reason']=='observation_expired' and not sent
    assert len(records(ctx))==1


def test_worker_cli_requires_explicit_scope_and_mode():
    assert arguments(['--workspace','northstar','--environment','staging','--once']).once
    for argv in ([],['--workspace','northstar','--environment','staging'],['--workspace','northstar','--environment','../other','--once']):
        with pytest.raises(SystemExit):arguments(argv)


def test_worker_cli_unavailable_does_not_claim_no_external_attempt(ctx,monkeypatch,capsys):
    from nexus import alert_delivery_worker as worker
    disposed=[]
    monkeypatch.setattr(worker,'Settings',SimpleNamespace(from_env=lambda:SimpleNamespace(validate=lambda:None,database_url='disposable-only')))
    monkeypatch.setattr(worker,'database',lambda _:(SimpleNamespace(dispose=lambda:disposed.append(True)),ctx['db']))
    def unavailable(*args):raise RuntimeError('PRIVATE-WORKER-ERROR')
    monkeypatch.setattr(worker,'run_delivery_once',unavailable)
    assert worker.main(['--workspace','northstar','--environment','staging','--once'])==1
    output=capsys.readouterr().out
    assert 'PRIVATE-WORKER-ERROR' not in output and disposed==[True]
    assert json.loads(output)=={'status':'delivery_worker_unavailable','attempted':None}
