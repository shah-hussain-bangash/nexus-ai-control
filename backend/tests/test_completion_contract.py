"""Response contract regressions using disposable calls and HTTP mock transport."""
import copy
import httpx
import pytest
from test_inference import setup
from test_ollama import setup as local_setup, local_info, completion


def envelope():
    return {'id':'chatcmpl-synthetic','choices':[{'index':0,'message':{'role':'assistant','content':'Synthetic supported answer'},
        'finish_reason':'stop'}],'usage':{'prompt_tokens':12,'completion_tokens':4}}


def execute(ctx,monkeypatch,data):
    h,body,sent=setup(ctx,monkeypatch,lambda request:httpx.Response(200,json=data))
    response=ctx['client'].post('/v1/inference',headers=h,json=body)
    assert response.status_code==200,response.text
    return response.json(),h,body,sent


def test_empty_hosted_answer_is_not_a_completed_response(ctx,monkeypatch):
    data=envelope();data['choices'][0]['message']['content']='  \n'
    result,h,body,sent=execute(ctx,monkeypatch,data)
    assert result['status']=='unknown'
    assert result['result']['failure']['category']=='response_invalid'
    assert ctx['client'].get('/v1/runtime').json()['held_micro_usd']>0
    assert ctx['client'].post('/v1/inference',headers=h,json=body).json()['id']==result['id'] and len(sent)==1


@pytest.mark.parametrize('change',['wrong_role','null_role','function_call','tool_calls','finish_object','finish_null',
    'finish_tool','extra_choice','wrong_index','id_object','id_url','id_control','output_over_limit','nul_text','ambiguous_refusal','error_envelope'])
def test_malformed_envelope_preserves_uncertainty_and_never_echoes_metadata(ctx,monkeypatch,change):
    data=envelope();choice=data['choices'][0];message=choice['message']
    if change=='wrong_role':message['role']='user'
    if change=='null_role':message['role']=None
    if change=='function_call':message['function_call']={'name':'PRIVATE-TOOL'}
    if change=='tool_calls':message['tool_calls']={}
    if change=='finish_object':choice['finish_reason']={'PRIVATE':'REASON'}
    if change=='finish_null':choice['finish_reason']=None
    if change=='finish_tool':choice['finish_reason']='tool_calls'
    if change=='extra_choice':data['choices'].append(copy.deepcopy(choice))
    if change=='wrong_index':choice['index']=True
    if change=='id_object':data['id']={'PRIVATE':'TOKEN'}
    if change=='id_url':data['id']='https://private.invalid/SECRET'
    if change=='id_control':data['id']='PRIVATE\nTOKEN'
    if change=='output_over_limit':data['usage']['completion_tokens']=101
    if change=='nul_text':message['content']='PRIVATE\x00TEXT'
    if change=='ambiguous_refusal':message['refusal']='PRIVATE-REFUSAL'
    if change=='error_envelope':data['error']={'message':'PRIVATE-ERROR'}
    result,h,body,sent=execute(ctx,monkeypatch,data)
    assert result['status']=='unknown' and result['charged']==0
    assert 'PRIVATE' not in str(result) and 'SECRET' not in str(result)
    assert ctx['client'].get('/v1/runtime').json()['held_micro_usd']>0
    assert ctx['client'].post('/v1/inference',headers=h,json=body).json()['id']==result['id'] and len(sent)==1


@pytest.mark.parametrize('state',['answer','truncated','refused','filtered'])
def test_supported_completion_states_settle_usage_once_without_automatic_continuation(ctx,monkeypatch,state):
    data=envelope();choice=data['choices'][0]
    if state=='truncated':choice['finish_reason']='length'
    if state=='refused':choice['message'].update(content=None,refusal='Synthetic refusal from provider')
    if state=='filtered':choice.update(finish_reason='content_filter');choice['message']['content']='PRIVATE-FILTERED-TEXT'
    result,h,body,sent=execute(ctx,monkeypatch,data)
    assert result['status']=='completed' and result['result']['response_state']==state and result['charged']==24
    if state=='filtered':assert result['result']['answer']=='' and 'PRIVATE-FILTERED-TEXT' not in str(result)
    if state=='refused':assert result['result']['answer']=='Synthetic refusal from provider'
    assert ctx['client'].get('/v1/runtime').json()['held_micro_usd']==0
    assert ctx['client'].post('/v1/inference',headers=h,json=body).json()['id']==result['id'] and len(sent)==1


@pytest.mark.parametrize('reason',['stop','length'])
def test_local_completion_exposes_valid_output_limit_state(ctx,reason):
    data=completion();data['done_reason']=reason
    h,body,sent=local_setup(ctx,lambda request:httpx.Response(200,json=local_info() if request.url.path=='/api/show' else data))
    result=ctx['client'].post('/v1/inference',headers=h,json=body).json()
    assert result['status']=='completed' and result['result']['response_state']==('truncated' if reason=='length' else 'answer')
    assert len(sent)==2


@pytest.mark.parametrize('change',['control','function_call','reason'])
def test_local_malformed_completion_stays_unknown(ctx,change):
    data=completion()
    if change=='control':data['message']['content']='PRIVATE\x00LOCAL'
    if change=='function_call':data['message']['function_call']={}
    if change=='reason':data['done_reason']='PRIVATE-UNKNOWN-REASON'
    h,body,sent=local_setup(ctx,lambda request:httpx.Response(200,json=local_info() if request.url.path=='/api/show' else data))
    result=ctx['client'].post('/v1/inference',headers=h,json=body).json()
    assert result['status']=='unknown' and 'PRIVATE' not in str(result) and len(sent)==2
