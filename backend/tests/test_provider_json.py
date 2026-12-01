"""Untrusted provider bodies; synthetic HTTP transports only."""
import json
import httpx
import pytest
from test_completion_contract import envelope
from test_inference import setup
from test_ollama import setup as local_setup, local_info, completion


def duplicate_usage():
    return json.dumps(envelope()).replace('"prompt_tokens":', '"prompt_tokens": 999, "prompt_tokens":', 1).encode()


def test_duplicate_hosted_usage_is_uncertain_and_not_redispatched(ctx, monkeypatch):
    h, body, sent = setup(ctx,monkeypatch,lambda request:httpx.Response(200,content=duplicate_usage()))
    response = ctx['client'].post('/v1/inference',headers=h,json=body)
    assert response.status_code == 200, response.text
    row = response.json()
    assert row['status'] == 'unknown'
    assert row['charged'] == 0 and row['result']['failure']['category'] == 'response_invalid'
    assert ctx['client'].get('/v1/runtime').json()['held_micro_usd'] > 0
    assert ctx['client'].post('/v1/inference',headers=h,json=body).json()['id'] == row['id']
    assert len(sent) == 1


from nexus.provider_json import decode, MAX_DEPTH


@pytest.mark.parametrize('body', [
    b'{"PRIVATE":1,"PRIVATE":2}', b'{"a":1,"\\u0061":2}',
    b'{"nested":{"x":1,"x":2}}', b'{"x":NaN}', b'{"x":Infinity}',
    b'{"x":-Infinity}', b'{"x":1e999}', b'{"x":-1e999}',
    b'{"x":"\xff"}', b'{"x":', b'{} PRIVATE',
    b'[' * (MAX_DEPTH+1) + b'0' + b']' * (MAX_DEPTH+1),
    b'[' * 2000 + b'0' + b']' * 2000,
])
def test_strict_decoder_rejects_ambiguous_invalid_or_excessive_json(body):
    with pytest.raises(ValueError) as caught:
        decode(body)
    assert str(caught.value) == 'provider_response_invalid'
    assert caught.value.__suppress_context__


def test_decoder_accepts_depth_boundary_and_preserves_quoted_unicode_text():
    nested = decode(b'[' * MAX_DEPTH + b'0' + b']' * MAX_DEPTH)
    for _ in range(MAX_DEPTH):
        nested = nested[0]
    assert nested == 0
    value = {'answer':'Arabic '+chr(0x627)+' [ ] { } " '+chr(92), 'n':1.25, 'same':[{'a':1},{'a':2}]}
    assert decode(json.dumps(value,ensure_ascii=False).encode('utf-8')) == value
    assert decode(json.dumps({'text':'['*200+'"'+']'*200}).encode())['text'].count('[') == 200


def malformed(kind, data):
    if kind == 'duplicate':
        return ('{"PRIVATE":1,"PRIVATE":2,'+json.dumps(data)[1:]).encode()
    if kind == 'constant':
        return ('{"PRIVATE":NaN,'+json.dumps(data)[1:]).encode()
    if kind == 'depth':
        return b'['*2000+b'0'+b']'*2000
    return b'{"PRIVATE":"\xff"}'


@pytest.mark.parametrize('kind',['duplicate','constant','depth','encoding'])
def test_malformed_hosted_body_uses_normal_unknown_accounting(ctx,monkeypatch,kind):
    h,body,sent = setup(ctx,monkeypatch,lambda request:httpx.Response(200,content=malformed(kind,envelope())))
    response = ctx['client'].post('/v1/inference',headers=h,json=body)
    assert response.status_code == 200, response.text
    row = response.json()
    assert row['status'] == 'unknown' and row['charged'] == 0
    assert row['result']['failure'] == {'category':'response_invalid','stage':'completion','http_status':None}
    assert 'PRIVATE' not in response.text
    assert ctx['client'].get('/v1/runtime').json()['held_micro_usd'] > 0
    assert ctx['client'].post('/v1/inference',headers=h,json=body).json()['id'] == row['id']
    assert len(sent) == 1


@pytest.mark.parametrize('stage',['local_metadata','completion'])
@pytest.mark.parametrize('kind',['duplicate','constant','depth','encoding'])
def test_malformed_local_body_stops_at_its_stage_without_replay(ctx,stage,kind):
    def upstream(request):
        metadata = request.url.path == '/api/show'
        data = local_info() if metadata else completion()
        if metadata == (stage == 'local_metadata'):
            return httpx.Response(200,content=malformed(kind,data))
        return httpx.Response(200,json=data)
    h,body,sent = local_setup(ctx,upstream)
    response = ctx['client'].post('/v1/inference',headers=h,json=body)
    assert response.status_code == 200, response.text
    row = response.json()
    assert row['status'] == 'unknown' and row['charged'] == 0
    assert row['result']['failure'] == {'category':'response_invalid','stage':stage,'http_status':None}
    assert 'PRIVATE' not in response.text
    before = len(sent)
    assert before == (1 if stage == 'local_metadata' else 2)
    assert ctx['client'].post('/v1/inference',headers=h,json=body).json()['id'] == row['id']
    assert len(sent) == before
