"""Run API/auth/uncertain-effect acceptance inside a disposable constrained image."""
import argparse,hashlib,json,secrets,subprocess
from pathlib import Path

PROBE=r'''
import json,os,platform,secrets,ssl,sqlite3,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy import select
from nexus.app import create_app
from nexus.config import Settings
from nexus.cli import seed
from nexus.db import Action,Agent,Tool,Audit,migrate
from nexus.worker import run_once
checks=[]
def check(name,condition):
    checks.append({'name':name,'passed':bool(condition)})
    if not condition:raise RuntimeError(name)
with tempfile.TemporaryDirectory(prefix='nexus-image-') as directory:
    root=Path(directory);password=secrets.token_urlsafe(32)
    settings=Settings(database_url='sqlite:///'+(root/'control.db').as_posix(),mock_database=str(root/'business.db'),
        secret=secrets.token_urlsafe(48),agent_secret=secrets.token_urlsafe(48),frontend_dir='/app/frontend/dist')
    app=create_app(settings);migrate(app.state.engine,app.state.factory);seed(app.state.factory,password)
    check('nonroot_uid',os.getuid()==10001)
    with TestClient(app) as requester,TestClient(app) as reviewer:
        check('schema12_ready',requester.get('/health/ready').json()['schema_version']==12)
        check('built_portal',requester.get('/').status_code==200)
        check('anonymous_denied',requester.get('/v1/me').status_code==401)
        owner=requester.post('/auth/local/login',json={'email':'owner@nexus.local','password':password})
        check('password_session_login',owner.status_code==200)
        owner_headers={'X-CSRF-Token':owner.json()['csrf'],'Idempotency-Key':'image-purchase-0001'}
        with app.state.factory() as db:
            agent=db.scalar(select(Agent).where(Agent.name=='Procurement Atlas'));tool=db.scalar(select(Tool).where(Tool.kind=='purchase'))
            body={'agent_id':agent.id,'tool_id':tool.id,'request':{'action':'purchase:create','resource':'purchase_requests',
                'arguments':{'supplier_id':'SUP-DEMO-104','amount':'12500.00','currency':'USD','purpose':'Disposable image contract'}}}
        response=requester.post('/v1/console/actions',headers=owner_headers,json=body)
        check('approval_required',response.status_code==202 and response.json()['status']=='awaiting_approval')
        action_id=response.json()['id']
        approval=requester.get('/v1/approvals').json()[0]
        decision={'decision':'approve','expected_version':approval['version'],'request_hash':approval['payload_hash'],'comment':'Independent synthetic image review'}
        check('self_approval_denied',requester.post('/v1/approvals/'+approval['id']+'/decision',headers=owner_headers,json=decision).status_code==403)
        independent=reviewer.post('/auth/local/login',json={'email':'reviewer@nexus.local','password':password})
        check('independent_reviewer_login',independent.status_code==200)
        check('independent_approval',reviewer.post('/v1/approvals/'+approval['id']+'/decision',headers={'X-CSRF-Token':independent.json()['csrf']},json=decision).status_code==200)
        check('approved_dispatch',run_once(app.state.factory,settings,app.state.connector))
        with app.state.factory() as db:
            check('approved_result_verified',db.get(Action,action_id).status=='verified')
            events=list(db.scalars(select(Audit.event).where(Audit.action_id==action_id)))
            check('dispatch_and_result_audited','execution.started' in events and 'execution.verified' in events)
        check('one_synthetic_effect',app.state.connector.count()==1)
        body['request']['arguments']['amount']='3000.00';body['request']['simulation']='timeout_after_commit'
        owner_headers['Idempotency-Key']='image-timeout-0001'
        uncertain=requester.post('/v1/console/actions',headers=owner_headers,json=body)
        check('uncertain_submission',uncertain.status_code==202)
        unknown_id=uncertain.json()['id'];run_once(app.state.factory,settings,app.state.connector)
        with app.state.factory() as db:check('timeout_after_effect_unknown',db.get(Action,unknown_id).status=='outcome_unknown')
    app.state.engine.dispose()
    recovered=create_app(settings)
    with TestClient(recovered) as client,TestClient(recovered) as auditor:
        check('restart_ready',client.get('/health/ready').status_code==200)
        logged_in=client.post('/auth/local/login',json={'email':'owner@nexus.local','password':password})
        check('restart_credentials_usable',logged_in.status_code==200)
        check('restart_does_not_replay',run_once(recovered.state.factory,settings,recovered.state.connector) is False and recovered.state.connector.count()==2)
        audited=auditor.post('/auth/local/login',json={'email':'auditor@nexus.local','password':password})
        check('auditor_cannot_reconcile',auditor.post('/v1/actions/'+unknown_id+'/reconcile',headers={'X-CSRF-Token':audited.json()['csrf']}).status_code==403)
        result=client.post('/v1/actions/'+unknown_id+'/reconcile',headers={'X-CSRF-Token':logged_in.json()['csrf']})
        check('reconciliation_verified',result.status_code==200 and result.json()['status']=='verified')
        check('reconciliation_no_new_effect',recovered.state.connector.count()==2)
    recovered.state.engine.dispose()
print(json.dumps({'passed':True,'checks':checks,'python':platform.python_version(),'openssl':ssl.OPENSSL_VERSION,'sqlite':sqlite3.sqlite_version,
    'scope':'Constrained image, disposable SQLite and synthetic purchases; in-process normal API, real image runtime libraries; not customer/TLS deployment acceptance.'}))
'''

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--image',required=True);parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    if args.output.exists():parser.error('Choose a new output receipt')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    actual=subprocess.check_output(['docker','image','inspect',args.image,'--format','{{.Id}}'],text=True).strip()
    token=secrets.token_hex(16)
    container='nexus-governed-probe-'+token
    timed_out=False
    try:
        try:
            result=subprocess.run(['docker','run','--rm','--name',container,'--label','io.nexus.verification='+token,
                '-i','--network','none','--read-only','--cap-drop','ALL',
                '--security-opt','no-new-privileges','--tmpfs','/tmp:rw,noexec,nosuid,size=128m','--memory','512m','--cpus','1',
                '--entrypoint','python',actual,'-'],input=PROBE,capture_output=True,encoding='utf-8',errors='replace',timeout=120)
        except subprocess.TimeoutExpired:
            timed_out=True
    finally:
        # Killing the Docker client on timeout does not stop its daemon-owned container.
        # A matching random ownership label is required before removing anything.
        inspection=subprocess.run(['docker','container','inspect',container,'--format','{{json .Config.Labels}}'],
            capture_output=True,encoding='utf-8',errors='replace',timeout=10)
        if inspection.returncode==0:
            if json.loads(inspection.stdout).get('io.nexus.verification')!=token:
                raise SystemExit('Probe ownership could not be confirmed; no container was removed')
            removed=subprocess.run(['docker','container','rm','--force',container],capture_output=True,timeout=15)
            if removed.returncode:raise SystemExit('Owned probe cleanup failed; no pass receipt written')
        elif inspection.returncode!=1 or 'No such container' not in inspection.stderr:
            raise SystemExit('Probe cleanup could not be verified; no pass receipt written')
    if timed_out:raise SystemExit('Image probe exceeded120 seconds; owned container cleanup completed; no pass receipt written')
    if result.returncode:
        log=args.output.with_name(args.output.stem+'.'+token+'.private.log')
        with log.open('x',encoding='utf-8') as stream:stream.write(result.stdout+result.stderr)
        raise SystemExit('Image acceptance failed; inspect private log, no pass receipt written')
    report=json.loads(result.stdout.strip().splitlines()[-1]);assert report['passed']
    report['image_id']=actual;report['probe_sha256']=hashlib.sha256(PROBE.encode()).hexdigest()
    report['owned_container_cleanup_verified']=True
    with args.output.open('x',encoding='utf-8') as stream:stream.write(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'passed':True,'checks':len(report['checks']),'image_id':actual,'python':report['python'],'openssl':report['openssl']}))

if __name__=='__main__':main()
