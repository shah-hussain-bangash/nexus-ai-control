"""Owner pause admission behavior using disposable policies and mock providers."""
import pytest
from sqlalchemy import select,func
from conftest import auth
from test_inference import setup
from test_model_uncertainty import config,policy,infer,seed_call,URL
from nexus.db import InferenceCall,InferenceBudget,WorkbenchRun
from nexus.security import digest
from nexus.service import canonical


def paused(body,version=0):
    value=config(body,limit=2,version=version)
    value['rules'][0]['paused']=True
    return value


def test_owner_can_pause_healthy_route_without_call_or_reservation(ctx,monkeypatch):
    _,body,sent=setup(ctx,monkeypatch)
    saved=policy(ctx,paused(body))
    assert saved.status_code==201,saved.text
    response=infer(ctx,body)
    assert response.status_code==429 and response.json()['error']['code']=='MODEL_ROUTE_PAUSED'
    assert sent==[]
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(InferenceCall))==0
        budget=db.scalar(select(InferenceBudget))
        assert not budget or budget.held==0
    model=ctx['client'].get(URL).json()['models'][0]
    assert model['paused'] and model['blocked'] and model['unknown_calls']==0


def test_pause_preserves_existing_replay_and_recovery_then_resume_admits(ctx,monkeypatch):
    h,body,sent=setup(ctx,monkeypatch)
    first=ctx['client'].post('/v1/inference',headers=h,json=body).json()
    assert first['status']=='completed'
    policy(ctx,paused(body))
    original_key=h['Idempotency-Key']
    h,_=auth(ctx)
    h['Idempotency-Key']=original_key
    assert ctx['client'].post('/v1/inference',headers=h,json=body).json()['id']==first['id']
    assert ctx['client'].post('/v1/inference/recover',headers=h,json={'key':h['Idempotency-Key']}).json()['id']==first['id']
    assert infer(ctx,body,key='new-call-while-paused').status_code==429 and len(sent)==1
    assert policy(ctx,config(body,limit=2,version=1),key='resume-route-policy-0001').status_code==201
    result=infer(ctx,body,key='new-call-after-resume').json()
    assert result['status']=='completed' and len(sent)==2
    assert result['result']['uncertainty_control']['policy_version']==2


def test_resume_does_not_override_unknown_threshold_or_settle_old_calls(ctx,monkeypatch):
    _,body,sent=setup(ctx,monkeypatch)
    seed_call(ctx,body,key='unknown-one');seed_call(ctx,body,key='unknown-two')
    policy(ctx,paused(body))
    assert policy(ctx,config(body,limit=2,version=1),key='resume-route-policy-0001').status_code==201
    response=infer(ctx,body)
    assert response.status_code==429 and response.json()['error']['code']=='MODEL_UNCERTAINTY_LIMIT'
    assert sent==[]
    with ctx['db']() as db:
        assert len(db.scalars(select(InferenceCall).where(InferenceCall.status=='unknown')).all())==2


def test_false_or_omitted_pause_keeps_historical_fingerprint_and_recovery(ctx,monkeypatch):
    _,body,_=setup(ctx,monkeypatch)
    value=config(body)
    saved=policy(ctx,value).json()
    with ctx['db']() as db:
        row=db.get(WorkbenchRun,saved['id'])
        assert row.result['fingerprint']==digest(canonical(value))
        assert 'paused' not in row.result['rules'][0]
    value['rules'][0]['paused']=False
    assert policy(ctx,value).json()['id']==saved['id']
    value['rules'][0]['paused']=True
    assert policy(ctx,value).status_code==409


@pytest.mark.parametrize('value',[1,0,'true',None])
def test_pause_boolean_is_strict(ctx,monkeypatch,value):
    _,body,sent=setup(ctx,monkeypatch)
    request=paused(body);request['rules'][0]['paused']=value
    assert policy(ctx,request).status_code==422 and sent==[]


def test_pause_requires_owner_and_remains_environment_scoped(ctx,monkeypatch):
    _,body,sent=setup(ctx,monkeypatch)
    assert policy(ctx,paused(body),role='auditor').status_code==403
    assert policy(ctx,paused(body)).status_code==201
    headers,_=auth(ctx,org='other')
    assert ctx['client'].get(URL).json()['rules']==[]
    auth(ctx)
    assert ctx['client'].get(URL,headers={'X-Nexus-Environment':'production'}).status_code==409
    assert sent==[]
