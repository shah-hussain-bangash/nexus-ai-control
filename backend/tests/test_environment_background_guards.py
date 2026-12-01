"""Lifecycle checks for newer work types; all records are disposable fixtures."""
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
from threading import Event
import json
import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from conftest import auth
from test_environment_runtime import inventory, control
from test_local_switching import prepare, switch, headers
from test_alert_routing import configured
from nexus.db import WorkbenchRun, IngestionJob, WorkspaceEnvironment, InferenceCall
from nexus import operational_monitor as monitor
from nexus import alert_routing as routing


def work(ctx,kind,status,org='northstar',env='production'):
    with ctx['db'].begin() as db:
        row=WorkbenchRun(org_id=org,env=env,author_id='synthetic',kind=kind,status=status,duration_ms=0,result={})
        db.add(row);db.flush();return row.id


@pytest.mark.parametrize('kind,status,key',[
    ('neural_index_job','queued','neural_index_jobs'),('neural_index_job','processing','neural_index_jobs'),
    ('neural_index_job','paused','neural_index_jobs'),('neural_index_job','interrupted','neural_index_jobs'),
    ('neural_index_job','future-state','neural_index_jobs'),
    ('alert_notification','queued','alert_notifications'),('alert_notification','pending','alert_notifications'),
    ('alert_notification','unknown','alert_notifications'),('alert_notification','future-state','alert_notifications'),
    ('hybrid_search','processing','retrieval_operations'),('neural_index_build','processing','retrieval_operations'),
    ('neural_index_build','future-state','retrieval_operations'),
])
def test_new_unfinished_work_blocks_pause_and_preserves_records(ctx,kind,status,key):
    prepare(ctx);id=work(ctx,kind,status);row=inventory(ctx)
    response=control(ctx,row)
    assert response.status_code==409,response.text
    assert response.json()['error']['code']=='ENVIRONMENT_BUSY' and row['unfinished_work'][key]==1
    with ctx['db']() as db:
        assert db.get(WorkspaceEnvironment,('northstar','production')).state=='active'
        assert db.get(WorkbenchRun,id).status==status


def test_terminal_history_and_collection_metadata_do_not_block_idle_pause(ctx):
    prepare(ctx)
    for kind,states in [('neural_index_job',('completed','failed','cancelled')),
        ('hybrid_search',('completed','failed','interrupted')),('neural_index_build',('completed','failed','interrupted')),
        ('alert_notification',('accepted','cancelled')),('neural_index_collection',('collection',)),
        ('automatic_alert_route',('active',)),('inference_service_objective_policy',('active',))]:
        for state in states:work(ctx,kind,state)
    row=inventory(ctx)
    assert not any(row['unfinished_work'].values())
    assert control(ctx,row).status_code==200


def test_completed_indexed_intake_is_terminal_and_not_deleted(ctx):
    prepare(ctx)
    with ctx['db'].begin() as db:
        row=IngestionJob(org_id='northstar',env='production',author_id='synthetic',title='Retained source',filename='source.csv',format='csv',
            language='English',original_sha256='synthetic',original_bytes=1,idem_key='indexed-source-test',request_digest='synthetic',status='indexed')
        db.add(row);db.flush();id=row.id
    target=inventory(ctx)
    assert target['unfinished_work']['ingestion_jobs']==0
    assert control(ctx,target).status_code==200
    with ctx['db']() as db:assert db.get(IngestionJob,id).status=='indexed'


def test_new_busy_counts_are_target_scoped_and_cannot_be_overridden_by_owner_reports(ctx):
    prepare(ctx)
    work(ctx,'neural_index_job','queued',env='staging')
    work(ctx,'alert_notification','pending',org='other')
    row=inventory(ctx);assert not any(row['unfinished_work'].values())
    id=work(ctx,'alert_notification','unknown')
    work(ctx,'alert_delivery_review','recorded')
    row=inventory(ctx)
    assert row['unfinished_work']['alert_notifications']==1 and control(ctx,row).status_code==409


def test_retire_rechecks_new_work_in_suspended_legacy_state(ctx):
    prepare(ctx);assert control(ctx,inventory(ctx)).status_code==200
    work(ctx,'neural_index_job','paused')
    response=control(ctx,inventory(ctx),'retire',confirmation_key='production')
    assert response.status_code==409 and response.json()['error']['code']=='ENVIRONMENT_BUSY'
    with ctx['db']() as db:assert db.get(WorkspaceEnvironment,('northstar','production')).state=='suspended'


@pytest.mark.parametrize('state',['suspended','retired','archived','prepared'])
def test_inactive_environment_workers_leave_existing_records_unchanged(ctx,configured,state):
    clock,sent=configured
    assert monitor.run_monitor_once(ctx['db'],ctx['settings'],'northstar','staging')['sampled']
    with ctx['db'].begin() as db:
        db.get(WorkspaceEnvironment,('northstar','staging')).state=state
        before={row.id:(row.status,deepcopy(row.result)) for row in db.scalars(select(WorkbenchRun))}
    clock[0]+=60
    assert monitor.run_monitor_once(ctx['db'],ctx['settings'],'northstar','staging')=={'status':'environment_unavailable','sampled':False}
    assert routing.run_delivery_once(ctx['db'],ctx['settings'],'northstar','staging',transport=ctx['app'].state.alert_notification_transport)=={'status':'environment_unavailable','attempted':False}
    with ctx['db']() as db:
        assert {row.id:(row.status,row.result) for row in db.scalars(select(WorkbenchRun))}==before
    assert not sent


def test_actual_inflight_mock_notification_blocks_pause_until_transport_finishes(ctx,monkeypatch):
    target=prepare(ctx);prod=switch(ctx,target)
    settings=ctx['settings'];settings.alert_webhook_enabled=1
    settings.alert_webhook_url='https://alerts.synthetic.invalid/nexus';settings.alert_webhook_host='alerts.synthetic.invalid'
    settings.alert_webhook_workspace='northstar';settings.alert_webhook_environment='production'
    monkeypatch.setenv('NEXUS_ALERT_WEBHOOK_KEY','synthetic-lifecycle-signing-key-'+'x'*32)
    h=headers(prod)
    response=ctx['client'].put('/v1/operational-alerts/policy',headers={**h,'Idempotency-Key':'lifecycle-alert-policy-001'},json={
        'expected_version':0,'rules':[{'metric':'unknown_inference_count','enabled':True,'severity':'critical','threshold':1}],
        'note':'Reviewed synthetic alert for lifecycle concurrency.'})
    assert response.status_code==201,response.text
    with ctx['db'].begin() as db:
        source=InferenceCall(org_id='northstar',env='production',author_id=prod['user']['id'],asset_id='synthetic',asset_version=1,
            period='2026-11',key_hash='lifecycle-notification-source',request_hash='synthetic',status='unknown',reserved=0,input_rate='0',output_rate='0')
        db.add(source);db.flush();source_id=source.id
    sample=ctx['client'].post('/v1/operational-alerts/sample',headers={**h,'Idempotency-Key':'lifecycle-alert-sample-001'},json={'expected_version':1,'note':'Recorded a synthetic firing check for lifecycle testing.'})
    assert sample.status_code==201,sample.text
    with ctx['db'].begin() as db:db.get(InferenceCall,source_id).status='completed'
    profile=ctx['client'].get('/v1/alert-notifications',headers=h)
    assert profile.status_code==200,profile.text
    binding=profile.json()['receiver']['destination_binding']
    response=ctx['client'].put('/v1/alert-notifications/policy',headers={**h,'Idempotency-Key':'lifecycle-delivery-policy-001'},json={
        'expected_version':0,'enabled':True,'expected_destination_binding':binding,'note':'Reviewed mock receiver for lifecycle test.'})
    assert response.status_code==201,response.text
    production_cookie=ctx['client'].cookies.get('nexus_session')
    auth(ctx);target=inventory(ctx)
    entered,release=Event(),Event()
    attempts=[]
    def receiver(request):
        attempts.append(request);entered.set()
        if not release.wait(10):raise RuntimeError('Synthetic receiver release timed out.')
        payload=json.loads(request.content)
        return httpx.Response(202,json={**{key:payload[key] for key in ('notification_id','workspace_id','environment')},'status':'accepted'})
    ctx['app'].state.alert_notification_transport=httpx.MockTransport(receiver)
    def send():
        with TestClient(ctx['app']) as client:
            client.cookies.set('nexus_session',production_cookie)
            return client.post('/v1/alert-notifications/send',headers={**h,'Idempotency-Key':'lifecycle-inflight-notification-001'},json={
                'expected_version':1,'sample_id':sample.json()['id'],'note':'Explicit synthetic send held during pause review.'})
    with ThreadPoolExecutor(max_workers=1) as pool:
        future=pool.submit(send)
        try:
            assert entered.wait(10)
            paused=control(ctx,target)
            assert paused.status_code==409 and paused.json()['error']['code']=='ENVIRONMENT_BUSY'
            assert inventory(ctx)['unfinished_work']['alert_notifications']==1
        finally:release.set()
        assert future.result().status_code==201
    assert len(attempts)==1
    with ctx['db']() as db:assert db.get(WorkspaceEnvironment,('northstar','production')).state=='active'
