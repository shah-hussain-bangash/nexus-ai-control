"""Disposable exact objective measurements; no model or customer requests."""
from copy import deepcopy
import pytest
from sqlalchemy import select, func
from conftest import auth
from test_operational_alerts import operating_roles
from nexus import service_objectives as objectives
from nexus.db import InferenceCall, WorkbenchRun

BASE='/v1/inference-service-objectives'
STAMP=1000000000
NOTE='Reviewed synthetic completion objectives.'


@pytest.fixture(autouse=True)
def clock(monkeypatch):
    monkeypatch.setattr(objectives,'now',lambda:STAMP)


def policy(ctx,version=0,enabled=True,minimum=1,completion=10000,timely=10000,duration=100,days=1,key='objective-policy-intent-001',role='owner'):
    headers,_=auth(ctx,role);headers['Idempotency-Key']=key
    return ctx['client'].put(BASE+'/policy',headers=headers,json={'expected_version':version,'enabled':enabled,
        'window_days':days,'minimum_calls':minimum,'completion_target_bps':completion,
        'timely_target_bps':timely,'duration_threshold_ms':duration,'note':NOTE})


def sample(ctx,version=1,key='objective-sample-intent-001',role='owner'):
    headers,_=auth(ctx,role);headers['Idempotency-Key']=key
    return ctx['client'].post(BASE+'/sample',headers=headers,json={'expected_version':version,'note':NOTE})


def call(ctx,status='completed',duration=100,created=STAMP-301,org='northstar',env='staging'):
    with ctx['db'].begin() as db:
        key=str(db.scalar(select(func.count()).select_from(InferenceCall)))
        row=InferenceCall(org_id=org,env=env,author_id='synthetic',asset_id='synthetic-model',asset_version=1,
            key_hash='synthetic-key-'+key,request_hash='synthetic-hash',period='2001-09',created=created,
            status=status,duration_ms=duration,reserved=3,charged=2,input_tokens=1,output_tokens=1,
            input_rate='1',output_rate='1',result={'answer':'PRIVATE-ANSWER','citations':[{'text':'PRIVATE-EXCERPT'}]})
        db.add(row);db.flush();return row.id


def live(ctx):
    auth(ctx);response=ctx['client'].get(BASE);assert response.status_code==200,response.text
    return response.json()['live']


def test_default_disabled_no_data_and_reads_do_not_record_history(ctx):
    result=live(ctx)
    assert result['status']=='disabled' and result['counts']['total']=='0'
    assert all(row['status']=='not_evaluated' and row['percent_floor'] is None for row in result['objectives'])
    with ctx['db']() as db:assert db.scalar(select(func.count()).select_from(WorkbenchRun))==0
    assert sample(ctx,version=0).json()['status']=='disabled'


def test_enabled_no_data_and_insufficient_volume_never_pass(ctx):
    assert policy(ctx,minimum=2).status_code==201
    assert live(ctx)['status']=='no_data'
    call(ctx)
    result=live(ctx)
    assert result['status']=='insufficient_data'
    assert all(row['status']=='not_evaluated' for row in result['objectives'])
    call(ctx)
    assert live(ctx)['status']=='met'


def test_recorded_statuses_all_contribute_to_denominator_and_invalid_timing_is_not_fast(ctx):
    for status,duration in [('completed',100),('completed',101),('completed',0),('completed',-1),('completed',float('inf')),
        ('pending',0),('unknown',0),('reconciled',0),('unexpected-legacy',0)]:call(ctx,status=status,duration=duration)
    assert policy(ctx,completion=5000,timely=1000).status_code==201
    result=live(ctx)
    assert result['status']=='met'
    assert result['counts']=={'total':'9','completed':'5','timely_completed':'1','completed_with_valid_timing':'2',
        'pending':'1','unknown':'1','reconciled':'1','other':'1','completed_without_valid_timing':'3'}
    assert result['objectives'][0]['percent_floor']=='55.5555'
    assert result['objectives'][1]['percent_floor']=='11.1111'
    assert 'PRIVATE-' not in str(result) and 'synthetic-model' not in str(result)


def test_half_open_window_maturity_cutoff_and_scope_are_exact(ctx):
    end=STAMP-300;start=end-86400
    call(ctx,created=start);call(ctx,created=end-0.001)
    for created in (start-0.001,end,STAMP,STAMP+100):call(ctx,created=created)
    call(ctx,org='other');call(ctx,env='development')
    policy(ctx)
    result=live(ctx)
    assert result['counts']['total']=='2' and result['status']=='met'
    assert result['window_start']==start and result['window_end_exclusive']==end and result['maturity_seconds']==300


def test_unrounded_integer_comparison_handles_values_above_javascript_safe_integer():
    config=objectives.policy_view(None)
    config.update(enabled=True,minimum_calls=1,completion_target_bps=10000,timely_target_bps=10000)
    total=2**53+101
    counts={'total':total,'completed':total-1,'timely_completed':total-1}
    result=objectives.assess(config,counts,STAMP)
    assert result['status']=='missed' and result['counts']['total']==str(total)
    assert result['objectives'][0]['numerator']==str(total-1) and result['objectives'][0]['percent_floor']=='99.9999'


def test_exact_target_boundary_and_lower_target_not_rounded_to_met():
    config=objectives.policy_view(None);config.update(enabled=True,minimum_calls=1,completion_target_bps=9950,timely_target_bps=9950)
    assert objectives.assess(config,{'total':200,'completed':199,'timely_completed':199},STAMP)['status']=='met'
    assert objectives.assess(config,{'total':10000,'completed':9949,'timely_completed':9950},STAMP)['status']=='missed'


def test_saved_measurements_are_immutable_and_earlier_policy_is_explicit(ctx):
    id=call(ctx);policy(ctx)
    first=sample(ctx).json();assert first['status']=='met'
    with ctx['db'].begin() as db:db.get(InferenceCall,id).status='unknown'
    assert live(ctx)['status']=='missed'
    assert policy(ctx,version=1,enabled=False,key='objective-policy-intent-002').status_code==201
    rows=ctx['client'].get(BASE+'/history').json()['items']
    assert rows[0]['id']==first['id'] and rows[0]['status']=='met' and rows[0]['stale_policy']
    assert rows[0]['counts']['completed']=='1'
    assert sample(ctx).json()['id']==first['id']


def test_answer_retention_does_not_change_recorded_objectives_or_accounting(ctx):
    id=call(ctx);policy(ctx);before=live(ctx)
    with ctx['db'].begin() as db:
        row=db.get(InferenceCall,id);row.result={'answer_retention':{'removed_at':STAMP,'plan_id':'synthetic-plan'}}
    assert live(ctx)==before
    sample(ctx)
    with ctx['db']() as db:
        row=db.get(InferenceCall,id)
        assert row.status=='completed' and row.charged==2 and row.reserved==3


@pytest.mark.parametrize('role',['engineer','security','approver','auditor'])
def test_only_owner_changes_policy_while_members_can_read(ctx,role):
    assert policy(ctx,role=role).status_code==403
    assert ctx['client'].get(BASE).status_code==200


@pytest.mark.parametrize('role',['engineer','security'])
def test_operating_members_can_save_disabled_measurement(ctx,role):
    assert sample(ctx,version=0,role=role).json()['status']=='disabled'


@pytest.mark.parametrize('role',['approver','auditor'])
def test_readers_cannot_record_measurements(ctx,role):
    assert sample(ctx,version=0,role=role).status_code==403


def test_csrf_keys_replay_and_own_recovery_do_not_reactivate_or_resample(ctx):
    call(ctx);first=policy(ctx).json();saved=sample(ctx).json()
    assert policy(ctx).json()['id']==first['id']
    assert policy(ctx,minimum=2).status_code==409
    assert policy(ctx,version=1,enabled=False,key='objective-policy-intent-002').status_code==201
    headers,_=auth(ctx)
    old=ctx['client'].post(BASE+'/policy/recover',headers=headers,json={'key':'objective-policy-intent-001'}).json()
    assert old['status']=='superseded' and ctx['client'].get(BASE).json()['policy']['enabled'] is False
    recovered=ctx['client'].post(BASE+'/sample/recover',headers=headers,json={'key':'objective-sample-intent-001'}).json()
    assert recovered['id']==saved['id'] and recovered['stale_policy']
    assert saved['id'] not in str(ctx['client'].get('/v1/workbench').json()['runs'])
    assert ctx['client'].post(BASE+'/sample',json={'expected_version':2,'note':NOTE},headers={'Idempotency-Key':'objective-without-csrf'}).status_code==403
    assert sample(ctx,version=2,key='short').status_code==422
    headers,_=auth(ctx,'security')
    assert ctx['client'].post(BASE+'/sample/recover',headers=headers,json={'key':'objective-sample-intent-001'}).status_code==404


def test_scope_and_revoked_environment_are_enforced(ctx):
    from test_runtime_context import revoke
    policy(ctx);sample(ctx)
    headers,_=auth(ctx,org='other')
    assert ctx['client'].get(BASE).json()['policy']['version']==0
    assert ctx['client'].get(BASE+'/history').json()['items']==[]
    assert ctx['client'].post(BASE+'/sample/recover',headers=headers,json={'key':'objective-sample-intent-001'}).status_code==404
    headers,owner=auth(ctx);revoke(ctx,owner)
    assert ctx['client'].get(BASE).status_code==403
    assert ctx['client'].post(BASE+'/sample/recover',headers=headers,json={'key':'objective-sample-intent-001'}).status_code==403


def test_duplicate_active_policy_refuses_measurement_without_writing_receipts(ctx):
    policy(ctx)
    with ctx['db'].begin() as db:
        original=db.scalar(select(WorkbenchRun).where(WorkbenchRun.kind==objectives.POLICY))
        db.add(WorkbenchRun(org_id='northstar',env='staging',author_id=original.author_id,kind=objectives.POLICY,status='active',duration_ms=0,result=deepcopy(original.result)))
    auth(ctx)
    response=ctx['client'].get(BASE)
    assert response.status_code==409 and response.json()['error']['code']=='SERVICE_OBJECTIVE_POLICY_INCONSISTENT'
    assert sample(ctx).status_code==409
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind==objectives.SAMPLE))==0


@pytest.mark.parametrize('kind,capacity',[(objectives.POLICY,200),(objectives.SAMPLE,500)])
def test_bounded_history_and_last_disable_slot(ctx,kind,capacity):
    policy(ctx)
    with ctx['db'].begin() as db:
        for _ in range(capacity-(2 if kind==objectives.POLICY else 0)):
            db.add(WorkbenchRun(org_id='northstar',env='staging',author_id='synthetic',kind=kind,status='superseded',duration_ms=0,result={}))
    if kind==objectives.POLICY:
        assert policy(ctx,version=1,key='objective-capacity-enabled').status_code==429
        assert policy(ctx,version=1,enabled=False,key='objective-capacity-disabled').status_code==201
    else:assert sample(ctx).status_code==429


@pytest.mark.parametrize('patch',[{'enabled':'true'},{'window_days':31},{'minimum_calls':0},{'completion_target_bps':10001},
    {'timely_target_bps':True},{'duration_threshold_ms':0},{'expected_version':True}])
def test_invalid_policy_inputs_do_not_create_rules(ctx,patch):
    headers,_=auth(ctx);headers['Idempotency-Key']='objective-invalid-input-001'
    body={'expected_version':0,'enabled':True,'window_days':7,'minimum_calls':100,
        'completion_target_bps':9900,'timely_target_bps':9500,'duration_threshold_ms':30000,'note':NOTE,**patch}
    assert ctx['client'].put(BASE+'/policy',headers=headers,json=body).status_code==422
