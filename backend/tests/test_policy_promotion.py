"""Disposable local target only; no live policy or infrastructure changes."""
import pytest
from sqlalchemy import select, func
from conftest import auth
from test_local_switching import prepare, current, headers, switch
from nexus.db import Policy, WorkbenchRun, WorkspaceEnvironment, EnvironmentAssignment
from nexus import policy_promotion as promotion

BASE = '/v1/environment-policy-promotions'
KEY = 'reviewed-policy-promotion-001'


def preview(ctx,target):
    return ctx['client'].post(BASE+'/preview',headers=headers(current(ctx)),json={'target_environment':target['key']})


def apply(ctx,source,key=KEY,**changes):
    body={'target_environment':source['target_environment'],'preview_digest':source['preview_digest'],
        'confirmation':'APPLY BUSINESS POLICY TO '+source['target_environment'],
        'reason':'Reviewed target limits and purchasing admission.',**changes}
    return ctx['client'].post(BASE,headers={**headers(current(ctx)),'Idempotency-Key':key},json=body)


def resolve(ctx,command,key=KEY):
    return ctx['client'].post(BASE+'/'+command,headers=headers(current(ctx)),json={'key':key})


def test_preview_and_apply_pin_versions_preserve_source_and_history_and_do_not_switch(ctx):
    target=prepare(ctx)
    before=current(ctx)
    response=preview(ctx,target)
    assert response.status_code==200,response.text
    source=response.json()
    assert source['enables_purchasing'] and source['raises_maximum'] and source['boundary_checks_passed']==4
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(Policy))==3
        assert db.scalar(select(func.count()).select_from(WorkbenchRun))==0
    assert apply(ctx,source,confirmation='yes').status_code==409
    result=apply(ctx,source)
    assert result.status_code==201,result.text
    receipt=result.json()
    assert receipt['status']=='applied' and receipt['target_policy_version']==2
    assert apply(ctx,source).json()['id']==receipt['id']
    assert apply(ctx,source,reason='A different review intent reason.').status_code==409
    assert resolve(ctx,'recover').json()['id']==receipt['id']
    assert resolve(ctx,'cancel').json()['status']=='applied'
    assert current(ctx)['runtime_context']==before['runtime_context']
    assert ctx['client'].get('/v1/workbench',headers=headers(current(ctx))).json()['runs']==[]
    with ctx['db']() as db:
        policies=list(db.scalars(select(Policy).where(Policy.org_id=='northstar')))
        staging=next(p for p in policies if p.env=='staging')
        old=next(p for p in policies if p.env==target['key'] and p.version==1)
        promoted=next(p for p in policies if p.env==target['key'] and p.version==2)
        assert staging.active and staging.version==1 and not old.active and old.maximum=='0.00'
        assert promoted.active and promoted.threshold==staging.threshold and promoted.maximum==staging.maximum
        assert len(policies)==3
    assert ctx['connector'].count()==0


@pytest.mark.parametrize('change',['source_policy','target_policy','target_version','membership','state'])
def test_apply_rechecks_current_policy_and_environment_bindings(ctx,change):
    target=prepare(ctx)
    source=preview(ctx,target).json()
    with ctx['db'].begin() as db:
        if change=='source_policy':db.scalar(select(Policy).where(Policy.org_id=='northstar',Policy.env=='staging')).threshold='1.00'
        if change=='target_policy':db.scalar(select(Policy).where(Policy.org_id=='northstar',Policy.env==target['key'])).maximum='1.00'
        if change=='target_version':db.get(WorkspaceEnvironment,('northstar',target['key'])).version+=1
        if change=='state':db.get(WorkspaceEnvironment,('northstar',target['key'])).state='suspended'
        if change=='membership':
            owner=current(ctx)['user']['id']
            db.delete(db.get(EnvironmentAssignment,(owner,'northstar',target['key'])))
    assert apply(ctx,source).status_code in (403,409)
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(Policy).where(Policy.org_id=='northstar',Policy.env==target['key']))==1


@pytest.mark.parametrize('kind',['neural_index_job','hybrid_search','alert_notification'])
def test_new_background_work_blocks_previously_reviewed_promotion(ctx,kind):
    target=prepare(ctx)
    source=preview(ctx,target).json()
    owner=current(ctx)['user']['id']
    with ctx['db'].begin() as db:
        db.add(WorkbenchRun(org_id='northstar',env=target['key'],author_id=owner,kind=kind,
            status='queued',duration_ms=0,result={}))
    assert apply(ctx,source).json()['error']['code']=='POLICY_PROMOTION_TARGET_BUSY'


def test_selected_target_session_and_non_staging_initiator_are_blocked(ctx):
    target=prepare(ctx)
    switch(ctx,target)
    assert preview(ctx,{'key':'staging'}).json()['error']['code']=='POLICY_PROMOTION_SOURCE'
    auth(ctx)  # New staging session; the earlier target session remains selected.
    assert preview(ctx,target).json()['error']['code']=='POLICY_PROMOTION_TARGET_BUSY'


def test_boundary_failure_and_invalid_source_leave_target_unchanged(ctx,monkeypatch):
    target=prepare(ctx)
    monkeypatch.setattr(promotion,'reference_policy',lambda *args:{'decision':'deny'})
    assert preview(ctx,target).json()['error']['code']=='POLICY_PROMOTION_CHECK_FAILED'
    with ctx['db']() as db:assert db.scalar(select(Policy).where(Policy.env==target['key'])).version==1


def test_cancel_fences_late_apply_and_is_recoverable(ctx):
    target=prepare(ctx)
    source=preview(ctx,target).json()
    cancelled=resolve(ctx,'cancel')
    assert cancelled.status_code==200 and cancelled.json()['status']=='cancelled'
    assert apply(ctx,source).json()['error']['code']=='POLICY_PROMOTION_CANCELLED'
    assert resolve(ctx,'recover').json()['id']==cancelled.json()['id']


def test_owner_csrf_target_and_local_reference_only_controls(ctx):
    target=prepare(ctx)
    assert ctx['client'].post(BASE+'/preview',json={'target_environment':target['key']}).status_code==403
    assert preview(ctx,{'key':'staging'}).status_code==422
    auth(ctx,'approver')
    assert preview(ctx,target).status_code==403
    auth(ctx)
    ctx['settings'].policy_mode='opa'
    assert preview(ctx,target).status_code==403


@pytest.mark.parametrize('invalid',['source_limits','multiple_active','inactive_newer'])
def test_invalid_policy_history_fails_before_mutation(ctx,invalid):
    target=prepare(ctx)
    with ctx['db'].begin() as db:
        if invalid=='source_limits':
            db.scalar(select(Policy).where(Policy.org_id=='northstar',Policy.env=='staging')).maximum='0.00'
        else:
            db.add(Policy(org_id='northstar',env=target['key'],version=2,threshold='0.00',maximum='1.00',active=1 if invalid=='multiple_active' else 0))
    assert preview(ctx,target).status_code==409


def test_promotion_receipt_requires_current_target_membership(ctx):
    target=prepare(ctx)
    receipt=apply(ctx,preview(ctx,target).json()).json()
    owner=current(ctx)['user']['id']
    with ctx['db'].begin() as db:db.delete(db.get(EnvironmentAssignment,(owner,'northstar',target['key'])))
    assert resolve(ctx,'recover').status_code==403
    assert receipt['target_policy_version']==2
