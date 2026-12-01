"""Read-only outcome filtering over disposable inference history."""
import hashlib
import hmac
import jwt
import pytest
from conftest import auth
from nexus.db import InferenceCall

URL='/v1/inference-calls'
STATES=('answer','truncated','refused','filtered')


def records(ctx):
    _, owner=auth(ctx)
    with ctx['db'].begin() as db:
        for i,state in enumerate((*STATES,None,'future_state')):
            for n in range(3):
                db.add(InferenceCall(id=f'outcome-{i}-{n}',org_id='northstar',env='staging',
                    key_hash=f'outcome-{i}-{n}',request_hash='synthetic',author_id=owner,asset_id='route-ref',
                    asset_version=1,period='2026-12',status='completed',reserved=1,charged=1,
                    input_rate='1',output_rate='1',created=1000,
                    result={'answer':'PRIVATE synthetic text',**({'response_state':state} if state else {})}))
        for id,status,org,env in [('pending','pending','northstar','staging'),
                ('unknown','unknown','northstar','staging'),('reconciled','reconciled','northstar','staging'),
                ('foreign','completed','other','staging'),('other-env','completed','northstar','development')]:
            db.add(InferenceCall(id=id,org_id=org,env=env,key_hash=id,request_hash='synthetic',author_id=owner,
                asset_id='route-ref',asset_version=1,period='2026-12',status=status,reserved=1,
                input_rate='1',output_rate='1',created=1000,result={'response_state':'truncated'}))


@pytest.mark.parametrize('outcome',(*STATES,'unclassified'))
def test_outcome_filters_page_before_limit_and_preserve_scopes(ctx,outcome):
    records(ctx);cursor='';ids=[]
    while True:
        response=ctx['client'].get(URL,params={'outcome':outcome,'limit':1,'cursor':cursor})
        assert response.status_code==200,response.text
        page=response.json();ids.extend(item['id'] for item in page['items'])
        if not page['has_more']:break
        cursor=page['next_cursor']
    expected=[4,5] if outcome=='unclassified' else [STATES.index(outcome)]
    assert set(ids)=={f'outcome-{i}-{n}' for i in expected for n in range(3)}
    assert len(ids)==len(set(ids))
    assert ctx['connector'].count()==0
    assert ctx['client'].get(URL,params={'outcome':outcome,'q':'route-ref'}).json()['items']
    assert ctx['client'].get(URL,params={'outcome':outcome,'q':'PRIVATE'}).json()['items']==[]
    assert ctx['client'].get(URL,params={'outcome':outcome,'status':'unknown'}).json()['items']==[]


def test_outcome_cursor_is_bound_and_legacy_cursor_only_supports_all(ctx):
    records(ctx)
    page=ctx['client'].get(URL,params={'outcome':'truncated','limit':1}).json()
    cursor=page['next_cursor']
    for changed in ({'outcome':'refused'},{'outcome':'all'},{'outcome':'truncated','status':'completed'},
                    {'outcome':'truncated','q':'route-ref'}):
        assert ctx['client'].get(URL,params={'cursor':cursor,**changed}).status_code==400
    key=hmac.new(ctx['settings'].secret.encode(),b'nexus-inference-pages-v1',hashlib.sha256).digest()
    data=jwt.decode(cursor,key,algorithms=['HS256'],audience='nexus-inference-history')
    del data['outcome']
    legacy=jwt.encode(data,key,algorithm='HS256')
    assert ctx['client'].get(URL,params={'cursor':legacy}).status_code==200
    assert ctx['client'].get(URL,params={'cursor':legacy,'outcome':'truncated'}).status_code==400
    auth(ctx,org='other')
    assert ctx['client'].get(URL,params={'cursor':cursor,'outcome':'truncated'}).status_code==400


def test_outcome_validation_and_legacy_default(ctx):
    assert ctx['client'].get(URL,params={'outcome':'answer'}).status_code==401
    records(ctx)
    for value in ('completed','unknown','invalid','answer '*100):
        assert ctx['client'].get(URL,params={'outcome':value}).status_code==422
    page=ctx['client'].get(URL,params={'limit':25}).json()
    assert len(page['items'])==21
    assert len(ctx['client'].get(URL,params={'outcome':'answer'}).json()['items'])==3


def test_filtering_never_restores_retained_or_acl_withheld_text(ctx):
    records(ctx)
    with ctx['db'].begin() as db:
        db.get(InferenceCall,'outcome-1-0').result={'response_state':'truncated','answer':'PRIVATE',
            'answer_retention':{'removed':True}}
        db.get(InferenceCall,'outcome-1-1').result={'response_state':'truncated','answer':'PRIVATE',
            'evidence_source':'document_library','citations':[]}
    page=ctx['client'].get(URL,params={'outcome':'truncated'}).json()
    by_id={item['id']:item for item in page['items']}
    for id in ('outcome-1-0','outcome-1-1'):
        assert by_id[id]['result']['withheld'] and 'answer' not in by_id[id]['result']
        assert 'PRIVATE' not in str(by_id[id])
