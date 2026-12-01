"""Fixed diagnostic categories using synthetic HTTP transports, never real providers."""
import json
import httpx
import pytest
from sqlalchemy import select
from test_inference import setup
from test_ollama import setup as setup_local, local_info
from nexus.db import InferenceCall, Audit
from nexus.provider_failure import ProviderFailure, classify, sanitize


@pytest.mark.parametrize('status,category',[(401,'access_rejected'),(403,'access_rejected'),
    (429,'rate_limited'),(500,'upstream_server_error'),(503,'upstream_server_error'),
    (302,'redirect_rejected'),(400,'http_non_success'),(201,'http_non_success')])
def test_http_failure_is_private_uncertain_and_never_retried(ctx,monkeypatch,status,category):
    def upstream(request):
        return httpx.Response(status,content=b'PRIVATE-UPSTREAM-BODY',
            headers={'location':'https://private.invalid/SECRET','retry-after':'PRIVATE-RETRY-VALUE'})
    h,body,sent=setup(ctx,monkeypatch,upstream)
    response=ctx['client'].post('/v1/inference',headers=h,json=body)
    assert response.status_code==200,response.text
    row=response.json()
    assert row['status']=='unknown' and row['result']['failure']=={'category':category,'stage':'completion','http_status':status}
    assert 'PRIVATE' not in response.text and 'SECRET' not in response.text
    budget=ctx['client'].get('/v1/runtime').json()
    assert budget['held_micro_usd']>0 and budget['spent_micro_usd']==0
    assert ctx['client'].post('/v1/inference',headers=h,json=body).json()['id']==row['id'] and len(sent)==1
    with ctx['db']() as db:
        event=db.scalar(select(Audit).where(Audit.event=='inference.unknown'))
        assert event.detail['failure']['category']==category and 'PRIVATE' not in json.dumps(event.detail)


@pytest.mark.parametrize('exception,category',[(httpx.ReadTimeout,'timeout'),(httpx.ConnectTimeout,'timeout'),
    (httpx.ConnectError,'transport_error'),(httpx.RemoteProtocolError,'transport_error')])
def test_transport_diagnostics_do_not_expose_exception_or_change_accounting(ctx,monkeypatch,exception,category):
    def upstream(request):raise exception('PRIVATE-TRANSPORT-URL-AND-TOKEN',request=request)
    h,body,sent=setup(ctx,monkeypatch,upstream)
    result=ctx['client'].post('/v1/inference',headers=h,json=body).json()
    assert result['status']=='unknown' and result['result']['failure']['category']==category
    assert result['result']['failure']['http_status'] is None and 'PRIVATE' not in str(result)
    assert len(sent)==1 and ctx['client'].get('/v1/runtime').json()['held_micro_usd']>0


@pytest.mark.parametrize('content',[b'PRIVATE-NOT-JSON',b'[]',b'{"usage":null}',
    b'{"usage":{"prompt_tokens":true,"completion_tokens":1},"choices":[{"message":{"content":"PRIVATE"}}]}'])
def test_invalid_success_response_is_not_treated_as_valid_answer(ctx,monkeypatch,content):
    h,body,sent=setup(ctx,monkeypatch,lambda request:httpx.Response(200,content=content))
    result=ctx['client'].post('/v1/inference',headers=h,json=body).json()
    assert result['status']=='unknown' and result['result']['failure']['category']=='response_invalid'
    assert 'PRIVATE' not in str(result) and 'answer' not in result['result'] and len(sent)==1


def test_usage_reconciliation_preserves_original_diagnostic_without_dispatch(ctx,monkeypatch):
    h,body,sent=setup(ctx,monkeypatch,lambda request:httpx.Response(429))
    original=ctx['client'].post('/v1/inference',headers=h,json=body).json()
    diagnostic=original['result']['failure']
    response=ctx['client'].post('/v1/inference/'+original['id']+'/reconcile',headers=h,
        json={'input_tokens':0,'output_tokens':0,'note':'Verified synthetic provider usage was zero.'})
    assert response.status_code==200,response.text
    assert response.json()['status']=='reconciled' and response.json()['result']['failure']==diagnostic
    assert len(sent)==1 and ctx['client'].get('/v1/runtime').json()['held_micro_usd']==0
    assert ctx['client'].post('/v1/inference',headers=h,json=body).json()['status']=='reconciled' and len(sent)==1


@pytest.mark.parametrize('stage',['local_metadata','completion'])
def test_local_adapter_reports_which_http_stage_was_rejected(ctx,stage):
    def upstream(request):
        if request.url.path=='/api/show' and stage=='completion':return httpx.Response(200,json=local_info())
        return httpx.Response(503,content=b'PRIVATE-LOCAL-MODEL-DETAILS')
    h,body,sent=setup_local(ctx,upstream)
    result=ctx['client'].post('/v1/inference',headers=h,json=body).json()
    assert result['status']=='unknown' and result['result']['failure']=={'category':'upstream_server_error','stage':stage,'http_status':503}
    assert len(sent)==(1 if stage=='local_metadata' else 2) and 'PRIVATE' not in str(result)


@pytest.mark.parametrize('code,category', [('provider_deadline','deadline_exceeded'),
    ('provider_response_limit','response_limit'),('ollama_response_limit_or_deadline','response_boundary'),
    ('ollama_local_weights_required','local_model_rejected')])
def test_only_known_internal_codes_are_classified(code,category):
    assert classify(ValueError(code))['category']==category
    assert 'PRIVATE' not in str(classify(ValueError('PRIVATE-UNKNOWN-CODE')))


def test_persisted_diagnostic_sanitizer_cannot_copy_arbitrary_fields():
    safe=sanitize({'category':'PRIVATE','stage':'PRIVATE','http_status':'PRIVATE','message':'PRIVATE'})
    assert safe=={'category':'unclassified','stage':'adapter','http_status':None}
    assert sanitize({'category':'timeout','stage':'adapter','http_status':True})['http_status'] is None
    assert 'PRIVATE' not in str(ProviderFailure(503))
