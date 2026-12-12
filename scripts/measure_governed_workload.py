"""Opt-in bounded in-process API/SQLite exercise; never loads operator settings."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import ctypes
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import secrets
import subprocess
import sys
import tempfile
import threading
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))

def percentiles(values):
    values=sorted(values)
    return {f'p{p}':round(values[max(0,math.ceil(len(values)*p/100)-1)],3) if values else None for p in (50,95,99)}

def rss_bytes():
    if os.name=='nt':
        from ctypes import wintypes
        class Counters(ctypes.Structure):
            _fields_=[('cb',wintypes.DWORD),('faults',wintypes.DWORD)]+[(name,ctypes.c_size_t) for name in ('peak_working','working','peak_paged','paged','peak_nonpaged','nonpaged','pagefile','peak_pagefile')]
        value=Counters();value.cb=ctypes.sizeof(value)
        kernel=ctypes.WinDLL('kernel32',use_last_error=True)
        kernel.GetCurrentProcess.restype=wintypes.HANDLE
        psapi=ctypes.WinDLL('psapi',use_last_error=True)
        psapi.GetProcessMemoryInfo.argtypes=[wintypes.HANDLE,ctypes.c_void_p,wintypes.DWORD]
        if not psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(),ctypes.byref(value),value.cb):raise ctypes.WinError(ctypes.get_last_error())
        return value.working
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',action='store_true')
    parser.add_argument('--actions',type=int,default=32)
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if not args.run:parser.error('Explicit --run required for disposable synthetic exercise')
    if not 4<=args.actions<=64 or not 1<=args.workers<=8:parser.error('Bounds: 4-64 actions, 1-8 workers')
    if args.output.exists():parser.error('Output exists; choose a new receipt path')
    from fastapi.testclient import TestClient
    from sqlalchemy import select
    from nexus.app import create_app
    from nexus.cli import seed
    from nexus.config import Settings
    from nexus.db import Action,Audit,Agent,Tool,User,migrate,now
    from nexus.runtime_operations import signals
    from nexus.security import issue_session
    from nexus.worker import run_once
    with tempfile.TemporaryDirectory(prefix='nexus-workload-') as directory:
        destination=Path(directory)
        settings=Settings(database_url='sqlite:///'+(destination/'control.db').as_posix(),mock_database=str(destination/'business.db'),
            secret=secrets.token_urlsafe(48),agent_secret=secrets.token_urlsafe(48),frontend_dir=str(destination/'no-ui'))
        assert settings.mode=='local' and settings.business_connector=='synthetic'
        app=create_app(settings);factory=app.state.factory;connector=app.state.connector
        migrate(app.state.engine,factory);seed(factory,secrets.token_urlsafe(32))
        stop=threading.Event();samples=[];errors=[]
        try:
            with factory.begin() as db:
                owner=db.scalar(select(User).where(User.org_id=='northstar',User.role=='owner'))
                token,csrf=issue_session(db,owner,settings)
                agent=db.scalar(select(Agent).where(Agent.name=='Procurement Atlas'))
                tool=db.scalar(select(Tool).where(Tool.kind=='purchase'))
                agent_id,tool_id=agent.id,tool.id
            def submit(index,simulation='normal'):
                body={'agent_id':agent_id,'tool_id':tool_id,'request':{'action':'purchase:create','resource':'purchase_requests',
                    'arguments':{'supplier_id':'SUP-DEMO-104','amount':'3000.00','currency':'USD','purpose':'Disposable bounded workload'},'simulation':simulation}}
                before=time.perf_counter()
                with TestClient(app) as client:
                    client.cookies.set('nexus_session',token)
                    response=client.post('/v1/console/actions',headers={'X-CSRF-Token':csrf,'Idempotency-Key':f'bounded-synthetic-{index:06}'},json=body)
                assert response.status_code==202
                return response.json()['id'],(time.perf_counter()-before)*1000
            def snapshot():
                with factory() as db:return signals(db,'northstar',environment='staging')
            def sample():
                while not stop.is_set():
                    try:samples.append({'rss':rss_bytes(),'queue_age':snapshot()['oldest_queued_action_age_seconds']})
                    except Exception as exc:errors.append(type(exc).__name__)
                    stop.wait(.05)
            monitoring=threading.Thread(target=sample,daemon=True)
            wall=time.perf_counter();cpu=time.process_time();monitoring.start()
            with ThreadPoolExecutor(max_workers=args.workers) as pool:submitted=list(pool.map(submit,range(args.actions)))
            # Deliberately withhold consumption to demonstrate queue-age detection.
            time.sleep(.15)
            stalled=snapshot()
            def drain(_):
                consumed=0
                deadline=time.monotonic()+30
                while True:
                    if time.monotonic()>deadline:raise RuntimeError('Bounded queue drain deadline exceeded')
                    if run_once(factory,settings,connector):
                        consumed+=1
                        continue
                    # A lost compare-and-set is not an empty queue. Keep the
                    # bounded worker alive while another queued action exists.
                    with factory() as db:
                        queued=db.scalar(select(Action.id).where(Action.status=='queued').limit(1))
                    if queued is None:break
                    time.sleep(.005)
                return consumed
            dispatch_start=time.perf_counter()
            with ThreadPoolExecutor(max_workers=args.workers) as pool:claims=list(pool.map(drain,range(args.workers)))
            dispatch_seconds=time.perf_counter()-dispatch_start
            elapsed=time.perf_counter()-wall;cpu_seconds=time.process_time()-cpu
            stop.set();monitoring.join(timeout=5)
            with factory() as db:
                actions=list(db.scalars(select(Action)))
                starts={event.action_id:event.created for event in db.scalars(select(Audit).where(Audit.event=='execution.started'))}
                assert len(actions)==args.actions and all(a.status=='verified' and a.attempts==1 for a in actions)
                assert len(starts)==args.actions and connector.count()==args.actions
                e2e=[(a.updated-a.created)*1000 for a in actions]
                waiting=[(starts[a.id]-a.created)*1000 for a in actions]
            # Fault probes are separate from measured successful throughput/errors.
            for i in range(2):submit(1000+i,'fail_before_commit');assert run_once(factory,settings,connector)
            unknown,_=submit(2000,'timeout_after_commit');assert run_once(factory,settings,connector)
            before_reconciliation=snapshot();effects_before=connector.count()
            replay,_=submit(2000,'timeout_after_commit');assert replay==unknown
            assert run_once(factory,settings,connector) is False
            with TestClient(app) as client:
                client.cookies.set('nexus_session',token)
                reconciled=client.post('/v1/actions/'+unknown+'/reconcile',headers={'X-CSRF-Token':csrf})
                assert reconciled.status_code==200 and reconciled.json()['status']=='verified'
            assert effects_before==connector.count()==args.actions+1
            expired,_=submit(3000)
            with factory.begin() as db:
                row=db.get(Action,expired);row.status='executing';row.lease_until=now()-1;row.attempts=1
            expired_signal=snapshot();assert expired_signal['expired_executing_claims']==1
            assert run_once(factory,settings,connector) is False
            assert connector.count()==args.actions+1
            after=snapshot();assert after['actions']['outcome_unknown']==1 and after['recent_execution_failures']==2
            with factory() as db:
                events=list(db.scalars(select(Audit.event).where(Audit.action_id==unknown)))
                assert events.count('execution.started')==events.count('execution.reconciled')==1
            report={'format':'nexus-bounded-workload-v1','passed':True,
                'source_revision':subprocess.check_output(['git','-c','safe.directory='+str(ROOT),'-C',str(ROOT),'rev-parse','HEAD'],text=True).strip(),
                'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                'environment':{'os':platform.system(),'python':platform.python_version(),'cpu_count':os.cpu_count()},
                'workload':{'actions':args.actions,'workers':args.workers,'payload':'synthetic purchase, below approval threshold','transport':'in-process TestClient, no HTTP network','database':'disposable SQLite'},
                'measurement':{'elapsed_seconds':round(elapsed,3),'dispatch_seconds':round(dispatch_seconds,3),
                    'throughput_actions_per_second':round(args.actions/elapsed,3),'dispatch_actions_per_second':round(args.actions/dispatch_seconds,3),
                    'submission_ms':percentiles([x[1] for x in submitted]),'end_to_end_ms':percentiles(e2e),'queue_wait_ms':percentiles(waiting),
                    'max_sampled_queue_age_seconds':max([stalled['oldest_queued_action_age_seconds']]+[s['queue_age'] for s in samples]),
                    'process_cpu_seconds':round(cpu_seconds,3),'process_cpu_percent_one_core':round(cpu_seconds/elapsed*100,2),
                    'sampled_peak_process_rss_bytes':max(s['rss'] for s in samples),'sample_count':len(samples),
                    'action_errors':0,'action_error_rate':0,'sampling_errors':errors,'worker_claim_counts':claims},
                'fault_probes':{'expected_failures':2,'timeout_after_effect_reconciled':True,'duplicate_replayed':False,
                    'effects_before_and_after_reconciliation':[effects_before,connector.count()],
                    'expired_claim_detected':True,'expired_claim_moved_to_unknown_without_replay':True,
                    'before_reconciliation':before_reconciliation,'expired_claim_signal':expired_signal,'after':after},
                'boundary':'Bounded local in-process synthetic workload, not load acceptance, network latency, multi-host scale, exactly-once delivery or real customer acceptance. CPU/RSS cover this process including threads; RSS sampling can miss peaks. Seed/auth setup and fault probes excluded from timed successful workload. Worker shutdown tested separately.'}
            assert samples and not errors
        finally:
            stop.set()
            app.state.engine.dispose()
    # A successful workload receipt also requires successful disposal and cleanup.
    report['cleanup_passed']=True
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'passed':True,'cleanup_passed':True,'actions':args.actions,'workers':args.workers,'measurement':report['measurement']}))

if __name__=='__main__':main()
