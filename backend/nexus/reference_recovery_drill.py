"""Recover reference governance state into an isolated synthetic SQLite copy."""
import argparse
import base64
from dataclasses import replace
from datetime import datetime, timezone
import gc
import json
import logging
import math
import os
from pathlib import Path
import secrets
from tempfile import TemporaryDirectory
import time
from types import SimpleNamespace
from unittest.mock import patch
import uuid
from fastapi.testclient import TestClient
from sqlalchemy import select, update
from . import __version__, encrypted_backup as sealed
from .app import create_app
from .backup_drill import DrillFailure, LocalKeyOS, records
from .cli import seed
from .config import Settings
from .db import CURRENT_SCHEMA, Agent, Tool, DurableRun, Organization, Policy, User, migrate
from .durable import run_flow_once
from .environments import assign_staging
from .mock_connector import MockBusiness
from .security import password_hash
from .worker import run_once

BASE = '/v1/reference-evidence'
BOUNDARY = ('Disposable synthetic reference-state encrypted SQLite recovery only. '
    'Observed synchronous fixture stage timings are not production RTO/RPO or service latency. '
    'No active database, customer connector, provider, native NAWA identity or production cutover was used. '
    'Reports are unsigned and do not establish customer or production acceptance.')


def run_drill(directory):
    root = Path(directory).resolve()
    root.mkdir(exist_ok=False)
    source = root / 'source'
    source.mkdir()
    settings = Settings(database_url='sqlite:///' + (source / 'control.db').as_posix(),
        mock_database=str(source / 'business.db'), secret=secrets.token_urlsafe(48),
        agent_secret=secrets.token_urlsafe(48), frontend_dir=str(root / 'no-frontend'),
        mode='local', policy_mode='reference', business_connector='synthetic', live_inference=0)
    result = {'format':'nexus-reference-recovery-drill', 'format_version':1,
        'release':__version__, 'schema_version':CURRENT_SCHEMA,
        'created_at_utc':datetime.now(timezone.utc).isoformat(), 'connector_mode':'synthetic',
        'key_mode':'ephemeral_disposable', 'worker_mode':'synchronous_fixture_due_polling',
        'passed':False, 'active_database_restored':False, 'postgresql_restore_verified':False,
        'customer_acceptance':False, 'production_ready':False, 'rto_acceptance':False,
        'rpo_acceptance':False, 'all_development_complete':False,
        'measurements':{}, 'steps':[], 'boundary':BOUNDARY}
    apps = []
    logger = logging.getLogger('nexus.http')
    previous_logging = logger.disabled
    logger.disabled = True
    password = secrets.token_urlsafe(32)
    key_environment = {sealed.KEY_ENV:base64.b64encode(os.urandom(32)).decode()}
    evidence_id = str(uuid.uuid4())
    def check(name, condition):
        result['steps'].append({'id':name, 'passed':bool(condition)})
        if not condition:
            raise DrillFailure(name)
    def elapsed(name, started):
        duration = time.perf_counter() - started
        if not math.isfinite(duration) or duration < 0:
            raise DrillFailure('invalid_elapsed_measurement')
        result['measurements'][name] = round(duration, 6)
    def expect(response, status):
        if response.status_code != status:
            raise DrillFailure('reference_recovery_api_contract_failed')
        return response.json()
    def login(client, email='owner@nexus.local'):
        client.cookies.clear()
        expect(client.post('/auth/local/login', json={'email':email, 'password':password}), 200)
        return expect(client.get('/v1/me'), 200)
    def headers(client):
        me = expect(client.get('/v1/me'), 200)
        context = me['runtime_context']
        return {'X-CSRF-Token':me['csrf'], 'X-Nexus-Environment':me['environment'],
            'X-Nexus-Context-ID':context['binding_id'], 'X-Nexus-Context-Revision':str(context['revision'])}
    def tick(app):
        with app.state.factory.begin() as db:
            db.execute(update(DurableRun).values(next_poll=0))
        run_flow_once(app.state.factory, app.state.settings)
        run_once(app.state.factory, app.state.settings, app.state.connector)
    def advance(app, client, id, status):
        for _ in range(16):
            current = expect(client.get('/v1/agent-runs/' + id), 200)
            if current['status'] == status:
                return current
            tick(app)
        raise DrillFailure('reference_recovery_checkpoint_did_not_advance')
    def grant(client, id, producer, consumer, version=0):
        return expect(client.put(BASE + '/entitlements/' + id, headers=headers(client), json={
            'expected_version':version, 'producer':producer, 'consumer':consumer,
            'note':'Explicit simulated recovery-drill application grant.'}), 200)
    def publish(client, value):
        return expect(client.post(BASE + '/events', headers=headers(client), json=value), 200)
    def queue(client, request, idempotency):
        preview = expect(client.post(BASE + '/' + evidence_id + '/proposal/preview',
            headers=headers(client), json=request), 200)
        body = {**request, 'preview_digest':preview['preview_digest'], 'reviewed':True,
            'note':'Simulated exact recovery-drill source and purchase review.'}
        response = client.post(BASE + '/' + evidence_id + '/proposal/queue',
            headers={**headers(client), 'Idempotency-Key':idempotency}, json=body)
        return expect(response, 201), body
    def private_temp(**kwargs):
        kwargs.setdefault('dir', root)
        return TemporaryDirectory(**kwargs)
    try:
        original = create_app(settings)
        apps.append(original)
        check('source_runtime_is_disposable_synthetic', type(original.state.connector) is MockBusiness and not settings.live_inference)
        migrate(original.state.engine, original.state.factory)
        seed(original.state.factory, password)
        with original.state.factory.begin() as db:
            db.add(Organization(id='reference-recovery-other', name='Synthetic isolated workspace'))
            db.add(Policy(org_id='reference-recovery-other', version=1))
            other = User(org_id='reference-recovery-other', name='Synthetic other owner',
                email='other@reference-recovery.invalid', role='owner', password_hash=password_hash(password))
            db.add(other)
            db.flush()
            assign_staging(db, other)
        with TestClient(original) as client:
            owner = login(client)['user']['id']
            reviewer = login(client, 'reviewer@nexus.local')['user']['id']
            login(client)
            grant(client, owner, True, True)
            grant(client, reviewer, False, True)
            doc = expect(client.post('/v1/documents', headers={**headers(client), 'Idempotency-Key':'reference-recovery-document'},
                json={'title':'Synthetic recovery reference', 'filename':'reference.txt',
                    'content_base64':base64.b64encode('Synthetic procurement reference. مرجع تجريبي للمراجعة المستقلة.'.encode()).decode(),
                    'allowed_roles':['approver']}), 201)
            citation = expect(client.get('/v1/documents/' + doc['id'] + '/citations/1/1'), 200)
            issued = int(time.time())
            first = {'schema_version':'reference-reviewed-evidence/1', 'event_type':'evidence.reviewed',
                'evidence_id':evidence_id, 'revision':1, 'issued_at':issued, 'expires_at':issued + 1800,
                'review_ref':'synthetic-source-review-one', 'subject_ids':sorted([owner, reviewer]),
                'source':{'system':'nawa-reference', 'document_id':doc['id'], 'document_version':1,
                    'document_sha256':doc['content_hash'], 'chunk':1, 'sha256':citation['sha256']}}
            publish(client, first)
            with original.state.factory() as db:
                agent = db.scalar(select(Agent).where(Agent.name == 'Procurement Atlas')).id
                tool = db.scalar(select(Tool).where(Tool.kind == 'purchase')).id
            request = {'agent_id':agent, 'tool_id':tool, 'arguments':{
                'supplier_id':'SUP-DEMO-104', 'amount':'12500.00', 'currency':'USD',
                'purpose':'Synthetic reference-state recovery purchase'}}
            old, _ = queue(client, request, 'reference-recovery-old-run')
            advance(original, client, old['id'], 'waiting_review')
            withdrawn = {k:v for k,v in first.items() if k != 'review_ref'}
            publish(client, {**withdrawn, 'event_type':'evidence.withdrawn', 'revision':2,
                'withdraws_revision':1, 'reason':'review_revoked'})
            current_review = {**first, 'revision':3, 'review_ref':'synthetic-source-review-three'}
            publish(client, current_review)
            current, original_body = queue(client, request, 'reference-recovery-current-run')
            pending = advance(original, client, current['id'], 'waiting_review')
            login(client, 'reviewer@nexus.local')
            expect(client.post('/v1/agent-runs/' + current['id'] + '/decision', headers=headers(client),
                json={'expected_version':pending['version'], 'decision':'approve',
                    'note':'Simulated independent reference checkpoint review.'}), 200)
            login(client)
            waiting = advance(original, client, current['id'], 'waiting_action')
            action_id = waiting['steps'][waiting['cursor']]['action_id']
            check('source_has_reference_revision_three_and_independent_checkpoint',
                waiting['definition']['proposal_evidence']['handoff']['revision'] == 3 and
                expect(client.get('/v1/actions/' + action_id), 200)['status'] == 'awaiting_approval')
            check('source_has_no_business_effect_before_second_approval', original.state.connector.count() == 0)
            fence = expect(client.post(BASE + '/cancel-pending', headers=headers(client),
                json={'key':'reference-recovery-cancelled-intent'}), 200)
            check('source_cancelled_intent_recorded', fence['status'] == 'cancelled' and fence['run'] is None)
        # No API, worker or fixture writer remains active during the snapshot.
        original.state.engine.dispose()
        gc.collect()
        before_control = records(source / 'control.db')
        before_business = records(source / 'business.db')
        archive, target = root / 'reference.enc', root / 'recovered'
        with patch.object(sealed, 'os', LocalKeyOS(key_environment)), patch.object(sealed, 'tempfile', SimpleNamespace(TemporaryDirectory=private_temp)):
            start = time.perf_counter()
            saved = sealed.encrypted_backup(settings, archive, True)
            elapsed('encrypted_snapshot_seconds', start)
            check('quiesced_encrypted_snapshot_created', saved['encrypted_by_application'] and not saved['restore_verified'])
            archive_bytes = archive.read_bytes()
            start = time.perf_counter()
            copied = sealed.recover_encrypted_sqlite(archive, target)
            elapsed('isolated_copy_seconds', start)
            check('authenticated_copy_is_not_automatic_activation', copied['authenticated'] and copied['isolated_copy_created'] and
                not copied['application_started'] and not copied['active_data_overwritten'])
            check('control_records_match_snapshot', records(target / 'control.sqlite3') == before_control)
            check('business_records_match_snapshot', records(target / 'business.sqlite3') == before_business)
        recovered_settings = replace(settings, database_url='sqlite:///' + (target / 'control.sqlite3').as_posix(),
            mock_database=str(target / 'business.sqlite3'))
        start = time.perf_counter()
        recovered = create_app(recovered_settings)
        apps.append(recovered)
        check('copy_runtime_is_explicit_and_synthetic', type(recovered.state.connector) is MockBusiness and not recovered_settings.live_inference)
        # Same schema/release only: no migration, seed or upgrade is performed here.
        with TestClient(recovered) as client:
            ready = expect(client.get('/health/ready'), 200)
            elapsed('recovered_ready_seconds', start)
            check('copy_ready_without_migration_or_reseed', ready['schema_version'] == CURRENT_SCHEMA and ready['status'] == 'ready')
            check('anonymous_copy_access_denied', client.get('/v1/me').status_code == 401)
            login(client)
            grants = expect(client.get(BASE + '/entitlements'), 200)['items']
            check('explicit_grants_survive_copy', len(grants) == 2 and
                any(row['user_id'] == owner and row['producer'] and row['consumer'] and row['version'] == 1 for row in grants) and
                any(row['user_id'] == reviewer and not row['producer'] and row['consumer'] and row['version'] == 1 for row in grants))
            state = expect(client.get(BASE + '/' + evidence_id), 200)
            check('current_review_remains_revision_three', state['revision'] == 3 and state['evidence_current'])
            check('copy_ledger_empty_before_business_approval', recovered.state.connector.count() == 0)
            cancelled = client.post(BASE + '/' + evidence_id + '/proposal/queue', json=original_body,
                headers={**headers(client), 'Idempotency-Key':'reference-recovery-cancelled-intent'})
            check('cancelled_intent_still_refuses_late_arrival', cancelled.status_code == 409 and
                cancelled.json()['error']['code'] == 'REFERENCE_INTENT_CANCELLED')
            login(client, 'reviewer@nexus.local')
            stale = expect(client.get('/v1/agent-runs/' + old['id']), 200)
            denied = client.post('/v1/agent-runs/' + old['id'] + '/decision', headers=headers(client),
                json={'expected_version':stale['version'], 'decision':'approve',
                    'note':'Old reference pins must remain rejected after recovery.'})
            check('old_pins_still_rejected', denied.status_code == 409)
            approvals = expect(client.get('/v1/approvals'), 200)
            approval = next(row for row in approvals if row['action_id'] == action_id)
            check('pending_business_approval_survives_copy', approval['status'] == 'pending')
            start = time.perf_counter()
            expect(client.post('/v1/approvals/' + approval['id'] + '/decision', headers=headers(client),
                json={'decision':'approve', 'expected_version':approval['version'], 'request_hash':approval['payload_hash'],
                    'comment':'Simulated independent business approval in the recovered copy.'}), 200)
            finished = advance(recovered, client, current['id'], 'succeeded')
            elapsed('synchronous_approval_to_verified_seconds', start)
            check('recovered_run_reaches_verified_effect', finished['id'] == current['id'] and
                expect(client.get('/v1/actions/' + action_id), 200)['status'] == 'verified')
            check('exactly_one_synthetic_effect_in_copy', recovered.state.connector.count() == 1)
            login(client)
            replay = expect(client.post(BASE + '/' + evidence_id + '/proposal/queue', json=original_body,
                headers={**headers(client), 'Idempotency-Key':'reference-recovery-current-run'}), 201)
            check('original_queue_identity_survives_recovery', replay['id'] == current['id'] and replay['status'] == 'succeeded')
            for _ in range(12):
                tick(recovered)
            check('further_worker_polls_do_not_duplicate_effect', recovered.state.connector.count() == 1)
            grant(client, owner, False, True, 1)
            grant(client, owner, True, True, 2)
            check('restoring_grant_flags_does_not_revive_older_review',
                not expect(client.get(BASE + '/' + evidence_id), 200)['evidence_current'])
            denied = client.post(BASE + '/' + evidence_id + '/proposal/preview', headers=headers(client), json=request)
            check('new_work_requires_a_fresh_review_after_grant_change', denied.status_code == 409)
            login(client, 'auditor@nexus.local')
            check('workspace_login_still_does_not_imply_reference_access', client.get(BASE).status_code == 403)
            login(client, 'other@reference-recovery.invalid')
            check('foreign_workspace_cannot_read_reference', client.get(BASE + '/' + evidence_id).status_code == 404)
            check('foreign_workspace_cannot_read_run', client.get('/v1/agent-runs/' + current['id']).status_code == 404)
            check('foreign_workspace_history_remains_empty', expect(client.get(BASE + '/published'), 200)['items'] == [])
        check('source_records_remain_unchanged', records(source / 'control.db') == before_control and records(source / 'business.db') == before_business)
        check('encrypted_input_remains_unchanged', archive.read_bytes() == archive_bytes)
        check('private_inspection_temporaries_removed', not list(root.glob('nexus-restore-inspection-*')) and not list(root.glob('.nexus-private-*')))
        result['source_business_effects'] = 0
        result['recovered_business_effects'] = 1
        result['passed'] = True
    except DrillFailure as exc:
        result['failure'] = str(exc)
    except Exception:
        result['failure'] = 'isolated_reference_recovery_could_not_finish'
    finally:
        cleanup_failed = False
        for app in apps:
            try:
                app.state.engine.dispose()
            except Exception:
                cleanup_failed = True
        logger.disabled = previous_logging
        key_environment.clear()
        gc.collect()
        if cleanup_failed:
            result['passed'] = False
            result['failure'] = 'reference_recovery_resource_cleanup_failed'
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description='Recover disposable reference governance state without operator configuration.')
    parser.add_argument('--output-dir', type=Path, default=Path(__file__).resolve().parents[1] / 'data/drills')
    args = parser.parse_args(argv)
    try:
        destination = args.output_dir.resolve()
        destination.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(prefix='.reference-recovery-', dir=destination) as scratch:
            result = run_drill(Path(scratch) / 'workspace')
        report = destination / ('reference-recovery-' + uuid.uuid4().hex + '.json')
        with report.open('x', encoding='utf-8') as target:
            json.dump(result, target, indent=2)
            target.flush()
            os.fsync(target.fileno())
        print(json.dumps({'passed':result['passed'], 'steps_passed':sum(row['passed'] for row in result['steps']),
            'report':str(report), 'boundary':BOUNDARY}))
        return 0 if result['passed'] else 1
    except (OSError, ValueError):
        print(json.dumps({'passed':False, 'failure':'reference_recovery_report_or_cleanup_failed', 'boundary':BOUNDARY}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
