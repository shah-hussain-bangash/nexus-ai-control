"""Run the original three optional tests with an owned loopback OPA fixture."""
import hashlib,json,os,socket,subprocess,time
from pathlib import Path
import httpx,pytest
from sqlalchemy import select
from conftest import ctx as base_ctx
from nexus.db import Action,Approval,Audit
from test_opa_integration import test_real_opa_governs_http_action

@pytest.fixture
def ctx(base_ctx,request,record_testsuite_property):
    yield base_ctx
    amount=request.node.callspec.params['amount'];decision=request.node.callspec.params['decision']
    with base_ctx['db']() as db:
        rows=list(db.scalars(select(Action)));assert len(rows)==1;row=rows[0]
        assert row.decision==decision and row.status=={'allow':'queued','require_approval':'awaiting_approval','deny':'denied'}[decision] and row.attempts==0
        approvals=list(db.scalars(select(Approval)));assert len(approvals)==(1 if decision=='require_approval' else 0)
        if approvals:assert approvals[0].status=='pending' and approvals[0].payload_hash==row.payload_hash and approvals[0].approver_id is None
        events=[x.event for x in db.scalars(select(Audit).where(Audit.action_id==row.id))]
        assert events.count('policy.'+decision)==1 and 'execution.started' not in events
        record=dict(amount=amount,decision=decision,status=row.status,attempts=row.attempts,policy_version=row.policy_version,payload_hash=row.payload_hash,envelope=row.envelope,approval_status=approvals[0].status if approvals else None,audit_events=events,receiver_effects=base_ctx['connector'].count(),scope='Original source test body unchanged;real loopback OPA HTTP decision;no worker dispatch or end-to-end purchase claimed.')
        assert record['receiver_effects']==0
        record_testsuite_property('live_opa.case.'+decision,json.dumps(record,sort_keys=True))

@pytest.fixture
def live_opa(record_testsuite_property):
    executable=Path(os.environ['OPA_BIN']).resolve();root=Path(os.environ['NEXUS_TEST_CHECKOUT']).resolve();policies=root/'policies'
    assert hashlib.sha256(executable.read_bytes()).hexdigest()=='100c670c28844018c8f5ed90e9fed4866f39eb03c79be59426dfd54ad79c9fc3'
    with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    command=[str(executable),'run','--server','--disable-telemetry','--addr','127.0.0.1:'+str(port),str(policies)]
    started=time.monotonic();process=subprocess.Popen(command,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
    ready=False
    try:
        for _ in range(100):
            assert process.poll() is None,'Owned OPA exited before health readiness'
            try:
                with httpx.Client(trust_env=False,timeout=.2) as client:ready=client.get('http://127.0.0.1:'+str(port)+'/health').status_code==200
                if ready:break
            except httpx.HTTPError:pass
            time.sleep(.05)
        assert ready,'Owned OPA did not become ready in the bounded fixture'
        yield 'http://127.0.0.1:'+str(port)+'/v1/data/nexus/decision'
    finally:
        if process.poll() is None:process.terminate()
        process.wait(timeout=10)
        record_testsuite_property('live_opa.process.'+str(port),json.dumps(dict(ready=ready,owned_direct_process_exited=process.poll() is not None,loopback_only=True,telemetry_disabled=True,elapsed_seconds=round(time.monotonic()-started,6),binary_sha256=hashlib.sha256(executable.read_bytes()).hexdigest()),sort_keys=True))
