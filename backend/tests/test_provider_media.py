"""HTTP response media boundaries with disposable mock transports."""
import json
import httpx
from test_completion_contract import envelope
from test_inference import setup


def test_declared_event_stream_is_not_accepted_as_completed_json(ctx,monkeypatch):
    h,body,sent=setup(ctx,monkeypatch,lambda request:httpx.Response(200,
        content=json.dumps(envelope()).encode(),headers={'content-type':'text/event-stream'}))
    response=ctx['client'].post('/v1/inference',headers=h,json=body)
    assert response.status_code==200,response.text
    row=response.json()
    assert row['status']=='unknown' and row['charged']==0
    assert ctx['client'].get('/v1/runtime').json()['held_micro_usd']>0
    assert ctx['client'].post('/v1/inference',headers=h,json=body).json()['id']==row['id']
    assert len(sent)==1


import pytest
from nexus.provider_json import validate_media
from test_ollama import setup as local_setup, local_info, completion


@pytest.mark.parametrize('value',[None,'application/json','Application/JSON; charset=utf-8',
    'application/vnd.synthetic+json; version=1','application/problem+json'])
def test_supported_declared_json_and_legacy_missing_headers(value):
    validate_media(httpx.Headers({} if value is None else {'content-type':value}))


@pytest.mark.parametrize('value',['text/html','text/plain','text/event-stream','application/x-ndjson',
    'application/json-seq','','application/json, text/html','application/jsonp',
    'application/json; PRIVATE='+('x'*513),'application/json; PRIVATE=\x00'])
def test_unsupported_media_has_fixed_private_error(value):
    with pytest.raises(ValueError,match='^provider_response_invalid$'):
        validate_media(httpx.Headers({'content-type':value}))


def test_duplicate_content_type_fields_are_not_resolved_by_arbitrary_precedence():
    with pytest.raises(ValueError,match='^provider_response_invalid$'):
        validate_media(httpx.Headers([('content-type','application/json'),('content-type','text/html')]))


@pytest.mark.parametrize('value',[None,'application/json; charset=utf-8','application/vnd.synthetic+json'])
def test_supported_headers_still_require_and_accept_valid_completion_envelopes(ctx,monkeypatch,value):
    h,body,sent=setup(ctx,monkeypatch,lambda request:httpx.Response(200,
        content=json.dumps(envelope()).encode(),headers={} if value is None else {'content-type':value}))
    row=ctx['client'].post('/v1/inference',headers=h,json=body).json()
    assert row['status']=='completed' and row['charged']==24 and len(sent)==1


class UnreadBody(httpx.SyncByteStream):
    def __init__(self):self.reads=0;self.closed=False
    def __iter__(self):
        self.reads+=1
        raise AssertionError('Unsupported media body must not be consumed')
        yield b''
    def close(self):self.closed=True


@pytest.mark.parametrize('value',['text/html','text/event-stream','application/x-ndjson'])
def test_declared_non_json_closes_stream_without_reading_or_echoing_headers(ctx,monkeypatch,value):
    stream=UnreadBody()
    h,body,sent=setup(ctx,monkeypatch,lambda request:httpx.Response(200,stream=stream,
        headers={'content-type':value+'; PRIVATE=HEADER'}))
    response=ctx['client'].post('/v1/inference',headers=h,json=body)
    assert response.status_code==200 and response.json()['status']=='unknown'
    assert response.json()['result']['failure']=={'category':'response_invalid','stage':'completion','http_status':None}
    assert 'PRIVATE' not in response.text and stream.closed and stream.reads==0
    assert ctx['client'].post('/v1/inference',headers=h,json=body).json()['id']==response.json()['id'] and len(sent)==1


@pytest.mark.parametrize('stage',['local_metadata','completion'])
@pytest.mark.parametrize('value',['text/html','text/event-stream'])
def test_local_media_boundary_keeps_stage_and_stops_before_unneeded_dispatch(ctx,stage,value):
    stream=UnreadBody()
    def handler(request):
        metadata=request.url.path=='/api/show'
        if metadata==(stage=='local_metadata'):
            return httpx.Response(200,stream=stream,headers={'content-type':value})
        return httpx.Response(200,json=local_info() if metadata else completion())
    h,body,sent=local_setup(ctx,handler)
    response=ctx['client'].post('/v1/inference',headers=h,json=body)
    assert response.status_code==200,response.text
    row=response.json()
    assert row['status']=='unknown' and row['result']['failure']=={'category':'response_invalid','stage':stage,'http_status':None}
    assert stream.closed and stream.reads==0
    before=len(sent);assert before==(1 if stage=='local_metadata' else 2)
    assert ctx['client'].post('/v1/inference',headers=h,json=body).json()['id']==row['id'] and len(sent)==before


def test_http_failure_classification_takes_precedence_over_media(ctx,monkeypatch):
    h,body,sent=setup(ctx,monkeypatch,lambda request:httpx.Response(429,
        headers={'content-type':'text/html'},content=b'PRIVATE provider error'))
    row=ctx['client'].post('/v1/inference',headers=h,json=body).json()
    assert row['status']=='unknown' and row['result']['failure']['category']=='rate_limited'
    assert 'PRIVATE' not in str(row) and len(sent)==1
