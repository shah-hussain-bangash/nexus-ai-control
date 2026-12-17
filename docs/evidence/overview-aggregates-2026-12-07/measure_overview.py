"""One-off disposable SQLite comparison against the recorded local parent app.

Requires --run --repo <checkout> --scratch-root <owned parent> --output <new JSON>.
Does not load operator settings, start workers or add indexes.
"""
import argparse, hashlib, json, secrets, shutil, subprocess, sys, tempfile, time, types
from pathlib import Path

BASE='80827b6'  # Documentation parent of the overview change; full SHA resolved below.
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--run',action='store_true');p.add_argument('--repo',type=Path,required=True)
p.add_argument('--scratch-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
a=p.parse_args()
if not a.run or a.output.exists():p.error('Explicit --run and a new output path are required')
repo=a.repo.resolve();parent=a.scratch_root.resolve()
if parent==repo or repo in parent.parents:p.error('Scratch parent must be outside checkout')
parent.mkdir(parents=True,exist_ok=True)
if shutil.disk_usage(parent).free<250_000_000:p.error('At least250MB free space required')
sys.path[:0]=[str(repo/'scripts'),str(repo/'backend')]
from measure_history_queries import cleanup_owned, fingerprint, seed_history, percentiles
from fastapi.testclient import TestClient
from nexus.app import create_app
from nexus.cli import seed
from nexus.config import Settings
from nexus.db import migrate, Action, Agent, Approval
from nexus import overview
from sqlalchemy import event
from sqlalchemy.orm import Session

git=lambda *args:subprocess.check_output(['git',*args],cwd=repo)
base=git('rev-parse',BASE).decode().strip();old_source=git('show',base+':backend/nexus/app.py')
legacy=types.ModuleType('nexus._overview_baseline');legacy.__package__='nexus'
exec(compile(old_source,'recorded-baseline-app.py','exec'),legacy.__dict__)
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
report={'format':'nexus-overview-comparison-v1','passed':False,'baseline_commit':base,
    'baseline_app_sha256':hashlib.sha256(old_source).hexdigest(),
    'head_at_run':git('rev-parse','HEAD').decode().strip(),
    'source_files_sha256':{f:sha(repo/f) for f in ['backend/nexus/app.py','backend/nexus/overview.py','scripts/measure_history_queries.py']},
    'reproduction_script_sha256':sha(Path(__file__)),
    'configuration':{'rows':[10000,25000],'warmups':2,'samples':7,'order':'baseline then aggregate on same fixture; no added indexes'},
    'boundary':'Warm sequential authenticated in-process SQLite requests. Setup, plans, object-load count and hashing excluded from timings. No network, concurrency, PostgreSQL, expiry writes, primary database or production acceptance.',
    'datasets':[]}
for size in (10000,25000):
    owner=secrets.token_urlsafe(32);path=Path(tempfile.mkdtemp(prefix='nexus-history-overview-',dir=parent));(path/'.owner').write_text(owner)
    apps=[]
    try:
        settings=Settings(database_url='sqlite:///'+str(path/'control.db'),mock_database=str(path/'business.db'),
            secret=secrets.token_urlsafe(48),agent_secret=secrets.token_urlsafe(48),frontend_dir=str(path/'no-ui'))
        current=create_app(settings);apps.append(current)
        migrate(current.state.engine,current.state.factory);seed(current.state.factory,secrets.token_urlsafe(32))
        with TestClient(current) as client:seed_history(current,client,size);cookies=dict(client.cookies)
        baseline=legacy.create_app(settings);apps.append(baseline)
        cutoff=time.time();overview.now=lambda:cutoff;legacy.now=lambda:cutoff
        before=fingerprint(current.state.factory);dataset={'target_rows_per_table':size,'hidden_rows_per_table':size//5,'strategies':{}}
        for name,app in [('baseline',baseline),('aggregate',current)]:
            durations=[];expected=None
            with TestClient(app) as client:
                client.cookies.update(cookies)
                for index in range(9):
                    start=time.perf_counter();response=client.get('/v1/overview');elapsed=(time.perf_counter()-start)*1000
                    assert response.status_code==200,response.status_code
                    data=response.json();assert data['actions']==size and data['pending']==size and len(data['recent'])==6
                    digest=hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()
                    assert expected is None or expected==digest
                    expected=digest
                    if index>=2:durations.append(round(elapsed,6))
                loaded=[];queries=[]
                def load(session,obj):
                    if isinstance(obj,(Action,Agent,Approval)):loaded.append(type(obj).__name__)
                def query(conn,cursor,sql,params,context,many):
                    if any('FROM '+table in sql for table in ('actions','agents','approvals')):queries.append((sql,params))
                event.listen(Session,'loaded_as_persistent',load);event.listen(app.state.engine,'before_cursor_execute',query)
                try:assert client.get('/v1/overview').status_code==200
                finally:
                    event.remove(Session,'loaded_as_persistent',load);event.remove(app.state.engine,'before_cursor_execute',query)
                plans=[]
                for sql,params in queries:
                    with app.state.engine.connect() as conn:steps=[list(row) for row in conn.exec_driver_sql('EXPLAIN QUERY PLAN '+sql,params)]
                    plans.append({'sql':sql,'parameters':list(params),'steps':steps})
            dataset['strategies'][name]={'samples_ms':durations,**percentiles(durations),'semantic_response_sha256':expected,
                'orm_entities_loaded':{kind:loaded.count(kind) for kind in ('Action','Agent','Approval')},'plans':plans}
        assert dataset['strategies']['baseline']['semantic_response_sha256']==dataset['strategies']['aggregate']['semantic_response_sha256']
        assert dataset['strategies']['aggregate']['orm_entities_loaded']=={'Action':6,'Agent':0,'Approval':0}
        after=fingerprint(current.state.factory);assert before==after and current.state.connector.count()==0
        dataset.update(business_state_before=before,business_state_after=after,downstream_effects=0)
    finally:
        for app in apps:app.state.engine.dispose()
        cleanup_owned(path,parent,owner)
    dataset['cleanup_passed']=True;report['datasets'].append(dataset)
report['fixture_root_empty']=not any(parent.iterdir());report['passed']=True
with a.output.open('x',encoding='utf-8') as stream:json.dump(report,stream,indent=2);stream.write('\n')
print(json.dumps({'passed':True,'datasets':2,'cleanup':report['fixture_root_empty']}))
