"""Disposable scoped monitor configuration and deterministic worker ticks."""
import json
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
from fastapi import HTTPException
import pytest
from sqlalchemy import select, func
from conftest import auth
from test_operational_alerts import save as alert_save, rule, call, operating_roles
from nexus import operational_monitor as monitor
from nexus import operational_alerts as alerts
from nexus.db import User, WorkbenchRun, InferenceCall
from nexus.runtime_context import bind_runtime_context
from nexus.operational_monitor_worker import arguments

BASE = '/v1/operational-monitor'
NOTE = 'Reviewed disposable periodic monitor configuration.'


def configure(ctx, version=0, alert_version=1, enabled=True, interval=60, key='monitor-policy-intent-0001', role='owner'):
    headers, _ = auth(ctx, role)
    headers['Idempotency-Key'] = key
    return ctx['client'].put(BASE, headers=headers, json={
        'expected_version': version, 'expected_alert_policy_version': alert_version,
        'enabled': enabled, 'interval_seconds': interval, 'note': NOTE})


def tick(ctx, environment='staging'):
    return monitor.run_monitor_once(ctx['db'], ctx['settings'], 'northstar', environment)


def clock(monkeypatch, value):
    timestamp = [value]
    monkeypatch.setattr(monitor, 'now', lambda: timestamp[0])
    monkeypatch.setattr(alerts, 'now', lambda: timestamp[0])
    return timestamp


def test_default_disabled_and_gets_do_not_create_state_or_sample(ctx):
    auth(ctx)
    result = ctx['client'].get(BASE).json()
    assert result['policy']['version'] == 0 and result['state']['status'] == 'disabled'
    assert tick(ctx) == {'status': 'disabled', 'sampled': False}
    assert ctx['client'].get(BASE+'/history').json()['items'] == []
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(WorkbenchRun)) == 0


def test_periodic_sample_interval_freshness_and_coarse_redaction(ctx, monkeypatch):
    timestamp = clock(monkeypatch, 1000)
    assert alert_save(ctx).status_code == 201
    assert configure(ctx).status_code == 201
    call(ctx, 'unknown', 900)
    assert tick(ctx) == {'status': 'firing', 'sampled': True, 'blocked_reason': None}
    auth(ctx)
    current = ctx['client'].get(BASE).json()
    assert current['state']['fresh'] and current['state']['sample']['values']['unknown_inference_count'] == 1
    assert current['state']['next_due_at'] == 1060
    assert 'DO NOT EXPORT' not in str(current) and 'key' not in current['policy'] and 'fingerprint' not in str(current)
    assert tick(ctx) == {'status': 'not_due', 'sampled': False}
    timestamp[0] = 1060
    assert tick(ctx)['sampled']
    timestamp[0] = 1181
    assert ctx['client'].get(BASE).json()['state']['status'] == 'stale'
    assert not ctx['client'].get(BASE).json()['state']['fresh']
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind == monitor.STATE)) == 1
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind == alerts.SAMPLE)) == 0


def test_threshold_change_blocks_immediately_and_requires_new_pinned_monitor_review(ctx, monkeypatch):
    timestamp = clock(monkeypatch, 1000)
    alert_save(ctx); configure(ctx); assert tick(ctx)['sampled']
    assert alert_save(ctx, [rule(threshold=2)], 1, 'alert-policy-intent-0002').status_code == 201
    auth(ctx)
    current = ctx['client'].get(BASE).json()
    assert current['state']['status'] == 'blocked' and not current['state']['fresh']
    assert current['state']['blocked_reason'] == 'alert_policy_changed'
    timestamp[0] = 1060
    assert tick(ctx) == {'status': 'blocked', 'sampled': False, 'blocked_reason': 'alert_policy_changed'}
    assert configure(ctx, version=1, alert_version=2, key='monitor-policy-intent-0002').status_code == 201
    assert tick(ctx)['sampled']  # New revision is due immediately, even before the old interval.
    assert ctx['client'].get(BASE).json()['state']['sample']['policy_version'] == 2


@pytest.mark.parametrize('revoke', ['inactive', 'role', 'environment'])
def test_revoked_configuring_owner_cannot_continue_sampling(ctx, monkeypatch, revoke):
    from test_runtime_context import revoke as revoke_environment
    timestamp = clock(monkeypatch, 1000)
    alert_save(ctx); configure(ctx); tick(ctx)
    _, user_id = auth(ctx)
    if revoke == 'environment':
        revoke_environment(ctx, user_id)
    else:
        with ctx['db'].begin() as db:
            owner = db.get(User, user_id)
            if revoke == 'inactive': owner.active = 0
            else: owner.role = 'auditor'
    timestamp[0] = 1060
    assert tick(ctx) == {'status': 'blocked', 'sampled': False, 'blocked_reason': 'configuring_owner_revoked'}


def test_disabling_stops_work_and_preserves_historical_observation_as_not_current(ctx, monkeypatch):
    clock(monkeypatch, 1000)
    alert_save(ctx); configure(ctx); tick(ctx)
    assert configure(ctx, version=1, enabled=False, key='monitor-policy-intent-0002').status_code == 201
    assert tick(ctx) == {'status': 'disabled', 'sampled': False}
    auth(ctx)
    data = ctx['client'].get(BASE).json()
    assert data['state']['status'] == 'disabled' and not data['state']['fresh']
    assert data['state']['sample']['sampled_at'] == 1000


@pytest.mark.parametrize('role', ['engineer', 'security', 'approver', 'auditor'])
def test_only_owner_can_configure_but_members_can_read_coarse_state(ctx, role):
    alert_save(ctx)
    assert configure(ctx, role=role).status_code == 403
    assert ctx['client'].get(BASE).status_code == 200
    assert ctx['client'].get(BASE+'/history').status_code == 200


@pytest.mark.parametrize('patch', [
    {'enabled': 'true'}, {'enabled': 1}, {'interval_seconds': True}, {'interval_seconds': 59},
    {'interval_seconds': 3601}, {'interval_seconds': 60.5},
    {'expected_version': True}, {'expected_alert_policy_version': -1},
])
def test_invalid_configuration_is_rejected(ctx, patch):
    headers, _ = auth(ctx); headers['Idempotency-Key'] = 'monitor-policy-intent-invalid'
    body = {'expected_version': 0, 'expected_alert_policy_version': 0, 'enabled': False, 'interval_seconds': 60, 'note': NOTE, **patch}
    assert ctx['client'].put(BASE, headers=headers, json=body).status_code == 422


def test_enabled_rules_stale_versions_key_and_csrf_are_required(ctx):
    assert configure(ctx, alert_version=0).json()['error']['code'] == 'MONITOR_RULES_REQUIRED'
    alert_save(ctx)
    assert configure(ctx, alert_version=0).json()['error']['code'] == 'MONITOR_ALERT_POLICY_CHANGED'
    assert configure(ctx).status_code == 201
    assert configure(ctx, key='monitor-policy-intent-stale').json()['error']['code'] == 'STALE_VERSION'
    assert configure(ctx, version=1, key='short').status_code == 422
    assert ctx['client'].put(BASE, json={}).status_code in (403, 422)
    headers, _ = auth(ctx)
    body = {'expected_version': 1, 'expected_alert_policy_version': 1, 'enabled': False, 'interval_seconds': 60, 'note': NOTE}
    assert ctx['client'].put(BASE, json=body, headers={'Idempotency-Key': 'monitor-missing-csrf'}).status_code == 403


def test_replay_and_own_recovery_do_not_reactivate_old_configuration(ctx):
    alert_save(ctx)
    first = configure(ctx).json()
    assert configure(ctx).json()['id'] == first['id']
    assert configure(ctx, interval=120).status_code == 409
    assert configure(ctx, version=1, enabled=False, key='monitor-policy-intent-0002').status_code == 201
    assert configure(ctx).json()['id'] == first['id']
    headers, _ = auth(ctx)
    old = ctx['client'].post(BASE+'/recover', headers=headers, json={'key': 'monitor-policy-intent-0001'}).json()
    assert old['id'] == first['id'] and old['status'] == 'superseded'
    assert ctx['client'].get(BASE).json()['policy']['enabled'] is False
    assert len(ctx['client'].get(BASE+'/history').json()['items']) == 2
    assert first['id'] not in str(ctx['client'].get('/v1/workbench').json()['runs'])
    headers, _ = auth(ctx, 'security')
    assert ctx['client'].post(BASE+'/recover', headers=headers, json={'key': 'monitor-policy-intent-0001'}).status_code == 404
    headers, _ = auth(ctx, org='other')
    assert ctx['client'].get(BASE).json()['policy']['version'] == 0
    assert ctx['client'].get(BASE+'/history').json()['items'] == []
    assert ctx['client'].post(BASE+'/recover', headers=headers, json={'key': 'monitor-policy-intent-0001'}).status_code == 404


def test_worker_observations_and_configuration_are_environment_scoped(ctx, monkeypatch):
    clock(monkeypatch, 1000)
    alert_save(ctx); configure(ctx)
    call(ctx, 'unknown', 900, env='development', key='foreign-env')
    call(ctx, 'unknown', 900, org='other', key='foreign-org')
    assert tick(ctx)['status'] == 'clear'
    assert tick(ctx, environment='development')['status'] == 'environment_unavailable'
    auth(ctx)
    assert ctx['client'].get(BASE).json()['state']['sample']['values']['unknown_inference_count'] == 0
    assert ctx['client'].get(BASE, headers={'X-Nexus-Workspace': 'other'}).status_code == 403


def test_transitions_are_bounded_and_manual_history_is_untouched(ctx, monkeypatch):
    timestamp = clock(monkeypatch, 1000)
    alert_save(ctx); configure(ctx)
    call(ctx, 'unknown', 900)
    for i in range(25):
        with ctx['db'].begin() as db:
            db.scalar(select(InferenceCall)).status = 'unknown' if i % 2 else 'completed'
        timestamp[0] += 60
        assert tick(ctx)['sampled']
    auth(ctx)
    transitions = ctx['client'].get(BASE).json()['state']['transitions']
    assert len(transitions) == 20 and transitions[-1]['at'] == timestamp[0]
    assert ctx['client'].get('/v1/operational-alerts/history').json()['items'] == []


def test_concurrent_ticks_record_one_state_and_do_not_resample_before_due(ctx, monkeypatch):
    clock(monkeypatch, 1000)
    alert_save(ctx); configure(ctx)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: tick(ctx), range(2)))
    assert sum(result['sampled'] for result in results) == 1
    assert sorted(result['status'] for result in results) == ['clear', 'not_due']
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind == monitor.STATE)) == 1


def test_last_configuration_slot_is_reserved_for_disable(ctx):
    alert_save(ctx); configure(ctx)
    with ctx['db'].begin() as db:
        for _ in range(198):
            db.add(WorkbenchRun(org_id='northstar', env='staging', author_id='synthetic', kind=monitor.POLICY, status='superseded', duration_ms=0, result={}))
    assert configure(ctx, version=1, key='monitor-capacity-enabled-001').status_code == 429
    assert configure(ctx, version=1, enabled=False, key='monitor-capacity-disable-001').status_code == 201
    assert configure(ctx, version=2, enabled=False, key='monitor-capacity-disable-002').status_code == 429


def test_duplicate_current_state_fails_without_sampling(ctx):
    alert_save(ctx); configure(ctx)
    with ctx['db'].begin() as db:
        for _ in range(2):
            db.add(WorkbenchRun(org_id='northstar', env='staging', author_id='synthetic', kind=monitor.STATE, status='clear', duration_ms=0, result={}))
    auth(ctx)
    assert ctx['client'].get(BASE).json()['error']['code'] == 'MONITOR_STATE_INCONSISTENT'
    with pytest.raises(HTTPException) as error:
        tick(ctx)
    assert error.value.status_code == 409
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind == monitor.STATE)) == 2


def test_cli_requires_explicit_scope_and_execution_mode():
    assert arguments(['--workspace', 'northstar', '--environment', 'staging', '--once']).once
    for argv in [[], ['--workspace', 'northstar', '--environment', 'staging'], ['--workspace', 'northstar', '--environment', '../bad', '--once']]:
        with pytest.raises(SystemExit):
            arguments(argv)


def test_future_check_timestamp_is_not_fresh(ctx, monkeypatch):
    timestamp = clock(monkeypatch, 1000)
    alert_save(ctx); configure(ctx); tick(ctx)
    timestamp[0] = 999
    auth(ctx)
    result = ctx['client'].get(BASE).json()['state']
    assert not result['fresh'] and result['status'] == 'stale'


@pytest.mark.parametrize('failed', [False, True])
def test_cli_once_uses_only_injected_disposable_database_and_sanitizes_failure(ctx, monkeypatch, capsys, failed):
    from nexus import operational_monitor_worker as worker
    alert_save(ctx); configure(ctx)
    disposed = []
    settings = SimpleNamespace(validate=lambda: None, database_url='disposable-test-only')
    monkeypatch.setattr(worker, 'Settings', SimpleNamespace(from_env=lambda: settings))
    monkeypatch.setattr(worker, 'database', lambda _: (SimpleNamespace(dispose=lambda: disposed.append(True)), ctx['db']))
    if failed:
        def unavailable(*_):
            raise RuntimeError('private-database-error-marker')
        monkeypatch.setattr(worker, 'run_monitor_once', unavailable)
    else:
        settings.mode = 'local'
    code = worker.main(['--workspace', 'northstar', '--environment', 'staging', '--once'])
    assert code == (1 if failed else 0) and disposed == [True]
    output = capsys.readouterr().out
    assert 'private-database-error-marker' not in output
    assert json.loads(output)['status'] == ('monitor_unavailable' if failed else 'clear')


def test_monitor_refuses_schema_mismatch_without_migration_or_state_write(ctx):
    from sqlalchemy import delete
    from nexus.db import SchemaVersion, CURRENT_SCHEMA
    alert_save(ctx); configure(ctx)
    with ctx['db'].begin() as db:
        db.execute(delete(SchemaVersion).where(SchemaVersion.version >= CURRENT_SCHEMA))
    with pytest.raises(RuntimeError, match='current database schema'):
        tick(ctx)
    with ctx['db']() as db:
        assert db.scalar(select(func.max(SchemaVersion.version))) < CURRENT_SCHEMA
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind == monitor.STATE)) == 0
