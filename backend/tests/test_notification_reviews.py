"""Disposable owner-reported investigations; no receiver requests are made."""
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
import pytest
from sqlalchemy import select, func
from conftest import auth
from nexus import notification_reviews as reviews
from nexus import alert_notifications as notices
from nexus.db import WorkbenchRun, Audit

BASE='/v1/alert-notification-reviews'
NOTE='Inspected the synthetic receiver record using the original event identifier.'


@pytest.fixture(autouse=True)
def fixed_clock(monkeypatch):
    monkeypatch.setattr(reviews,'now',lambda:1000000000)


def notice(ctx,status='unknown',age=600,claimed_age=None,org='northstar',env='staging'):
    _,author=auth(ctx)
    with ctx['db'].begin() as db:
        row=WorkbenchRun(org_id=org,env=env,author_id=author,kind=notices.NOTICE,status=status,duration_ms=12,
            created=reviews.now()-age,result={'policy_version':1,'sample_id':'synthetic-check',
                'payload':{'notification_id':'synthetic-id','workspace_id':org,'environment':env,'rules':[]},
                'note':'Original synthetic send reason.','key':'private-intent-hash','fingerprint':'private-request-hash'})
        if claimed_age is not None:row.result={**row.result,'claimed_at':reviews.now()-claimed_age}
        db.add(row);db.flush();return row.id


def detail(ctx,id):
    auth(ctx)
    response=ctx['client'].get(BASE,params={'notification_id':id})
    assert response.status_code==200,response.text
    return response.json()


def record(ctx,id,*,data=None,outcome='undetermined',key='notification-review-intent-001',role='owner'):
    data=data or detail(ctx,id)
    headers,_=auth(ctx,role);headers['Idempotency-Key']=key
    return ctx['client'].post(BASE,headers=headers,json={'notification_id':id,
        'expected_snapshot':data['snapshot'],'expected_review_version':data['latest_version'],
        'outcome':outcome,'reference':'SYNTHETIC-TICKET-001','note':NOTE})


def test_read_and_owner_report_preserve_transport_and_are_not_verified_delivery(ctx):
    id=notice(ctx)
    with ctx['db']() as db:
        row=db.get(WorkbenchRun,id);before=(row.status,deepcopy(row.result),row.duration_ms)
    data=detail(ctx,id)
    assert data['reviewable'] and data['latest_version']==0 and not data['latest']
    with ctx['db']() as db:assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind==reviews.KIND))==0
    response=record(ctx,id,data=data,outcome='reported_received')
    assert response.status_code==201,response.text
    report=response.json()
    assert report['status']=='recorded' and report['transport_status']=='unknown'
    assert report['outcome']=='reported_received' and report['version']==1 and not report['stale']
    assert 'independently verified' in report['boundary']
    assert 'private-intent-hash' not in response.text and 'fingerprint' not in report and 'source_snapshot' not in report
    with ctx['db']() as db:
        row=db.get(WorkbenchRun,id)
        assert (row.status,row.result,row.duration_ms)==before
        assert NOTE not in str([event.detail for event in db.scalars(select(Audit))])
    assert report['id'] not in str(ctx['client'].get('/v1/workbench').json()['runs'])


def test_corrections_append_revisions_and_old_intent_replay_does_not_replace_latest(ctx):
    id=notice(ctx);initial=detail(ctx,id)
    first=record(ctx,id,data=initial).json()
    next_view=detail(ctx,id)
    second=record(ctx,id,data=next_view,outcome='reported_not_received',key='notification-review-intent-002').json()
    assert second['version']==2 and second['previous_review_id']==first['id']
    assert record(ctx,id,data=initial).json()['id']==first['id']
    assert record(ctx,id,data=initial,outcome='reported_received').status_code==409
    assert detail(ctx,id)['latest']['id']==second['id']
    history=ctx['client'].get(BASE+'/history',params={'notification_id':id}).json()['items']
    assert len(history)==2 and {r['outcome'] for r in history}=={'undetermined','reported_not_received'}


def test_transport_settlement_marks_old_pending_review_stale(ctx):
    id=notice(ctx,status='pending',claimed_age=301)
    first=record(ctx,id).json();assert first['transport_status']=='pending' and not first['stale']
    with ctx['db'].begin() as db:
        row=db.get(WorkbenchRun,id);row.status='accepted';row.result={**row.result,'settled_at':reviews.now()}
    current=detail(ctx,id)
    assert current['latest']['stale'] and not current['reviewable']
    headers,_=auth(ctx)
    receipt=ctx['client'].post(BASE+'/recover',headers=headers,json={'key':'notification-review-intent-001'}).json()
    assert receipt['id']==first['id'] and receipt['stale']


@pytest.mark.parametrize('status,age,claimed_age,allowed',[
    ('pending',600,299,False),('pending',300,None,True),('pending',600,300,True),
    ('pending',600,-10,False),('accepted',600,None,False),('queued',600,None,False),('cancelled',600,None,False),
])
def test_review_eligibility_uses_actual_claim_age_and_excludes_settled_or_unsent_intents(ctx,status,age,claimed_age,allowed):
    id=notice(ctx,status=status,age=age,claimed_age=claimed_age)
    data=detail(ctx,id)
    assert data['reviewable'] is allowed
    assert record(ctx,id,data=data).status_code==(201 if allowed else 409)


def test_stale_transport_snapshot_and_review_version_prevent_unreviewed_write(ctx):
    id=notice(ctx);old=detail(ctx,id)
    with ctx['db'].begin() as db:
        row=db.get(WorkbenchRun,id);row.result={**row.result,'settled_at':reviews.now()}
    assert record(ctx,id,data=old).json()['error']['code']=='NOTIFICATION_REVIEW_SOURCE_CHANGED'
    current=detail(ctx,id)
    assert record(ctx,id,data=current).status_code==201
    response=record(ctx,id,data=current,key='notification-review-stale-002')
    assert response.status_code==409 and response.json()['error']['code']=='STALE_VERSION'


@pytest.mark.parametrize('role',['approver','auditor'])
def test_owner_permission_required_for_inventory_history_and_record(ctx,role):
    id=notice(ctx);data=detail(ctx,id)
    assert record(ctx,id,data=data,role=role).status_code==403
    assert ctx['client'].get(BASE,params={'notification_id':id}).status_code==403
    assert ctx['client'].get(BASE+'/history').status_code==403


def test_scope_csrf_recovery_and_revocation_boundaries(ctx):
    from test_runtime_context import revoke
    id=notice(ctx);record(ctx,id)
    headers,_=auth(ctx,org='other')
    assert ctx['client'].get(BASE,params={'notification_id':id}).status_code==404
    assert ctx['client'].get(BASE+'/history').json()['items']==[]
    assert ctx['client'].post(BASE+'/recover',headers=headers,json={'key':'notification-review-intent-001'}).status_code==404
    headers,owner=auth(ctx)
    assert ctx['client'].post(BASE+'/recover',json={'key':'notification-review-intent-001'}).status_code==403
    revoke(ctx,owner)
    assert ctx['client'].get(BASE+'/history').status_code==403
    assert ctx['client'].post(BASE+'/recover',headers=headers,json={'key':'notification-review-intent-001'}).status_code==403


def test_capacity_preserves_original_transport_and_all_prior_reports(ctx):
    id=notice(ctx)
    with ctx['db'].begin() as db:
        for _ in range(200):
            db.add(WorkbenchRun(org_id='northstar',env='staging',author_id='synthetic',kind=reviews.KIND,status='recorded',duration_ms=0,result={'notification_id':'other-synthetic-call'}))
    response=record(ctx,id)
    assert response.status_code==429
    with ctx['db']() as db:
        assert db.get(WorkbenchRun,id).status=='unknown'
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind==reviews.KIND))==200


def test_concurrent_reports_cannot_create_duplicate_review_versions(ctx):
    id=notice(ctx);data=detail(ctx,id);headers,_=auth(ctx)
    body={'notification_id':id,'expected_snapshot':data['snapshot'],'expected_review_version':0,
        'outcome':'undetermined','reference':'SYNTHETIC-TICKET-001','note':NOTE}
    def submit(index):
        return ctx['client'].post(BASE,headers={**headers,'Idempotency-Key':'concurrent-review-intent-'+str(index)},json=body).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(submit,range(2)))
    assert sorted(results)==[201,409]
    assert detail(ctx,id)['latest_version']==1


@pytest.mark.parametrize('patch',[{'outcome':'verified_received'},{'expected_review_version':True},{'expected_snapshot':'unreviewed'},{'reference':'private\nreference'}])
def test_invalid_assertions_or_snapshot_fields_do_not_record_a_review(ctx,patch):
    id=notice(ctx);data=detail(ctx,id);headers,_=auth(ctx);headers['Idempotency-Key']='invalid-review-intent-001'
    body={'notification_id':id,'expected_snapshot':data['snapshot'],'expected_review_version':0,
        'outcome':'undetermined','reference':'SYNTHETIC-TICKET-001','note':NOTE,**patch}
    assert ctx['client'].post(BASE,headers=headers,json=body).status_code==422
    assert detail(ctx,id)['latest_version']==0
