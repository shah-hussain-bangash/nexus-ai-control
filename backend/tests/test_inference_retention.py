"""Disposable completed-answer removal; accounting and intent replay survive."""
import copy
import pytest
from sqlalchemy import select, func
from conftest import auth
from test_inference import setup as setup_inference
from nexus.db import InferenceCall, InferenceBudget, WorkbenchRun, Audit
from nexus import inference_retention as retention

BASE = '/v1/inference-answer-retention'
NOTE = 'Reviewed synthetic stored-answer retention.'
STAMP = 1000000000


def save(ctx, version=0, enabled=True, days=30, key='answer-retention-policy-0001', role='owner'):
    headers, _ = auth(ctx, role); headers['Idempotency-Key'] = key
    return ctx['client'].put(BASE+'/policy', headers=headers, json={
        'expected_version': version, 'enabled': enabled, 'minimum_age_days': days, 'note': NOTE})


def preview(ctx, version=1, key='answer-retention-preview-0001'):
    headers, _ = auth(ctx); headers['Idempotency-Key'] = key
    return ctx['client'].post(BASE+'/plans', headers=headers, json={'expected_version': version, 'note': NOTE})


def apply(ctx, plan, version=1, confirmation=retention.CONFIRM):
    headers, _ = auth(ctx)
    return ctx['client'].post(BASE+'/plans/'+plan['id']+'/apply', headers=headers, json={
        'expected_version': version, 'confirmation': confirmation, 'note': NOTE})


def hold(ctx, id, held=True, version=0):
    headers, _ = auth(ctx)
    return ctx['client'].put(BASE+'/holds/'+id, headers=headers, json={
        'expected_version': version, 'held': held, 'note': NOTE})


def call(ctx, *, age=31, status='completed', org='northstar', env='staging', marker='PRIVATE-ANSWER'):
    _, author = auth(ctx)
    with ctx['db'].begin() as db:
        row = InferenceCall(org_id=org, env=env, author_id=author, asset_id='model-test', asset_version=1,
            period='2001-08', key_hash='key-'+str(db.scalar(select(func.count()).select_from(InferenceCall))),
            request_hash='synthetic', created=STAMP-age*86400, status=status, reserved=80, charged=24,
            input_rate='1', output_rate='3', input_tokens=12, output_tokens=4,
            result={'answer': marker, 'citations': [{'text':'PRIVATE-EXCERPT'}],
                    'provider_request_id':'provider-test', 'spend_control':{'policy_version':2}})
        db.add(row); db.flush(); return row.id


@pytest.fixture(autouse=True)
def clock(monkeypatch):
    monkeypatch.setattr(retention, 'now', lambda: STAMP)


def test_default_disabled_and_preview_read_are_not_deletion(ctx):
    id = call(ctx)
    auth(ctx)
    data = ctx['client'].get(BASE).json()
    assert data['policy']['version'] == 0 and not data['policy']['enabled']
    assert not data['items'][0]['eligible'] and 'PRIVATE-' not in str(data)
    assert preview(ctx, version=0).json()['error']['code'] == 'ANSWER_RETENTION_DISABLED'
    with ctx['db']() as db:
        assert db.get(InferenceCall,id).result['answer'] == 'PRIVATE-ANSWER'
        assert db.scalar(select(func.count()).select_from(WorkbenchRun)) == 0


def test_preview_apply_removes_only_answer_and_citations_with_tombstone(ctx):
    id = call(ctx)
    with ctx['db']() as db:
        before = copy.deepcopy(db.get(InferenceCall,id).__dict__)
    assert save(ctx).status_code == 201
    plan = preview(ctx).json()
    assert [target['id'] for target in plan['targets']] == [id]
    assert 'PRIVATE-' not in str(plan) and 'payload_sha256' not in str(plan)
    with ctx['db']() as db: assert 'answer' in db.get(InferenceCall,id).result
    result = apply(ctx,plan)
    assert result.status_code == 200 and result.json()['removed_count'] == 1, result.text
    assert apply(ctx,plan).json()['removed_count'] == 1
    assert apply(ctx,plan,confirmation='different').status_code == 409
    with ctx['db']() as db:
        row = db.get(InferenceCall,id)
        assert 'answer' not in row.result and 'citations' not in row.result
        assert row.result['answer_retention'] == {'removed_at':STAMP,'plan_id':plan['id']}
        assert row.result['provider_request_id'] == 'provider-test' and row.result['spend_control'] == {'policy_version':2}
        for key in ('id','key_hash','request_hash','asset_id','asset_version','period','status','created','reserved','charged','input_tokens','output_tokens','input_rate','output_rate'):
            assert getattr(row,key) == before[key]
        assert 'PRIVATE-' not in str([entry.detail for entry in db.scalars(select(Audit))])
    assert ctx['client'].get(BASE).json()['items'] == []


def test_actual_inference_replay_recovery_and_history_never_redispatch_after_removal(ctx,monkeypatch):
    headers, body, sent = setup_inference(ctx,monkeypatch)
    first = ctx['client'].post('/v1/inference',headers=headers,json=body).json()
    with ctx['db'].begin() as db:
        row = db.get(InferenceCall,first['id'])
        row.created = STAMP-31*86400
        row.result = {**row.result, 'evidence_source':'document_library',
                      'citations':[{'source_kind':'document_library','text':'PRIVATE-EXCERPT'}]}
    assert save(ctx).status_code == 201
    plan = preview(ctx).json(); assert apply(ctx,plan).status_code == 200
    headers, _ = auth(ctx); headers['Idempotency-Key']='inference-request-0001'
    replay = ctx['client'].post('/v1/inference',headers=headers,json=body)
    assert replay.status_code == 200 and replay.json()['id'] == first['id'], replay.text
    assert replay.json()['result']['answer_removed'] and 'owner-reviewed retention' in replay.json()['result']['message']
    recovered = ctx['client'].post('/v1/inference/recover',headers=headers,json={'key':'inference-request-0001'}).json()
    assert recovered['result']['answer_removed'] and len(sent) == 1
    runtime = ctx['client'].get('/v1/runtime').json()
    assert runtime['spent_micro_usd'] == 24 and runtime['held_micro_usd'] == 0
    assert runtime['calls'][0]['result']['answer_removed']
    history = ctx['client'].get('/v1/inference-calls').json()
    assert 'Synthetic verified transport answer' not in str(history) and 'PRIVATE-EXCERPT' not in str(history)
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(InferenceCall)) == 1
        assert db.scalar(select(InferenceBudget.spent)) == 24


def test_age_status_scope_and_hold_boundaries(ctx):
    exact = call(ctx,age=30)
    held = call(ctx)
    young = call(ctx,age=29)
    unresolved = [call(ctx,status=status) for status in ('pending','unknown','reconciled')]
    foreign = [call(ctx,org='other'),call(ctx,env='development')]
    assert save(ctx).status_code == 201
    assert hold(ctx,held).status_code == 200
    plan = preview(ctx).json()
    assert [row['id'] for row in plan['targets']] == [exact]
    assert apply(ctx,plan).status_code == 200
    with ctx['db']() as db:
        for id in [held,young,*unresolved,*foreign]:
            assert 'answer' in db.get(InferenceCall,id).result


@pytest.mark.parametrize('change',['payload','hold','status','policy','expiry'])
def test_changed_or_expired_preview_removes_nothing(ctx,monkeypatch,change):
    first, second = call(ctx),call(ctx)
    save(ctx); plan = preview(ctx).json()
    if change == 'hold':
        assert hold(ctx,first).status_code == 200
    elif change == 'policy':
        assert save(ctx,version=1,days=31,key='answer-retention-policy-0002').status_code == 201
    elif change == 'expiry':
        monkeypatch.setattr(retention,'now',lambda:STAMP+900)
    else:
        with ctx['db'].begin() as db:
            row = db.get(InferenceCall,second)
            if change == 'payload':row.result={**row.result,'answer':'CHANGED-PRIVATE-ANSWER'}
            else:row.status='unknown'
    result=apply(ctx,plan)
    assert result.status_code == 409,result.text
    with ctx['db']() as db:
        assert all('answer' in db.get(InferenceCall,id).result for id in (first,second))
        assert db.get(WorkbenchRun,plan['id']).status == 'previewed'


def test_hold_versions_and_release_invalidate_earlier_preview(ctx):
    id=call(ctx);save(ctx)
    assert hold(ctx,id).status_code == 200
    assert preview(ctx).json()['targets'] == []
    assert hold(ctx,id,False,version=0).status_code == 409
    assert hold(ctx,id,False,version=1).status_code == 200
    plan=preview(ctx,key='answer-retention-preview-0002').json()
    assert len(plan['targets']) == 1
    assert hold(ctx,id,True,version=2).status_code == 200
    assert hold(ctx,id,False,version=3).status_code == 200
    assert apply(ctx,plan).json()['error']['code'] == 'ANSWER_RETENTION_PLAN_STALE'


def test_explicit_confirmation_owner_csrf_and_foreign_plan_boundaries(ctx):
    id=call(ctx);save(ctx);plan=preview(ctx).json()
    assert apply(ctx,plan,confirmation='wrong').status_code == 422
    for role in ('approver','auditor'):
        assert save(ctx,role=role).status_code == 403
        assert ctx['client'].get(BASE).status_code == 403
    headers,_=auth(ctx,org='other')
    assert ctx['client'].get(BASE).json()['items'] == []
    assert ctx['client'].post(BASE+'/plans/'+plan['id']+'/apply',headers=headers,json={'expected_version':1,'confirmation':retention.CONFIRM,'note':NOTE}).status_code == 404
    assert ctx['client'].put(BASE+'/holds/'+id,headers=headers,json={'expected_version':0,'held':True,'note':NOTE}).status_code == 404
    auth(ctx)
    assert ctx['client'].post(BASE+'/plans/'+plan['id']+'/apply',json={'expected_version':1,'confirmation':retention.CONFIRM,'note':NOTE}).status_code == 403


def test_policy_and_plan_recovery_are_scoped_and_do_not_reapply(ctx):
    call(ctx);first=save(ctx).json()
    assert save(ctx).json()['id'] == first['id']
    assert save(ctx,days=31).status_code == 409
    plan=preview(ctx).json()
    assert preview(ctx).json()['id'] == plan['id']
    assert apply(ctx,plan).status_code == 200
    assert save(ctx,version=1,enabled=False,key='answer-retention-policy-0002').status_code == 201
    headers,_=auth(ctx)
    old=ctx['client'].post(BASE+'/policy/recover',headers=headers,json={'key':'answer-retention-policy-0001'}).json()
    assert old['status']=='superseded' and ctx['client'].get(BASE).json()['policy']['enabled'] is False
    recovered=ctx['client'].post(BASE+'/plan/recover',headers=headers,json={'key':'answer-retention-preview-0001'}).json()
    assert recovered['status']=='applied' and recovered['removed_count']==1
    assert plan['id'] not in str(ctx['client'].get('/v1/workbench').json()['runs'])
    headers,_=auth(ctx,org='other')
    assert ctx['client'].post(BASE+'/plan/recover',headers=headers,json={'key':'answer-retention-preview-0001'}).status_code == 404


def test_inventory_pagination_and_bounded_batches_do_not_expand_saved_preview(ctx):
    ids=[call(ctx) for _ in range(102)]
    save(ctx)
    auth(ctx)
    page=ctx['client'].get(BASE+'?limit=25').json()
    assert len(page['items'])==25 and page['next_offset']==25
    plan=preview(ctx).json()
    assert len(plan['targets'])==100 and plan['more_candidates']
    newest=call(ctx)
    assert apply(ctx,plan).json()['removed_count']==100
    next_plan=preview(ctx,key='answer-retention-preview-0002').json()
    assert len(next_plan['targets'])==3 and newest in {row['id'] for row in next_plan['targets']}


def test_last_policy_slot_can_disable_and_receipts_are_not_deleted(ctx):
    save(ctx)
    with ctx['db'].begin() as db:
        for _ in range(198):
            db.add(WorkbenchRun(org_id='northstar',env='staging',author_id='synthetic',kind=retention.POLICY,status='superseded',duration_ms=0,result={}))
    assert save(ctx,version=1,key='answer-retention-capacity-enabled').status_code==429
    assert save(ctx,version=1,enabled=False,key='answer-retention-capacity-disable').status_code==201
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind==retention.POLICY))==200


@pytest.mark.parametrize('patch',[{'minimum_age_days':6},{'minimum_age_days':3651},{'minimum_age_days':True},{'enabled':'true'},{'expected_version':True},{'note':'short'}])
def test_strict_policy_input_rejects_unreviewed_values(ctx,patch):
    headers,_=auth(ctx);headers['Idempotency-Key']='answer-retention-invalid-001'
    body={'expected_version':0,'enabled':True,'minimum_age_days':30,'note':NOTE,**patch}
    assert ctx['client'].put(BASE+'/policy',headers=headers,json=body).status_code==422


def test_paginated_policy_history_and_plan_receipts_are_redacted_and_scoped(ctx):
    call(ctx); save(ctx); preview(ctx)
    save(ctx,version=1,enabled=False,key='answer-retention-policy-0002')
    auth(ctx)
    first=ctx['client'].get(BASE+'/history?kind=policy&limit=1').json()
    assert len(first['items'])==1 and first['next_offset']==1
    assert len(ctx['client'].get(BASE+'/history?kind=policy&offset=1&limit=1').json()['items'])==1
    plans=ctx['client'].get(BASE+'/history?kind=plan').json()
    assert len(plans['items'])==1
    assert 'PRIVATE-' not in str(plans) and 'payload_sha256' not in str(plans) and 'fingerprint' not in str(first)
    auth(ctx,org='other')
    assert ctx['client'].get(BASE+'/history?kind=plan').json()['items']==[]


def test_revoked_environment_blocks_inventory_recovery_and_apply(ctx):
    from test_runtime_context import revoke
    id=call(ctx); save(ctx); plan=preview(ctx).json()
    headers,user_id=auth(ctx)
    revoke(ctx,user_id)
    assert ctx['client'].get(BASE).status_code==403
    assert ctx['client'].get(BASE+'/history').status_code==403
    assert ctx['client'].post(BASE+'/plan/recover',headers=headers,json={'key':'answer-retention-preview-0001'}).status_code==403
    assert ctx['client'].post(BASE+'/plans/'+plan['id']+'/apply',headers=headers,json={'expected_version':1,'confirmation':retention.CONFIRM,'note':NOTE}).status_code==403
    with ctx['db']() as db:
        assert 'answer' in db.get(InferenceCall,id).result
