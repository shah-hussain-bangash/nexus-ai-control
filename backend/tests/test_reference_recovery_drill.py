from contextlib import closing
import json
import logging
import math
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import httpx
import pytest
from nexus import reference_recovery_drill as drill
from nexus.config import Settings
from nexus.db import WorkbenchRun


def assert_report(result):
    assert result['passed'] and len(result['steps'])==30 and all(row['passed'] for row in result['steps'])
    assert result['source_business_effects']==0 and result['recovered_business_effects']==1
    assert result['worker_mode']=='synchronous_fixture_due_polling'
    assert not any(result[field] for field in ('active_database_restored','postgresql_restore_verified',
        'customer_acceptance','production_ready','rto_acceptance','rpo_acceptance','all_development_complete'))
    assert set(result['measurements'])=={'encrypted_snapshot_seconds','isolated_copy_seconds','recovered_ready_seconds',
        'synchronous_approval_to_verified_seconds'}
    assert all(isinstance(value,(int,float)) and math.isfinite(value) and value>=0 for value in result['measurements'].values())


def test_reference_state_recovery_never_uses_operator_settings_or_network(tmp_path,monkeypatch):
    private=tmp_path/'operator.db'
    private.write_bytes(b'Private operator database sentinel')
    envfile=tmp_path/'.env'
    envfile.write_text('NEXUS_MODE=pilot\nNEXUS_DATABASE_URL=invalid\n')
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv('NEXUS_DATABASE_URL','sqlite:///'+private.as_posix())
    monkeypatch.setenv('NEXUS_BACKUP_ENCRYPTION_KEY','Private operator key sentinel')
    def forbidden(*args,**kwargs):
        pytest.fail('Operator configuration or real HTTP transport used')
    monkeypatch.setattr(Settings,'from_env',forbidden)
    monkeypatch.setattr(httpx.HTTPTransport,'handle_request',forbidden)
    views=(drill.sealed.os,drill.sealed.tempfile,logging.getLogger('nexus.http').disabled)
    result=drill.run_drill(tmp_path/'disposable')
    assert_report(result)
    assert private.read_bytes()==b'Private operator database sentinel'
    assert envfile.read_text()=='NEXUS_MODE=pilot\nNEXUS_DATABASE_URL=invalid\n'
    assert os.environ['NEXUS_BACKUP_ENCRYPTION_KEY']=='Private operator key sentinel'
    assert views==(drill.sealed.os,drill.sealed.tempfile,logging.getLogger('nexus.http').disabled)
    assert 'Private operator' not in json.dumps(result)


def test_changed_reference_grant_copy_cannot_claim_success(tmp_path,monkeypatch):
    original=drill.sealed.recover_encrypted_sqlite
    def altered(archive,target):
        result=original(archive,target)
        with closing(sqlite3.connect(target/'control.sqlite3')) as db:
            table=WorkbenchRun.__tablename__
            row=db.execute('SELECT id,result FROM '+table+' WHERE kind=? LIMIT 1',
                ('reference_evidence_entitlement',)).fetchone()
            value=json.loads(row[1]);value['version']=999
            db.execute('UPDATE '+table+' SET result=? WHERE id=?',(json.dumps(value),row[0]))
            db.commit()
        return result
    monkeypatch.setattr(drill.sealed,'recover_encrypted_sqlite',altered)
    result=drill.run_drill(tmp_path/'disposable')
    assert not result['passed'] and result['failure']=='control_records_match_snapshot'


@pytest.mark.parametrize('fault,expected',[
    ('old_approval','old_pins_still_rejected'),
    ('cancelled_intent','cancelled_intent_still_refuses_late_arrival'),
])
def test_incorrect_recovered_success_response_cannot_pass(tmp_path,monkeypatch,fault,expected):
    original=drill.TestClient.post
    def broken(client,url,*args,**kwargs):
        response=original(client,url,*args,**kwargs)
        body=kwargs.get('json',{})
        if fault=='old_approval' and url.endswith('/decision') and body.get('note')=='Old reference pins must remain rejected after recovery.':
            assert response.status_code==409
            return httpx.Response(200,json={})
        if fault=='cancelled_intent' and url.endswith('/proposal/queue') and kwargs.get('headers',{}).get('Idempotency-Key')=='reference-recovery-cancelled-intent':
            assert response.status_code==409
            return httpx.Response(201,json={'id':'incorrect-fixture-success'})
        return response
    monkeypatch.setattr(drill.TestClient,'post',broken)
    result=drill.run_drill(tmp_path/'disposable')
    assert not result['passed'] and result['failure']==expected


def test_extra_synthetic_effect_cannot_pass_verified_outcome_check(tmp_path,monkeypatch):
    original=drill.run_once
    injected=[]
    def extra(factory,settings,connector):
        result=original(factory,settings,connector)
        if 'recovered' in Path(settings.mock_database).parts and connector.count()==1 and not injected:
            injected.append(True)
            connector.invoke('synthetic-extra-fixture-effect',{'action':'purchase:create','arguments':{
                'supplier_id':'SUP-DEMO-104','amount':'1.00','currency':'USD','purpose':'Synthetic failure fixture'}})
        return result
    monkeypatch.setattr(drill,'run_once',extra)
    result=drill.run_drill(tmp_path/'disposable')
    assert injected and not result['passed'] and result['failure']=='exactly_one_synthetic_effect_in_copy'


def test_existing_directory_is_never_reused(tmp_path):
    root=tmp_path/'existing';root.mkdir()
    marker=root/'keep';marker.write_text('Preserve')
    with pytest.raises(FileExistsError):
        drill.run_drill(root)
    assert list(root.iterdir())==[marker] and marker.read_text()=='Preserve'


def test_report_is_unsigned_and_only_published_after_fixture_cleanup(tmp_path,capsys):
    output=tmp_path/'reports'
    assert drill.main(['--output-dir',str(output)])==0
    summary=json.loads(capsys.readouterr().out)
    report=Path(summary['report'])
    assert summary['passed'] and summary['steps_passed']==30 and list(output.iterdir())==[report]
    result=json.loads(report.read_text(encoding='utf-8'))
    assert_report(result)
    assert result['format']=='nexus-reference-recovery-drill'
    assert not any(value in json.dumps(result) for value in ('nexus_session','@nexus.local',
        'control.sqlite3','NEXUS_BACKUP_ENCRYPTION_KEY','content_base64','preview_digest'))


def test_report_write_failure_cannot_claim_success(tmp_path,capsys,monkeypatch):
    original=Path.open
    def blocked(path,*args,**kwargs):
        if path.name.startswith('reference-recovery-') and path.suffix=='.json':
            raise OSError('Private report failure sentinel')
        return original(path,*args,**kwargs)
    monkeypatch.setattr(Path,'open',blocked)
    output=tmp_path/'reports'
    assert drill.main(['--output-dir',str(output)])==1
    captured=capsys.readouterr()
    assert 'Private report failure sentinel' not in captured.out+captured.err
    assert not json.loads(captured.out)['passed'] and not list(output.glob('reference-recovery-*.json'))


def test_portable_entry_ignores_operator_configuration(tmp_path,monkeypatch):
    (tmp_path/'.env').write_text('NEXUS_MODE=pilot\nNEXUS_DATABASE_URL=invalid\n')
    monkeypatch.setenv('NEXUS_BACKUP_ENCRYPTION_KEY','Private operator key sentinel')
    script=Path(__file__).resolve().parents[2]/'scripts/run_reference_recovery_drill.py'
    result=subprocess.run([sys.executable,str(script),'--output-dir',str(tmp_path/'reports')],
        cwd=tmp_path,capture_output=True,text=True,timeout=90)
    assert result.returncode==0,result.stderr
    assert not result.stderr and 'Private operator key sentinel' not in result.stdout
    summary=json.loads(result.stdout)
    assert summary['passed'] and summary['steps_passed']==30


def test_invalid_stage_timing_cannot_be_reported_as_success(tmp_path,monkeypatch):
    from types import SimpleNamespace
    clock=iter([0.0,float('nan')])
    monkeypatch.setattr(drill,'time',SimpleNamespace(time=drill.time.time,perf_counter=lambda:next(clock)))
    result=drill.run_drill(tmp_path/'disposable')
    assert not result['passed'] and result['failure']=='invalid_elapsed_measurement'
    assert result['measurements']=={}


def test_resource_cleanup_failure_never_claims_success_or_leaks_private_error(tmp_path,monkeypatch):
    original=drill.create_app
    cleanup=[]
    before=logging.getLogger('nexus.http').disabled
    def failing_copy(settings):
        app=original(settings)
        if 'recovered' in Path(settings.mock_database).parts:
            dispose=app.state.engine.dispose
            cleanup.append((app.state.engine,dispose))
            def blocked(*args,**kwargs):
                raise RuntimeError('Private resource-cleanup sentinel')
            app.state.engine.dispose=blocked
        return app
    monkeypatch.setattr(drill,'create_app',failing_copy)
    try:
        result=drill.run_drill(tmp_path/'disposable')
        assert not result['passed'] and result['failure']=='reference_recovery_resource_cleanup_failed'
        assert logging.getLogger('nexus.http').disabled==before
        assert 'Private resource-cleanup sentinel' not in json.dumps(result)
    finally:
        for engine,dispose in cleanup:
            engine.dispose=dispose
            dispose()
