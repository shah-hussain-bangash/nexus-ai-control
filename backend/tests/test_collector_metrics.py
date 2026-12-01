"""Synthetic collector credentials and disposable database scopes only."""
import pytest
from conftest import auth
from test_local_switching import prepare, current, headers, switch
from test_operational_alerts import call
from nexus.db import User, WorkspaceEnvironment, EnvironmentAssignment
from nexus import collector_metrics as collector
from nexus.config import Settings
from nexus.secret_inputs import read_secret, SecretInputError

TOKEN = 'synthetic-scoped-collector-'+'x'*40
PATH = '/metrics/operational'
HEADER = collector.HEADER
STATUS = '/v1/operational-metrics/collector-status'


def configure(ctx,environment='staging'):
    _,owner = auth(ctx)
    settings = ctx['settings']
    settings.operational_metrics_token=TOKEN
    settings.operational_metrics_workspace='northstar'
    settings.operational_metrics_environment=environment
    settings.operational_metrics_owner_id=owner
    settings.validate()
    return owner


def scrape(ctx,token=TOKEN,**kwargs):
    ctx['client'].cookies.clear()
    return ctx['client'].get(PATH,headers={HEADER:token},**kwargs)


def test_disabled_by_default_and_owner_status_contains_no_binding_values(ctx):
    assert ctx['client'].get(PATH).status_code==404
    auth(ctx)
    assert ctx['client'].get(STATUS).json()['state']=='disabled'
    owner=configure(ctx)
    response=ctx['client'].get(STATUS)
    assert response.status_code==200 and response.json()['state']=='authorized'
    assert TOKEN not in response.text and owner not in response.text and 'northstar' not in response.text
    assert TOKEN not in repr(ctx['settings'])


def test_cookie_free_token_reads_only_fixed_scope_and_ignores_no_browser_selection(ctx):
    target=prepare(ctx,key='development')
    owner=configure(ctx,'development')
    call(ctx,'unknown',1,key='staging',env='staging')
    call(ctx,'unknown',1,key='development1',env='development')
    call(ctx,'unknown',1,key='development2',env='development')
    call(ctx,'unknown',1,key='other',org='other',env='staging')
    assert ctx['client'].get(STATUS).json()['state']=='not_bound_here'
    response=scrape(ctx)
    assert response.status_code==200,response.text
    assert 'nexus_unknown_inference_count{environment="development"} 2\n' in response.text
    assert 'staging' not in response.text and TOKEN not in response.text and owner not in response.text
    assert response.headers['cache-control']=='no-store'
    auth(ctx); switch(ctx,target)
    assert ctx['client'].get(STATUS,headers=headers(current(ctx))).json()['state']=='authorized'


def test_machine_token_cannot_replace_owner_session_or_legacy_metrics_token(ctx):
    configure(ctx)
    ctx['settings'].metrics_token='synthetic-legacy-metrics-'+'z'*40
    ctx['client'].cookies.clear()
    assert ctx['client'].get(PATH).status_code==403
    assert scrape(ctx,token=ctx['settings'].metrics_token).status_code==403
    assert ctx['client'].get('/v1/operational-metrics',headers={HEADER:TOKEN}).status_code==401
    assert ctx['client'].get('/metrics',headers={'X-Nexus-Metrics-Token':TOKEN}).status_code==403
    assert ctx['client'].get(PATH,headers=[(HEADER,TOKEN),(HEADER,TOKEN)]).status_code==403


@pytest.mark.parametrize('selector', ['query','context','cookie'])
def test_valid_credential_cannot_choose_another_scope(ctx,selector):
    configure(ctx)
    if selector=='cookie':
        result=ctx['client'].get(PATH,headers={HEADER:TOKEN})
    else:
        ctx['client'].cookies.clear()
        result=ctx['client'].get(PATH+'?environment=other' if selector=='query' else PATH,
            headers={HEADER:TOKEN,**({'X-Nexus-Environment':'other'} if selector=='context' else {})})
    assert result.status_code==400 and result.json()['error']['code']=='SCOPED_METRICS_SELECTORS_FORBIDDEN'
    assert '# TYPE' not in result.text


@pytest.mark.parametrize('revocation',['inactive','role','membership','environment','workspace'])
def test_live_authorizing_binding_is_checked_for_every_scrape(ctx,revocation):
    owner=configure(ctx)
    with ctx['db'].begin() as db:
        if revocation=='inactive':db.get(User,owner).active=0
        if revocation=='role':db.get(User,owner).role='auditor'
        if revocation=='membership':db.delete(db.get(EnvironmentAssignment,(owner,'northstar','staging')))
        if revocation=='environment':db.get(WorkspaceEnvironment,('northstar','staging')).state='suspended'
        if revocation=='workspace':ctx['settings'].operational_metrics_owner_id='other-user'
    result=scrape(ctx)
    assert result.status_code==403 and result.json()['error']['code']=='SCOPED_METRICS_BINDING_REVOKED'


def test_revocation_during_read_withholds_the_pending_response(ctx,monkeypatch):
    owner=configure(ctx)
    original=collector.collect
    def revoke_after_read(db,user):
        sample=original(db,user)
        with ctx['db'].begin() as transaction:transaction.get(User,owner).active=0
        return sample
    monkeypatch.setattr(collector,'collect',revoke_after_read)
    response=scrape(ctx)
    assert response.status_code==409 and '# TYPE' not in response.text


@pytest.mark.parametrize('change', [
    {'operational_metrics_token':''}, {'operational_metrics_workspace':''},
    {'operational_metrics_owner_id':'PRIVATE/INVALID'}, {'operational_metrics_environment':'PRIVATE\ninjected'},
    {'operational_metrics_token':'short'}, {'operational_metrics_token':'x'*31+'\n'},
    {'operational_metrics_token':'ع'*40}, {'operational_metrics_token':'x'*31+' '},
])
def test_partial_or_invalid_configuration_fails_without_echoing_inputs(ctx,change):
    configure(ctx)
    for key,value in change.items():setattr(ctx['settings'],key,value)
    with pytest.raises(RuntimeError) as error:ctx['settings'].validate()
    assert 'PRIVATE' not in str(error.value) and TOKEN not in str(error.value)


def test_token_must_be_distinct_and_pilot_binding_is_staging_only(ctx):
    configure(ctx)
    ctx['settings'].operational_metrics_token=ctx['settings'].secret
    with pytest.raises(RuntimeError):collector.validate_collector(ctx['settings'])
    ctx['settings'].operational_metrics_token=TOKEN
    ctx['settings'].mode='pilot';ctx['settings'].operational_metrics_environment='development'
    with pytest.raises(RuntimeError,match='staging'):collector.validate_collector(ctx['settings'])


def test_mounted_credential_is_resolved_at_startup_without_showing_path(monkeypatch,tmp_path):
    monkeypatch.chdir(tmp_path)
    name='NEXUS_OPERATIONAL_METRICS_TOKEN'
    monkeypatch.delenv(name,raising=False)
    path=tmp_path/'private-token';path.write_text(TOKEN+'\n')
    monkeypatch.setenv(name+'_FILE',str(path))
    settings=Settings.from_env()
    assert settings.operational_metrics_token==TOKEN
    path.write_text('rotated-synthetic-token-'+'y'*40)
    assert settings.operational_metrics_token==TOKEN
    assert Settings.from_env().operational_metrics_token!=TOKEN
    monkeypatch.setenv(name,TOKEN)
    with pytest.raises(SecretInputError):read_secret(name)
