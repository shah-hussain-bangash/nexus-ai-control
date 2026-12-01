"""Supported non-streaming text completion envelope; no tool execution."""
import re
import unicodedata


def text(value, code='provider_output_invalid', allow_blank=False):
    if (type(value) is not str or len(value)>100000 or (not allow_blank and not value.strip()) or
            any(unicodedata.category(c)=='Cc' and c not in '\r\n\t' for c in value)):
        raise ValueError(code)
    try:
        value.encode('utf-8')
    except UnicodeError:
        raise ValueError(code) from None
    return value


def no_tools(message):
    calls=message.get('tool_calls')
    return (calls is None or type(calls) is list and not calls) and message.get('function_call') is None


def hosted(data, maximum_output):
    if type(data) is not dict or data.get('error') is not None:
        raise ValueError('provider_response_invalid')
    usage=data.get('usage'); choices=data.get('choices')
    if type(usage) is not dict:
        raise ValueError('provider_usage_invalid')
    ins=usage.get('prompt_tokens'); outs=usage.get('completion_tokens')
    if (type(maximum_output) is not int or not 1<=maximum_output<=32768 or
            type(ins) is not int or not 0<=ins<=100000000 or
            type(outs) is not int or not 0<=outs<=maximum_output):
        raise ValueError('provider_usage_invalid')
    if 'total_tokens' in usage and (type(usage['total_tokens']) is not int or usage['total_tokens']!=ins+outs):
        raise ValueError('provider_usage_invalid')
    if type(choices) is not list or len(choices)!=1 or type(choices[0]) is not dict:
        raise ValueError('provider_output_invalid')
    choice=choices[0]; message=choice.get('message'); reason=choice.get('finish_reason','')
    if ('index' in choice and (type(choice['index']) is not int or choice['index']!=0) or
            type(message) is not dict or message.get('role','assistant')!='assistant' or not no_tools(message) or
            type(reason) is not str or reason not in ('','stop','length','content_filter')):
        raise ValueError('provider_output_invalid')
    identifier=data.get('id','')
    if type(identifier) is not str or identifier and not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._:-]{0,199}',identifier):
        raise ValueError('provider_response_invalid')
    answer=message.get('content'); refusal=message.get('refusal')
    if answer is not None:text(answer,allow_blank=True)
    if refusal is not None:text(refusal,allow_blank=True)
    meaningful_answer=bool(answer and answer.strip()); meaningful_refusal=bool(refusal and refusal.strip())
    result={'input_tokens':ins,'output_tokens':outs,'provider_request_id':identifier,'finish_reason':reason}
    if reason=='content_filter':
        return {**result,'answer':'','response_state':'filtered',
            'message':'The provider filtered this completion. No answer text is available.'}
    if meaningful_answer==meaningful_refusal:
        raise ValueError('provider_output_invalid')
    return {**result,'answer':refusal if meaningful_refusal else answer,
        'response_state':'refused' if meaningful_refusal else 'truncated' if reason=='length' else 'answer'}
