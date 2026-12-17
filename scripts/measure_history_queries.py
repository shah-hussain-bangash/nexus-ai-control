"""Opt-in SQLite history query experiment; new synthetic databases only, no operator settings."""
import argparse
import copy
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import secrets
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backend'))
INDEX_DDL = [
    'CREATE INDEX benchmark_actions_scope_order ON actions (org_id, env, created DESC, id DESC)',
    'CREATE INDEX benchmark_approvals_scope_order ON approvals (org_id, env, created DESC, id DESC)',
]


def percentiles(values):
    values = sorted(values)
    return {f'p{p}': round(values[max(0, math.ceil(len(values) * p / 100) - 1)], 3) for p in (50, 95)}


def cleanup_owned(path, parent, owner):
    resolved = path.resolve()
    if (resolved.parent != parent.resolve() or not resolved.name.startswith('nexus-history-')
            or path.is_symlink() or (resolved / '.owner').read_text() != owner):
        raise RuntimeError('Fixture ownership could not be verified; cleanup refused')
    shutil.rmtree(resolved)
    if resolved.exists():
        raise RuntimeError('Fixture cleanup incomplete')


def fingerprint(factory):
    from sqlalchemy import select
    from nexus.db import Action, Approval, Audit
    result = {}
    with factory() as db:
        for model in (Action, Approval, Audit):
            digest = hashlib.sha256(); count = 0
            for row in db.execute(select(model.__table__).order_by(model.id)).mappings():
                digest.update(json.dumps(dict(row), sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode())
                digest.update(b'\n'); count += 1
            result[model.__tablename__] = {'count': count, 'sha256': digest.hexdigest()}
    return result


def seed_history(app, client, size):
    from sqlalchemy import insert, select
    from nexus.db import Action, Agent, Approval, Organization, Tool, User, WorkspaceEnvironment, now
    from nexus.environments import assign_staging
    from nexus.security import digest, issue_session
    from nexus.service import canonical
    factory = app.state.factory
    with factory.begin() as db:
        owner = db.scalar(select(User).where(User.org_id == 'northstar', User.role == 'owner'))
        token, csrf = issue_session(db, owner, app.state.settings)
        agent = db.scalar(select(Agent).where(Agent.name == 'Procurement Atlas'))
        tool = db.scalar(select(Tool).where(Tool.kind == 'purchase'))
        owner_id, agent_id, tool_id = owner.id, agent.id, tool.id
    client.cookies.set('nexus_session', token)
    response = client.post('/v1/console/actions', headers={'X-CSRF-Token': csrf, 'Idempotency-Key': 'benchmark-source-request'}, json={
        'agent_id': agent_id, 'tool_id': tool_id, 'request': {'action': 'purchase:create', 'resource': 'purchase_requests',
        'arguments': {'supplier_id': 'SUP-DEMO-104', 'amount': '12500.00', 'currency': 'USD', 'purpose': 'Synthetic history source'}, 'simulation': 'normal'}})
    if response.status_code != 202:
        raise RuntimeError('Synthetic source submission failed')
    with factory.begin() as db:
        source = db.get(Action, response.json()['id'])
        review = db.scalar(select(Approval).where(Approval.action_id == source.id))
        source.created = review.created = 1_700_000_000
        source.envelope = {**source.envelope, 'arguments': {**source.envelope['arguments'], 'purpose': 'Archive شراء تجريبي'}}
        source.payload_hash = review.payload_hash = digest(canonical(source.envelope))
        review.expires = now() + 86400
        action_values = {c.name: copy.deepcopy(getattr(source, c.name)) for c in Action.__table__.columns}
        review_values = {c.name: copy.deepcopy(getattr(review, c.name)) for c in Approval.__table__.columns}
        original = {'action': source.id, 'approval': review.id}
        db.add(Organization(id='history-other', name='Synthetic hidden organization'))
        other = User(org_id='history-other', email='history-other@test.invalid', name='Synthetic other owner',
                     role='owner', password_hash=db.get(User, owner_id).password_hash)
        db.add(other); db.flush(); assign_staging(db, other)
        db.add(WorkspaceEnvironment(org_id='northstar', key='production', name='Synthetic unassigned environment', state='active'))
        hidden_scopes = []
        for org, env, user in [('northstar', 'production', owner_id), ('history-other', 'staging', other.id)]:
            agent = Agent(org_id=org, env=env, name='ScopeHidden synthetic agent', owner_id=user, status='active')
            tool = Tool(org_id=org, env=env, name='ScopeHidden synthetic tool', kind='purchase', risk='high')
            db.add_all([agent, tool]); db.flush()
            hidden_scopes.append((org, env, user, agent.id, tool.id))
    scopes = [('northstar', 'staging', owner_id, agent_id, tool_id, size - 1),
              *[(*scope, max(1, size // 10)) for scope in hidden_scopes]]
    with factory.begin() as db:
        for position, (org, env, user, agent_id, tool_id, count) in enumerate(scopes):
            for offset in range(0, count, 500):
                actions, reviews = [], []
                for i in range(offset, min(count, offset + 500)):
                    a = copy.deepcopy(action_values)
                    a.update(id=f'bench-action-{position}-{i:06d}', org_id=org, env=env, requester_id=user,
                             agent_id=agent_id, tool_id=tool_id, principal='human:' + user,
                             idem_key=f'bench-{position}-{i}', trace_id=f'bench-trace-{position}-{i}', created=1_700_000_001 + i)
                    a['envelope'].update(org_id=org, env=env, agent_id=agent_id, tool_id=tool_id)
                    a['envelope']['arguments']['purpose'] = ('Synthetic history filler ' if position == 0 else 'ScopeHidden synthetic fixture ') + str(i)
                    a['payload_hash'] = digest(canonical(a['envelope']))
                    r = copy.deepcopy(review_values)
                    r.update(id=f'bench-review-{position}-{i:06d}', org_id=org, env=env, action_id=a['id'], requester_id=user,
                             payload_hash=a['payload_hash'], created=a['created'])
                    actions.append(a); reviews.append(r)
                db.execute(insert(Action), actions); db.execute(insert(Approval), reviews)
    return original


def semantic_page(data):
    return {'items': data['items'], 'has_more': data['has_more'], 'limit': data['limit']}


def measure_cases(app, client, original, samples, warmups):
    from sqlalchemy import event
    engine = app.state.engine
    captured = []; tracing = False
    def capture(conn, cursor, statement, parameters, context, executemany):
        lower = statement.lower()
        if tracing and statement.lstrip().upper().startswith('SELECT') and ('from actions' in lower or 'from approvals' in lower):
            captured.append((statement, parameters))
    event.listen(engine, 'before_cursor_execute', capture)
    results = {}
    try:
        for kind in ('action', 'approval'):
            endpoint = '/v1/' + kind + '-history'
            first = client.get(endpoint, params={'limit': 25})
            if first.status_code != 200 or len(first.json()['items']) != 25 or not first.json()['next_cursor']:
                raise RuntimeError('Synthetic initial page did not match fixture')
            cases = [('recent', {}, 25), ('pending', {'status': 'awaiting_approval' if kind == 'action' else 'pending'}, 25),
                     ('older_reference', {'q': ('ACT-' if kind == 'action' else 'APR-') + original[kind]}, 1),
                     ('reference_exact', {'reference': ('ACT-' if kind == 'action' else 'APR-') + original[kind]}, 1),
                     ('reference_short', {'reference': ('ACT-' if kind == 'action' else 'APR-') + original[kind][:8].upper()}, 1),
                     ('reference_absent', {'reference': '00000000-0000-0000-0000-000000000000'}, 0),
                     ('arabic', {'q': 'شراء تجريبي'}, 1), ('absent', {'q': 'never-present-synthetic-marker'}, 0),
                     ('hidden_scope', {'q': 'ScopeHidden'}, 0), ('next_page', {'cursor': first.json()['next_cursor']}, 25)]
            if kind == 'approval':
                cases.append(('reference_via_action', {'reference': 'ACT-' + original['action']}, 1))
            for name, query, count in cases:
                durations = []; expected = None; captured.clear(); response_bytes = []
                for index in range(warmups + samples):
                    tracing = index == warmups
                    start = time.perf_counter()
                    response = client.get(endpoint, params={'limit': 25, **query})
                    elapsed = (time.perf_counter() - start) * 1000
                    tracing = False
                    if response.status_code != 200:
                        raise RuntimeError('History request failed')
                    data = response.json()
                    if query.get('reference') and data.get('reference_applied') is not True:
                        raise RuntimeError('Server did not confirm explicit reference filtering')
                    if len(data['items']) != count or any(row['org_id'] != 'northstar' or row['env'] != 'staging' for row in data['items']):
                        raise RuntimeError('History result count/scope differed')
                    if name in ('older_reference', 'arabic', 'reference_exact', 'reference_short', 'reference_via_action') and data['items'][0]['id'] != original[kind]:
                        raise RuntimeError('Older identity was not preserved')
                    digest = hashlib.sha256(json.dumps(semantic_page(data), sort_keys=True).encode()).hexdigest()
                    if expected is not None and digest != expected:
                        raise RuntimeError('Live fixture unexpectedly changed during read measurement')
                    expected = digest
                    if index >= warmups:
                        durations.append(round(elapsed, 6)); response_bytes.append(len(response.content))
                plans = []
                for statement, parameters in captured:
                    with engine.connect() as conn:
                        rows = conn.exec_driver_sql('EXPLAIN QUERY PLAN ' + statement, parameters).all()
                    plans.append({'sql': statement, 'parameters': list(parameters), 'steps': [dict(zip(('id', 'parent', 'unused', 'detail'), row)) for row in rows]})
                if not plans:
                    raise RuntimeError('No actual history query plan captured')
                results[kind + '_' + name] = {'samples_ms': durations, **percentiles(durations),
                    'rows_returned': count, 'response_bytes_min_max': [min(response_bytes), max(response_bytes)],
                    'semantic_page_sha256': expected, 'plans': plans}
    finally:
        event.remove(engine, 'before_cursor_execute', capture)
    return results


def dataset(args, size):
    from fastapi.testclient import TestClient
    from sqlalchemy import text
    from nexus.app import create_app
    from nexus.cli import seed
    from nexus.config import Settings
    from nexus.db import migrate
    parent = args.scratch_root.resolve(); parent.mkdir(parents=True, exist_ok=True)
    required = 256 * 1024 ** 2 + size * 12000
    if shutil.disk_usage(parent).free < required:
        raise RuntimeError('Insufficient scratch disk headroom for bounded fixture')
    path = Path(tempfile.mkdtemp(prefix='nexus-history-', dir=parent)).resolve()
    owner = secrets.token_hex(24); (path / '.owner').write_text(owner)
    app = None; result = None
    try:
        settings = Settings(database_url='sqlite:///' + (path / 'control.db').as_posix(), mock_database=str(path / 'business.db'),
                            secret=secrets.token_urlsafe(48), agent_secret=secrets.token_urlsafe(48), frontend_dir=str(path / 'no-ui'))
        app = create_app(settings); migrate(app.state.engine, app.state.factory); seed(app.state.factory, secrets.token_urlsafe(32))
        with TestClient(app) as client:
            original = seed_history(app, client, size)
            with app.state.engine.begin() as conn: conn.execute(text('ANALYZE'))
            before = fingerprint(app.state.factory)
            result = {'target_rows_per_table': size, 'hidden_rows_per_table': max(1, size // 10) * 2,
                      'business_state_before': before, 'strategies': {}}
            for strategy in ('baseline', 'temporary_indexes') if args.compare_indexes else ('baseline',):
                if strategy == 'temporary_indexes':
                    with app.state.engine.begin() as conn:
                        for ddl in INDEX_DDL: conn.exec_driver_sql(ddl)
                        conn.execute(text('ANALYZE'))
                with app.state.engine.connect() as conn:
                    indexes = {table: [list(row) for row in conn.exec_driver_sql('PRAGMA index_list(' + table + ')').all()] for table in ('actions', 'approvals')}
                cases = measure_cases(app, client, original, args.samples, args.warmups)
                result['strategies'][strategy] = {'indexes': indexes, 'cases': cases}
            after = fingerprint(app.state.factory)
            if before != after or app.state.connector.count() != 0:
                raise RuntimeError('Read experiment changed business state or produced an effect')
            if args.compare_indexes:
                for name, case in result['strategies']['baseline']['cases'].items():
                    if case['semantic_page_sha256'] != result['strategies']['temporary_indexes']['cases'][name]['semantic_page_sha256']:
                        raise RuntimeError('Index experiment changed returned records')
            result['business_state_after'] = after
            result['business_state_unchanged'] = True; result['downstream_effects'] = 0
            result['fixture_file_bytes_before_cleanup'] = sum(file.stat().st_size for file in path.iterdir() if file.is_file())
    finally:
        try:
            if app is not None: app.state.engine.dispose()
        finally:
            cleanup_owned(path, parent, owner)
    result['cleanup_passed'] = True
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', action='store_true')
    parser.add_argument('--rows', type=int, nargs='+', default=[10000, 25000])
    parser.add_argument('--samples', type=int, default=7)
    parser.add_argument('--warmups', type=int, default=2)
    parser.add_argument('--compare-indexes', action='store_true')
    parser.add_argument('--scratch-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    if not args.run: parser.error('Explicit --run required for synthetic fixture creation')
    if not 1 <= len(args.rows) <= 3 or len(set(args.rows)) != len(args.rows) or any(not 100 <= size <= 25000 for size in args.rows):
        parser.error('Choose 1-3 distinct fixture sizes, each 100-25000 target rows per table')
    if not 3 <= args.samples <= 30 or not 1 <= args.warmups <= 5: parser.error('Bounds: 3-30 samples; 1-5 warmups')
    if args.output.exists(): parser.error('Output exists; choose a new receipt path')
    revision = subprocess.check_output(['git', '-c', 'safe.directory=' + str(ROOT), '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip()
    report = {'format': 'nexus-history-query-experiment-v1', 'passed': False, 'source_revision_at_run': revision,
              'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'runtime_files_sha256': {name: hashlib.sha256((ROOT / 'backend/nexus' / name).read_bytes()).hexdigest() for name in
                  ('app.py', 'db.py', 'action_history.py', 'approval_history.py', 'history_reference.py', 'runtime_context.py', 'security.py')},
              'environment': {'os': platform.system(), 'python': platform.python_version(), 'sqlite': sqlite3.sqlite_version, 'cpu_count': os.cpu_count()},
              'configuration': {'target_sizes': args.rows, 'samples': args.samples, 'warmups': args.warmups,
                  'fixture': 'One API-created seed proposal adjusted for the corpus, plus bulk synthetic storage records. No worker; all approval deadlines in the future.',
                  'strategy_order': 'baseline then optional temporary indexes; ANALYZE before each strategy', 'index_experiment_ddl': INDEX_DDL if args.compare_indexes else []},
              'datasets': [], 'boundary': 'Single-process, sequential, warm in-process ASGI/TestClient wall time on disposable SQLite. Setup, seeding, indexes, ANALYZE, query-plan collection, hashing and cleanup excluded from timings. No network, concurrent-load, PostgreSQL, expiry-write latency, production scale or deployment acceptance. Index DDL exists only in owned fixtures; no application migration.'}
    try:
        for size in args.rows: report['datasets'].append(dataset(args, size))
        report['passed'] = True
    except Exception as exc:
        report['failure_category'] = type(exc).__name__
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8') as stream: json.dump(report, stream, indent=2, ensure_ascii=False); stream.write('\n')
    print(json.dumps({'passed': report['passed'], 'datasets_completed': len(report['datasets']),
                      'cleanup_passed': report['passed'] and all(row['cleanup_passed'] for row in report['datasets'])}))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
