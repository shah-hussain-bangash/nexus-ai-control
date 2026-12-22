"""Pair exports are fresh private snapshots and create no durable business effects."""
import pytest
from conftest import auth, assign_staging
from test_quotation_comparison import comparison, source, post
from test_quotation_evidence import counts
from test_document_lifecycle import replace
from nexus.db import User, KnowledgeDocument
from nexus.security import digest
from nexus.service import canonical

PATH='/v1/quotation-comparisons/evidence'

def export(ctx,data,role='owner',org='northstar'):
    headers,_=auth(ctx,role,org)
    return ctx['client'].post(PATH,headers=headers,json=data)

@pytest.mark.parametrize('currency',['AED','USD'])
def test_packet_recomputes_both_outcomes_and_contains_exact_private_input(ctx,currency):
    documents=[source(ctx,1),source(ctx,2)]
    data=comparison(documents);data['quotes'][1]['values']['currency']=currency
    response=export(ctx,data)
    assert response.status_code==200,response.text
    assert response.headers['cache-control']=='no-store'
    packet=response.json();p=packet['payload'];c=p['comparison']
    assert p['format']=='nexus-quotation-comparison-evidence' and p['format_version']==1
    assert p['comparison_input']==data
    assert p['scope']==c['scope']
    assert p['scope']['account_id']==ctx['client'].get('/v1/me').json()['user']['id']
    assert c['comparable'] is (currency=='AED')
    if currency=='USD':
        assert c['rows']==[] and c['totals'] is None and c['lower_entered_total'] is None
    else:assert c['totals']['total']['difference']=='-2.10'
    for index,document in enumerate(documents):
        assert c['quotes'][index]['review']['source']['content_hash']==document['content_hash']
    for name in ('all_development_complete','customer_acceptance','production_ready'):
        assert p[name] is False and c[name] is False
    for name in ('approval_granted','purchase_created','values_verified_from_source',
                 'item_equivalence_verified','supplier_identity_verified'):
        assert c[name] is False
    assert c['provider_calls']==0
    assert 'private-source-content-marker' not in response.text
    assert packet['integrity']=={'algorithm':'sha256','canonicalization':'sorted-ascii-json-v1',
        'digest':digest(canonical(p)),'authenticated_signature':False}

def test_repeated_pair_exports_create_no_records_or_connector_calls(ctx):
    data=comparison([source(ctx,1),source(ctx,2)])
    headers,_=auth(ctx);before=counts(ctx)
    for _ in range(2):
        response=ctx['client'].post(PATH,headers=headers,json=data)
        assert response.status_code==200,response.text
    assert counts(ctx)==before and ctx['connector'].count()==0

def test_export_rechecks_source_replacement_after_preview(ctx):
    documents=[source(ctx,1),source(ctx,2)];data=comparison(documents)
    assert post(ctx,data).status_code==200
    assert replace(ctx,documents[1]['id']).status_code==200
    response=export(ctx,data)
    assert response.status_code==409 and 'payload' not in response.json()
    assert response.json()['error']['code']=='QUOTATION_COMPARISON_SOURCE_CHANGED'

def test_export_rechecks_reader_access_to_both_sources(ctx):
    with ctx['db'].begin() as db:
        reader=User(id='pair-export-reader',org_id='northstar',email='pair@test.invalid',name='Pair reader',role='engineer')
        db.add(reader);db.flush();assign_staging(db,reader)
    documents=[source(ctx,1,allowed_roles=['engineer']),source(ctx,2,allowed_roles=['engineer'])]
    data=comparison(documents)
    assert export(ctx,data,role='engineer').status_code==200
    headers,_=auth(ctx)
    assert ctx['client'].put('/v1/documents/'+documents[1]['id']+'/access',headers=headers,
        json={'expected_version':1,'allowed_roles':[],'allowed_users':[],'note':'Revoke pair export access.'}).status_code==200
    response=export(ctx,data,role='engineer')
    assert response.status_code==404 and 'payload' not in response.json()

def test_csrf_permission_workspace_and_environment_are_rechecked(ctx):
    data=comparison([source(ctx,1,allowed_roles=['auditor']),source(ctx,2,allowed_roles=['auditor'])])
    assert ctx['client'].post(PATH,json=data).status_code==403
    assert export(ctx,data,role='auditor').status_code==403
    assert export(ctx,data,org='other').status_code==404
    headers,_=auth(ctx);headers['X-Nexus-Environment']='production'
    assert ctx['client'].post(PATH,headers=headers,json=data).status_code==409

@pytest.mark.parametrize('status',['deleted','inconsistent'])
def test_unavailable_source_withholds_entire_packet(ctx,status):
    documents=[source(ctx,1),source(ctx,2)]
    with ctx['db'].begin() as db:
        document=db.get(KnowledgeDocument,documents[1]['id'])
        if status=='deleted':document.status='deleted'
        else:document.content='changed without recorded hash'
    response=export(ctx,comparison(documents))
    assert response.status_code==(404 if status=='deleted' else 409)
    assert 'payload' not in response.json()

@pytest.mark.parametrize('patch',[{'compared_scope':False},{'compared_scope':1},{'item_refs':[]},{'unexpected':True}])
def test_export_reuses_strict_comparison_request(ctx,patch):
    data=comparison([source(ctx,1),source(ctx,2)]);data.update(patch)
    assert export(ctx,data).status_code==422
