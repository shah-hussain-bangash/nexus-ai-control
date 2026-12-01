"""Synthetic counts, private scope and exposition contract; no collector started."""
import hashlib
import re
import pytest
from sqlalchemy import select, func
from sqlalchemy.exc import SQLAlchemyError
from conftest import auth
from test_operational_alerts import call
from test_local_switching import prepare, switch, current, headers
from nexus.db import WorkbenchRun
from nexus import operational_metrics as metrics

BASE = '/v1/operational-metrics'
STAMP = 1800000000.125


def samples(text):
    """Read the fixed gauge subset using the published text-format grammar."""
    result = {}
    for line in text.splitlines():
        if line.startswith('#'): continue
        match = re.fullmatch(r'([a-zA-Z_:][a-zA-Z0-9_:]*)\{environment="([a-z][a-z0-9-]{1,31})"\} ([0-9]+(?:\.[0-9]+)?)', line)
        assert match, line
        assert (match[1],match[2]) not in result
        result[(match[1],match[2])] = float(match[3])
    return result


def test_owner_preview_and_plaintext_are_fixed_private_read_only_gauges(ctx,monkeypatch):
    monkeypatch.setattr('nexus.operational_alerts.now',lambda:STAMP)
    call(ctx,'unknown',STAMP-30,key='PRIVATE-CALL-ID')
    call(ctx,'pending',STAMP-301,key='PRIVATE-PENDING')
    auth(ctx)
    response = ctx['client'].get(BASE+'/preview')
    assert response.status_code == 200,response.text
    value = response.json(); content=value['content']
    assert value['scope']=={'workspace_id':'northstar','environment':'staging'}
    assert value['metric_families']==8 and value['sha256']==hashlib.sha256(content.encode()).hexdigest()
    assert content.endswith('\n') and '\r' not in content
    readings=samples(content)
    assert len(readings)==8 and readings[('nexus_unknown_inference_count','staging')]==1
    assert readings[('nexus_overdue_pending_inference_count','staging')]==1
    assert readings[('nexus_operational_sample_timestamp_seconds','staging')]==STAMP
    assert content.count('# HELP ')==8 and content.count('# TYPE ')==8 and content.count(' gauge\n')==8
    assert 'PRIVATE' not in content and 'northstar' not in content and 'password' not in content
    plain=ctx['client'].get(BASE)
    assert plain.status_code==200 and plain.text==content
    assert plain.headers['content-type']==metrics.CONTENT_TYPE
    assert plain.headers['cache-control']=='no-store' and plain.headers['x-content-type-options']=='nosniff'
    assert response.headers['cache-control']=='no-store'
    with ctx['db']() as db:assert db.scalar(select(func.count()).select_from(WorkbenchRun))==0
    assert ctx['connector'].count()==0


def test_metrics_require_owner_and_do_not_merge_workspace_or_environment_counts(ctx):
    assert ctx['client'].get(BASE).status_code==401
    call(ctx,'unknown',STAMP,org='northstar',env='staging',key='one')
    call(ctx,'unknown',STAMP,org='northstar',env='development',key='two')
    call(ctx,'unknown',STAMP,org='other',env='staging',key='three')
    auth(ctx,'auditor')
    assert ctx['client'].get(BASE).status_code==403
    auth(ctx,'approver')
    assert ctx['client'].get(BASE+'/preview').status_code==403
    auth(ctx)
    readings=samples(ctx['client'].get(BASE).text)
    assert readings[('nexus_unknown_inference_count','staging')]==1
    auth(ctx,org='other')
    assert samples(ctx['client'].get(BASE).text)[('nexus_unknown_inference_count','staging')]==1


def test_selected_local_environment_and_stale_context_headers_are_enforced(ctx):
    target=prepare(ctx,key='development')
    call(ctx,'unknown',STAMP,env='staging',key='staging-call')
    call(ctx,'unknown',STAMP,env='development',key='development-call')
    call(ctx,'unknown',STAMP,env='development',key='development-call-2')
    old=current(ctx); switch(ctx,target)
    assert ctx['client'].get(BASE,headers=headers(old)).status_code==409
    response=ctx['client'].get(BASE,headers=headers(current(ctx)))
    assert response.status_code==200,response.text
    assert samples(response.text)[('nexus_unknown_inference_count','development')]==2
    assert 'staging' not in response.text


@pytest.mark.parametrize('error',[SQLAlchemyError('PRIVATE-DATABASE'),ValueError('PRIVATE-PARSER')])
def test_read_failure_is_not_a_healthy_zero_sample(ctx,monkeypatch,error):
    auth(ctx)
    def broken(*args):raise error
    monkeypatch.setattr(metrics,'signals',broken)
    for path in (BASE,BASE+'/preview'):
        response=ctx['client'].get(path)
        assert response.status_code==503 and response.json()['error']['code']=='METRICS_UNAVAILABLE'
        assert 'PRIVATE' not in response.text and '# TYPE' not in response.text


@pytest.mark.parametrize('bad',[True,-1,1.5,float('inf'),2**63])
def test_malformed_counts_do_not_emit_invalid_or_injected_samples(bad):
    reading={'sampled_at':STAMP,'values':{name:0 for name,_ in metrics.METRICS}}
    reading['values']['unknown_action_count']=bad
    with pytest.raises(ValueError):metrics.render(reading,'staging')


def test_render_rejects_unexpected_labels_fields_and_nonfinite_timestamp():
    reading={'sampled_at':STAMP,'values':{name:0 for name,_ in metrics.METRICS}}
    with pytest.raises(RuntimeError):metrics.render(reading,'staging"}\ninjected 1')
    reading['values']['PRIVATE-CUSTOM-LABEL']=1
    with pytest.raises(ValueError):metrics.render(reading,'staging')
    reading['values'].pop('PRIVATE-CUSTOM-LABEL');reading['sampled_at']=float('nan')
    with pytest.raises(ValueError):metrics.render(reading,'staging')
