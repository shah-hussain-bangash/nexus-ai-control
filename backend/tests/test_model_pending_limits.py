"""Recorded pending-call admission limits with synthetic ledger rows."""
import pytest
from sqlalchemy import select,func
from conftest import auth
from test_inference import setup
from test_model_uncertainty import config,policy,infer,seed_call,URL
from nexus.db import InferenceCall,InferenceBudget,WorkbenchRun
from nexus.security import digest
from nexus.service import canonical
from nexus.inference import period


def limited(body,limit=1,version=0):
    value=config(body,limit=10,version=version)
    value['rules'][0]['pending_limit']=limit
    return value


def test_new_pending_row_is_counted_once_and_blocked_request_rolls_back(ctx,monkeypatch):
    _,body,sent=setup(ctx,monkeypatch)
    assert policy(ctx,limited(body)).status_code==201
    first=infer(ctx,body).json()
    assert first['status']=='completed' and len(sent)==1
    assert first['result']['uncertainty_control']['pending_after_admission']==1
    seed_call(ctx,body,key='stale-pending',status='pending')
    with ctx['db'].begin() as db:
        row=db.scalar(select(InferenceCall).where(InferenceCall.key_hash=='stale-pending'));row.created=1000
    with ctx['db']() as db:
        before=db.scalar(select(func.count()).select_from(InferenceCall));held=db.scalar(select(InferenceBudget.held))
    blocked=infer(ctx,body,key='pending-limit-blocked-0001')
    assert blocked.status_code==429 and blocked.json()['error']['code']=='MODEL_PENDING_LIMIT'
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(InferenceCall))==before
        assert db.scalar(select(InferenceBudget.held))==held
    model=ctx['client'].get(URL).json()['models'][0]
    assert model['pending_calls']==1 and model['pending_limit']==1 and model['blocked']
    assert len(sent)==1


def test_scope_status_and_route_versions_use_recorded_pending_not_live_concurrency(ctx,monkeypatch):
    _,body,sent=setup(ctx,monkeypatch)
    seed_call(ctx,body,key='old-version',status='pending')
    seed_call(ctx,body,key='unknown',status='unknown')
    seed_call(ctx,body,key='foreign',status='pending',org='other')
    seed_call(ctx,body,key='foreign-env',status='pending',env='development')
    seed_call(ctx,body,key='other-model',status='pending',model='another-model')
    policy(ctx,limited(body,limit=2))
    result=infer(ctx,body).json()
    assert result['status']=='completed' and len(sent)==1
    control=result['result']['uncertainty_control']
    assert control['pending_after_admission']==2 and control['unknown_before_admission']==1


def test_reconciling_stale_pending_can_release_admission_without_replaying_it(ctx,monkeypatch):
    _,body,sent=setup(ctx,monkeypatch)
    assert infer(ctx,body).json()['status']=='completed'
    seed_call(ctx,body,key='stale-pending',status='pending',period=period())
    with ctx['db'].begin() as db:
        row=db.scalar(select(InferenceCall).where(InferenceCall.key_hash=='stale-pending'));row.created=1000;id=row.id
    policy(ctx,limited(body))
    assert infer(ctx,body,key='blocked-before-reconcile').status_code==429
    h,_=auth(ctx)
    response=ctx['client'].post('/v1/inference/'+id+'/reconcile',headers=h,json={
        'input_tokens':0,'output_tokens':0,'note':'Reviewed synthetic stale pending usage.'})
    assert response.status_code==200,response.text
    assert infer(ctx,body,key='new-after-reconcile-0001').json()['status']=='completed'
    assert len(sent)==2 and not ctx['client'].get(URL).json()['models'][0]['blocked']


def test_null_or_omitted_limit_preserves_historical_intent_shape(ctx,monkeypatch):
    _,body,_=setup(ctx,monkeypatch)
    value=config(body);saved=policy(ctx,value).json()
    with ctx['db']() as db:
        row=db.get(WorkbenchRun,saved['id'])
        assert row.result['fingerprint']==digest(canonical(value)) and 'pending_limit' not in row.result['rules'][0]
    value['rules'][0]['pending_limit']=None
    assert policy(ctx,value).json()['id']==saved['id']
    value['rules'][0]['pending_limit']=1
    assert policy(ctx,value).status_code==409


@pytest.mark.parametrize('limit',[0,101,True,1.5,'1'])
def test_pending_limit_validation_is_strict(ctx,monkeypatch,limit):
    _,body,sent=setup(ctx,monkeypatch)
    assert policy(ctx,limited(body,limit)).status_code==422 and sent==[]
