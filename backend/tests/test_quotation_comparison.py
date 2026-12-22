"""Read-only quotation comparison requires one readable source pair and compatible scope."""
import copy
from decimal import Inexact, ROUND_DOWN, localcontext
import pytest
from pydantic import ValidationError
from sqlalchemy import select, func, event
from conftest import auth, assign_staging
from test_documents import payload
from test_quotation_review import body as values
from test_document_lifecycle import replace
from nexus.db import KnowledgeDocument, User, Action, Approval, WorkbenchRun, Audit
from nexus.quotation_review import calculate
from nexus.quotation_comparison import QuotationComparison, comparison_result, compare_documents
from nexus.runtime_context import bind_runtime_context
from fastapi import HTTPException


def comparison(documents=None):
    documents = documents or [{'id':'first-source','version':1,'content_hash':'a'*64},
                              {'id':'second-source','version':1,'content_hash':'b'*64}]
    return {'quotes':[
        {'document_id':documents[0]['id'],'label':'First quotation','values':values(documents[0])},
        {'document_id':documents[1]['id'],'label':'Second quotation','values':values(documents[1],
            lines=[{'description':'حساس sensor','quantity':'2','unit_price':'9','stated_total':'18'}],
            stated_subtotal='18',stated_tax='0.90',stated_total='18.90')}],
        'item_refs':['sensor-1'],'compared_scope':True}


def result(data):
    model=QuotationComparison(**data)
    reviews=[]
    for quote in model.quotes:
        report=calculate(quote.values)
        report['source']={'document_id':quote.document_id,'version':quote.values.expected_version,
                          'content_hash':quote.values.expected_content_hash,'environment':'staging'}
        reviews.append(report)
    return comparison_result(model,reviews,{'workspace_id':'northstar','account_id':'reviewer','environment':'staging'})


def source(ctx,index,org='northstar',**changes):
    headers,_=auth(ctx,org=org);headers['Idempotency-Key']='comparison-source-key-'+str(index)
    response=ctx['client'].post('/v1/documents',headers=headers,json=payload(
        text='private-source-content-marker '+str(index),title='Quotation source '+str(index),**changes))
    assert response.status_code==201,response.text
    return response.json()


def post(ctx,data,role='owner'):
    headers,_=auth(ctx,role)
    return ctx['client'].post('/v1/quotation-comparisons',headers=headers,json=data)


def test_exact_cent_differences_and_lower_entered_total_do_not_grant_authority():
    report=result(comparison())
    assert report['comparable'] is True and report['reasons']==[]
    assert report['rows']==[{'position':1,'item_ref':'sensor-1','first':'20.00','second':'18.00','difference':'-2.00'}]
    assert report['totals']['total']=={'first':'21.00','second':'18.90','difference':'-2.10'}
    assert report['lower_entered_total']=='second'
    for flag in ('values_verified_from_source','item_equivalence_verified','supplier_identity_verified',
                 'approval_granted','purchase_created','all_development_complete','customer_acceptance','production_ready'):
        assert report[flag] is False
    assert report['provider_calls']==0


def test_equal_totals_and_equivalent_numeric_spellings_are_supported():
    data=comparison()
    data['quotes'][1]['values']=copy.deepcopy(data['quotes'][0]['values'])
    data['quotes'][1]['values'].update(expected_content_hash='b'*64,tax_percent='5.000')
    data['quotes'][1]['values']['lines'][0]['quantity']='2.000'
    report=result(data)
    assert report['comparable'] and report['lower_entered_total']=='equal'
    assert report['totals']['total']['difference']=='0.00'


@pytest.mark.parametrize('change,reason',[
    (lambda d:d['quotes'][1]['values'].update(currency='USD'),'currency_mismatch'),
    (lambda d:d['quotes'][0]['values'].update(stated_total='22'),'arithmetic:first'),
    (lambda d:d['quotes'][1]['values'].update(stated_total='19'),'arithmetic:second'),
    (lambda d:d['quotes'][1]['values']['lines'][0].update(quantity='3'),'quantity:1'),
    (lambda d:d['quotes'][1]['values'].update(tax_percent='0'),'tax_rate_mismatch'),
    (lambda d:d['item_refs'].append('another-item'),'line_count_mismatch'),
])
def test_scope_or_arithmetic_differences_withhold_all_ranked_differences(change,reason):
    data=comparison();change(data);report=result(data)
    assert report['comparable'] is False and reason in report['reasons']
    assert report['rows']==[] and report['totals'] is None and report['lower_entered_total'] is None


@pytest.mark.parametrize('change',[
    lambda d:d.update(compared_scope=False),
    lambda d:d.update(compared_scope=1),
    lambda d:d.update(compared_scope='true'),
    lambda d:d.update(item_refs=[]),
    lambda d:d.update(item_refs=['x']*26),
    lambda d:d.update(item_refs=['x',' x ']),
    lambda d:d.update(item_refs=['bad\nreference']),
    lambda d:d['quotes'][1].update(document_id='first-source'),
    lambda d:d['quotes'][1].update(label='First quotation'),
    lambda d:d['quotes'][1].update(label=' '),
    lambda d:d['quotes'].pop(),
    lambda d:d.update(extra='not supported'),
])
def test_comparison_contract_requires_two_distinct_sources_unique_mapping_and_confirmation(change):
    data=comparison();change(data)
    with pytest.raises(ValidationError):QuotationComparison(**data)


def test_ambient_decimal_context_does_not_change_comparison_amounts():
    data=comparison();expected=result(data)
    with localcontext() as context:
        context.prec=2;context.rounding=ROUND_DOWN;context.traps[Inexact]=True
        assert result(data)==expected


def test_large_valid_cent_values_are_compared_without_float_rounding():
    data=comparison()
    for index,amount in enumerate(('999999999.99','999999999.98')):
        data['quotes'][index]['values'].update(lines=[{'description':'bounded','quantity':'1','unit_price':amount,'stated_total':amount}],
            stated_subtotal=amount,tax_percent='0',stated_tax='0',stated_total=amount)
    assert result(data)['totals']['total']['difference']=='-0.01'


def test_maximum_mapped_basket_and_bilingual_case_sensitive_refs():
    data=comparison();data['item_refs']=['حساس-'+str(i) for i in range(25)]
    for index,amount in enumerate(('1','2')):
        total='25' if index==0 else '50'
        data['quotes'][index]['values'].update(lines=[{'description':'row','quantity':'1','unit_price':amount,'stated_total':amount} for _ in range(25)],
            stated_subtotal=total,tax_percent='0',stated_tax='0',stated_total=total)
    report=result(data)
    assert report['comparable'] and len(report['rows'])==25 and report['totals']['total']['difference']=='25.00'


def test_real_source_pair_is_read_once_and_comparison_saves_no_records_or_effects(ctx):
    documents=[source(ctx,1),source(ctx,2)]
    data=comparison(documents)
    headers,_=auth(ctx)
    def counts():
        with ctx['db']() as db:
            return [db.scalar(select(func.count()).select_from(model)) for model in (KnowledgeDocument,Action,Approval,WorkbenchRun,Audit)]
    before=counts();reads=[]
    def observed(conn,cursor,statement,parameters,context,many):
        if statement.lstrip().lower().startswith('select') and 'from knowledge_documents' in statement.lower():
            reads.append(statement)
    event.listen(ctx['app'].state.engine,'before_cursor_execute',observed)
    try:
        response=ctx['client'].post('/v1/quotation-comparisons',headers=headers,json=data)
    finally:
        event.remove(ctx['app'].state.engine,'before_cursor_execute',observed)
    assert response.status_code==200,response.text
    assert response.headers['cache-control']=='no-store'
    assert response.json()['comparable'] is True and len(reads)==1
    assert 'private-source-content-marker' not in response.text
    assert response.json()['quotes'][1]['review']['source']['document_id']==documents[1]['id']
    assert counts()==before and ctx['connector'].count()==0


def test_any_changed_or_inconsistent_source_prevents_a_partial_comparison(ctx):
    documents=[source(ctx,1),source(ctx,2)]
    data=comparison(documents)
    assert replace(ctx,documents[1]['id']).status_code==200
    response=post(ctx,data)
    assert response.status_code==409 and response.json()['error']['code']=='QUOTATION_COMPARISON_SOURCE_CHANGED'
    assert 'quotes' not in response.json()
    documents[1]=ctx['client'].get('/v1/documents/'+documents[1]['id']).json()
    data=comparison(documents)
    with ctx['db'].begin() as db:db.get(KnowledgeDocument,documents[0]['id']).content='changed without its hash'
    response=post(ctx,data)
    assert response.status_code==409 and response.json()['error']['code']=='QUOTATION_COMPARISON_SOURCE_UNAVAILABLE'


def test_current_shared_reader_loses_comparison_access_when_either_source_is_revoked(ctx):
    with ctx['db'].begin() as db:
        reader=User(id='comparison-reader',org_id='northstar',email='comparison-reader@test.invalid',name='Comparison reader',role='engineer')
        db.add(reader);db.flush();assign_staging(db,reader)
    documents=[source(ctx,1,allowed_roles=['engineer']),source(ctx,2,allowed_roles=['engineer'])]
    data=comparison(documents)
    assert post(ctx,data,role='engineer').status_code==200
    headers,_=auth(ctx)
    assert ctx['client'].put('/v1/documents/'+documents[1]['id']+'/access',headers=headers,
        json={'expected_version':1,'allowed_roles':[],'allowed_users':[],'note':'Revoke a quotation source reader.'}).status_code==200
    response=post(ctx,data,role='engineer')
    assert response.status_code==404 and 'quotes' not in response.json()


def test_missing_deleted_foreign_or_foreign_environment_source_is_not_partially_disclosed(ctx):
    documents=[source(ctx,1),source(ctx,2,org='other')]
    response=post(ctx,comparison(documents))
    assert response.status_code==404 and 'quotes' not in response.json()
    documents[1]=source(ctx,3)
    with ctx['db'].begin() as db:db.get(KnowledgeDocument,documents[1]['id']).status='deleted'
    assert post(ctx,comparison(documents)).status_code==404
    with ctx['db']() as db:
        owner=db.scalar(select(User).where(User.org_id=='northstar',User.role=='owner'))
        bind_runtime_context(db,owner.org_id,'production')
        with pytest.raises(HTTPException) as denied:compare_documents(db,owner,QuotationComparison(**comparison(documents)))
        assert denied.value.status_code==404


def test_route_requires_csrf_and_operating_permission_and_rejects_context_switching(ctx):
    documents=[source(ctx,1,allowed_roles=['auditor']),source(ctx,2,allowed_roles=['auditor'])]
    data=comparison(documents)
    assert ctx['client'].post('/v1/quotation-comparisons',json=data).status_code==403
    assert post(ctx,data,role='auditor').status_code==403
    headers,_=auth(ctx);headers['X-Nexus-Environment']='production'
    assert ctx['client'].post('/v1/quotation-comparisons',headers=headers,json=data).status_code==409
