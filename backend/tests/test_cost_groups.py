"""Operator ledger grouping over disposable rows; no provider or invoice access."""
import uuid,pytest
from sqlalchemy import select,func
from conftest import auth
from test_inference import setup
from nexus.db import InferenceCall,InferenceBudget,WorkbenchRun,WorkspaceAsset

URL='/v1/model-cost-groups'
NOTE='Reviewed synthetic monthly route attribution.'

def config(model,version=0):
    return {'expected_version':version,'groups':[{'id':'team-a','label':'Team A','models':[{'model_id':model,'expected_model_version':2}]}],'note':NOTE}

def policy(ctx,value,key='cost-group-policy-intent-0001',role='owner'):
    headers,_=auth(ctx,role);headers['Idempotency-Key']=key
    return ctx['client'].put(URL,headers=headers,json=value)

def report(ctx,period='2026-11',org='northstar',role='owner'):
    auth(ctx,role,org);return ctx['client'].get(URL,params={'period':period})

def call(ctx,model,status='completed',charged=0,reserved=0,period='2026-11',org='northstar',env='staging'):
    with ctx['db'].begin() as db:
        db.add(InferenceCall(org_id=org,env=env,author_id='synthetic',asset_id=model,asset_version=1,period=period,key_hash=uuid.uuid4().hex,request_hash='synthetic',status=status,reserved=reserved,charged=charged,input_rate='0',output_rate='0',result={'answer':'PRIVATE-COST-ANSWER','provider_key':'NEVER-EXPORT'}))


def test_default_unassigned_report_is_read_only_and_redacted(ctx,monkeypatch):
    _,body,sent=setup(ctx,monkeypatch);call(ctx,body['model_id'],charged=7)
    response=report(ctx);assert response.status_code==200,response.text
    data=response.json();assert data['policy']['version']==0 and data['report']['groups']==[]
    assert data['report']['unassigned']['spent_micro_usd']=='7' and data['report']['total']['calls']==1 and sent==[]
    assert 'PRIVATE-COST' not in response.text and 'NEVER-EXPORT' not in response.text and 'credential_ref' not in response.text and 'endpoint' not in response.text
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(WorkbenchRun))==0
        assert db.scalar(select(func.count()).select_from(InferenceBudget))==0


def test_group_and_unassigned_totals_partition_all_states_and_exact_scope(ctx,monkeypatch):
    _,body,sent=setup(ctx,monkeypatch);model=body['model_id']
    call(ctx,model,charged=7);call(ctx,model,status='reconciled',charged=5)
    call(ctx,model,status='pending',reserved=11);call(ctx,model,status='unknown',reserved=13)
    call(ctx,'legacy-route-without-asset',charged=3);call(ctx,'other-legacy-route',status='legacy-state',charged=999)
    call(ctx,model,charged=1000,org='other');call(ctx,model,charged=2000,env='development');call(ctx,model,charged=3000,period='2026-10')
    saved=policy(ctx,config(model));assert saved.status_code==201,saved.text
    data=report(ctx).json();group=data['report']['groups'][0];unassigned=data['report']['unassigned'];total=data['report']['total']
    assert group['spent_micro_usd']=='12' and group['held_micro_usd']=='24' and group['calls']==4
    assert group['charged_calls']==2 and group['pending_calls']==1 and group['unknown_calls']==1
    assert unassigned['spent_micro_usd']=='3' and unassigned['other_calls']==1 and unassigned['routes_with_calls']==2
    assert total['spent_micro_usd']=='15' and total['held_micro_usd']=='24' and total['calls']==6
    for name in ('calls','charged_calls','pending_calls','unknown_calls','other_calls','routes_with_calls'):
        assert total[name]==group[name]+unassigned[name]
    assert data['report']['mapping_version']==1 and data['report']['currency']=='USD' and sent==[]
    assert saved.json()['id'] not in str(ctx['client'].get('/v1/workbench').json()['runs'])


def test_amounts_above_javascript_integer_precision_remain_exact_decimal_strings(ctx,monkeypatch):
    _,body,_=setup(ctx,monkeypatch);model=body['model_id'];call(ctx,model,charged=9007199254740993);call(ctx,model,status='unknown',reserved=9007199254740995)
    policy(ctx,config(model));data=report(ctx).json()['report']
    assert data['total']['spent_micro_usd']=='9007199254740993' and data['total']['held_micro_usd']=='9007199254740995'
    assert data['groups'][0]['spent_micro_usd']=='9007199254740993'


def test_mapping_changes_reattribute_historical_month_without_touching_calls(ctx,monkeypatch):
    _,body,_=setup(ctx,monkeypatch);model=body['model_id'];call(ctx,model,charged=17,period='2024-02')
    first=policy(ctx,config(model)).json()
    revised=config(model,1);revised['groups'][0]['id']='team-b';revised['groups'][0]['label']='Team B'
    assert policy(ctx,revised,key='cost-group-policy-intent-0002').status_code==201
    data=report(ctx,'2024-02').json()['report'];assert data['groups'][0]['label']=='Team B' and data['groups'][0]['spent_micro_usd']=='17' and data['mapping_version']==2
    headers,_=auth(ctx)
    recovered=ctx['client'].post(URL+'/recover',headers=headers,json={'key':'cost-group-policy-intent-0001'}).json()
    assert recovered['id']==first['id'] and recovered['status']=='superseded'
    assert report(ctx,'2024-02').json()['policy']['version']==2
    with ctx['db']() as db:
        stored=db.scalar(select(InferenceCall));assert stored.status=='completed' and stored.charged==17
        assert db.scalar(select(func.count()).select_from(InferenceCall))==1


def test_archived_routes_can_be_attributed_without_changing_the_route(ctx,monkeypatch):
    _,body,_=setup(ctx,monkeypatch);model=body['model_id'];call(ctx,model,charged=9)
    with ctx['db'].begin() as db:db.get(WorkspaceAsset,model).status='archived'
    assert policy(ctx,config(model)).status_code==201
    assert report(ctx).json()['report']['groups'][0]['spent_micro_usd']=='9'
    with ctx['db']() as db:assert db.get(WorkspaceAsset,model).status=='archived'


@pytest.mark.parametrize('kind',['duplicate-model','duplicate-id','duplicate-label','reserved-label','too-many-groups','too-many-models','boolean-version'])
def test_invalid_mappings_rejected_before_write(ctx,monkeypatch,kind):
    _,body,_=setup(ctx,monkeypatch);value=config(body['model_id'])
    if kind=='duplicate-model':value['groups'].append({'id':'team-b','label':'Team B','models':value['groups'][0]['models']})
    if kind=='duplicate-id':value['groups'].append({'id':'team-a','label':'Team B','models':[]})
    if kind=='duplicate-label':value['groups'].append({'id':'team-b','label':'team a','models':[]})
    if kind=='reserved-label':value['groups'][0]['label']='Unassigned'
    if kind=='too-many-groups':value['groups']=[{'id':'g'+str(i),'label':'Group '+str(i),'models':[]} for i in range(21)]
    if kind=='too-many-models':value['groups']=[{'id':'g'+str(i),'label':'Group '+str(i),'models':[{'model_id':'route-'+str(n),'expected_model_version':1} for n in range(i*100,min((i+1)*100,201))]} for i in range(3)]
    if kind=='boolean-version':value['groups'][0]['models'][0]['expected_model_version']=True
    assert policy(ctx,value).status_code==422
    with ctx['db']() as db:assert db.scalar(select(func.count()).select_from(WorkbenchRun))==0


def test_stale_model_policy_missing_route_and_permission_checks(ctx,monkeypatch):
    _,body,_=setup(ctx,monkeypatch);value=config(body['model_id'])
    assert policy(ctx,value,role='auditor').status_code==403
    value['groups'][0]['models'][0]['expected_model_version']=1
    assert policy(ctx,value).status_code==409
    value['groups'][0]['models'][0]={'model_id':'foreign-route','expected_model_version':1}
    assert policy(ctx,value).status_code==404
    value=config(body['model_id']);headers,_=auth(ctx)
    assert ctx['client'].put(URL,headers=headers,json=value).status_code==422
    assert ctx['client'].put(URL,headers={'Idempotency-Key':'cost-group-no-csrf-intent'},json=value).status_code==403
    first=policy(ctx,value).json();assert policy(ctx,value).json()['id']==first['id']
    assert policy(ctx,{**value,'note':'Changed mapping reason.'}).status_code==409
    assert policy(ctx,value,key='cost-group-stale-policy-intent').status_code==409
    assert report(ctx,role='auditor').status_code==200


@pytest.mark.parametrize('period',['2026-13','2026-00','0000-01','2026-1','../data','2026-11-extra'])
def test_invalid_periods_rejected(ctx,period):assert report(ctx,period).status_code==422


def test_history_receipts_and_totals_do_not_cross_workspace_or_environment(ctx,monkeypatch):
    _,body,_=setup(ctx,monkeypatch);call(ctx,body['model_id'],charged=10);policy(ctx,config(body['model_id']))
    assert len(ctx['client'].get(URL+'/history').json()['items'])==1
    headers,_=auth(ctx,org='other');assert ctx['client'].get(URL,params={'period':'2026-11'}).json()['report']['total']['calls']==0
    assert ctx['client'].get(URL+'/history').json()['items']==[]
    assert ctx['client'].post(URL+'/recover',headers=headers,json={'key':'cost-group-policy-intent-0001'}).status_code==404
    auth(ctx);assert ctx['client'].get(URL,headers={'X-Nexus-Environment':'production'}).status_code==409


def test_final_history_slot_can_clear_mapping_without_deleting_costs(ctx,monkeypatch):
    _,body,_=setup(ctx,monkeypatch);model=body['model_id'];call(ctx,model,charged=23);policy(ctx,config(model))
    with ctx['db'].begin() as db:
        for i in range(198):db.add(WorkbenchRun(org_id='northstar',env='staging',author_id='synthetic',kind='model_cost_group_policy',status='superseded',duration_ms=0,result={'version':i+2,'groups':[],'note':NOTE}))
    assert policy(ctx,config(model,1),key='cost-group-over-capacity').status_code==429
    assert policy(ctx,{'expected_version':1,'groups':[],'note':NOTE},key='cost-group-final-clear').status_code==201
    data=report(ctx).json()['report'];assert data['groups']==[] and data['unassigned']['spent_micro_usd']=='23'


def test_ambiguous_persisted_mapping_fails_instead_of_double_counting(ctx,monkeypatch):
    _,body,_=setup(ctx,monkeypatch);model=body['model_id'];call(ctx,model,charged=7);saved=policy(ctx,config(model)).json()
    with ctx['db'].begin() as db:
        row=db.get(WorkbenchRun,saved['id']);value={**row.result};value['groups']=[*value['groups'],{'id':'duplicate','label':'Duplicate','models':[{'model_id':model,'reviewed_model_version':2}]}];row.result=value
    response=report(ctx);assert response.status_code==409 and response.json()['error']['code']=='COST_GROUP_POLICY_INCONSISTENT'
