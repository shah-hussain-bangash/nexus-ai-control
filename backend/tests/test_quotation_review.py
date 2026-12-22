"""Quotation arithmetic is a read-only, current-source human review aid."""
from decimal import Inexact, ROUND_DOWN, localcontext
import pytest
from pydantic import ValidationError
from sqlalchemy import select, func
from fastapi import HTTPException
from conftest import auth, assign_staging
from test_documents import upload
from test_document_lifecycle import replace
from nexus.db import KnowledgeDocument, DocumentChunk, User
from nexus.quotation_review import QuotationReview, calculate, review_document
from nexus.runtime_context import bind_runtime_context


def body(document=None, **changes):
    document = document or {'version': 1, 'content_hash': 'a'*64}
    return {'expected_version': document['version'], 'expected_content_hash': document['content_hash'],
            'currency': 'AED', 'lines': [{'description': 'مضخة pump', 'quantity': '2',
                'unit_price': '10.00', 'stated_total': '20.00'}],
            'stated_subtotal': '20.00', 'tax_percent': '5',
            'stated_tax': '1.00', 'stated_total': '21.00',
            'compared_with_source': True, **changes}


def call(ctx, document, changes=None, role='owner', org='northstar'):
    headers, _ = auth(ctx, role, org)
    return ctx['client'].post('/v1/documents/'+document['id']+'/quotation-review',
                              headers=headers, json=body(document, **(changes or {})))


def test_exact_decimal_arithmetic_comparison_does_not_evaluate_supplier_or_grant_approval():
    result = calculate(QuotationReview(**body()))
    assert result['arithmetic_consistent'] is True and result['mismatches'] == []
    assert result['lines'][0] == {'position': 1, 'calculated': '20.00', 'stated': '20.00', 'difference': '0.00', 'matches': True}
    assert result['summary']['total']['calculated'] == '21.00'
    assert result['provider_calls'] == 0
    for flag in ('values_verified_from_source', 'approval_granted', 'purchase_created'):
        assert result[flag] is False


def test_half_up_line_rounding_precedes_sum_and_single_tax_rounding():
    line = {'description': 'fractional quantity', 'quantity': '0.1', 'unit_price': '0.05', 'stated_total': '0.01'}
    values = body(lines=[line, line], stated_subtotal='0.02', tax_percent='50',
                  stated_tax='0.01', stated_total='0.03')
    result = calculate(QuotationReview(**values))
    assert result['arithmetic_consistent'] is True
    assert result['summary']['subtotal']['calculated'] == '0.02'
    assert result['summary']['tax']['calculated'] == '0.01'


def test_differences_are_stated_minus_calculated_and_include_all_line_and_total_checks():
    values = body(stated_subtotal='21.00', stated_tax='0.90', stated_total='23')
    values['lines'][0]['stated_total'] = '19.90'
    result = calculate(QuotationReview(**values))
    assert result['mismatches'] == ['line:1', 'subtotal', 'tax', 'total']
    assert result['lines'][0]['difference'] == '-0.10'
    assert result['summary']['subtotal']['difference'] == '1.00'
    assert result['summary']['tax']['difference'] == '-0.10'
    assert result['summary']['total']['difference'] == '2.00'
    assert result['arithmetic_consistent'] is False


def test_ambient_decimal_precision_rounding_and_traps_cannot_change_the_result():
    request = QuotationReview(**body())
    expected = calculate(request)
    with localcontext() as context:
        context.prec = 2
        context.rounding = ROUND_DOWN
        context.traps[Inexact] = True
        assert calculate(request) == expected


@pytest.mark.parametrize('value', [1, True, None, 'NaN', 'Infinity', '-1', '+1', '1e2',
    '01', '1,000', '١٢', '1.001', '1\n', ' 1', '1000000000'])
def test_money_inputs_are_bounded_plain_decimal_strings(value):
    with pytest.raises(ValidationError):
        QuotationReview(**body(stated_total=value))


@pytest.mark.parametrize('changes', [
    {'expected_version': True}, {'expected_version': 0},
    {'expected_content_hash': 'a'*63}, {'expected_content_hash': 'a'*64+'\n'},
    {'currency': 'JPY'}, {'compared_with_source': False}, {'compared_with_source': 1},
    {'compared_with_source': 'true'}, {'tax_percent': '100.001'}, {'tax_percent': '-1'},
    {'tax_percent': '5.0001'}, {'lines': []}, {'unknown_field': 'unused'},
])
def test_request_contract_limits_and_explicit_review_are_required(changes):
    with pytest.raises(ValidationError):
        QuotationReview(**body(**changes))


@pytest.mark.parametrize('field,value', [('quantity','0'), ('quantity','0.000'),
    ('quantity','1000000'), ('quantity','1.0001'), ('unit_price','0.001'),
    ('description',' '), ('description','x'*121)])
def test_line_values_are_explicit_positive_quantities_and_two_decimal_prices(field, value):
    values = body()
    values['lines'][0][field] = value
    with pytest.raises(ValidationError):
        QuotationReview(**values)


def test_maximum_line_count_and_large_bounded_values_remain_exact():
    values = body()
    values['lines'] = [{'description': 'bounded', 'quantity': '999999.999',
                       'unit_price': '999999999.99', 'stated_total': '0'}] * 25
    result = calculate(QuotationReview(**values))
    assert result['lines'][0]['calculated'] == '999999998990000.00'
    assert len(result['lines']) == 25 and result['arithmetic_consistent'] is False
    with pytest.raises(ValidationError):
        QuotationReview(**{**values, 'lines': values['lines']*2})


def test_zero_price_zero_tax_and_equivalent_decimal_spelling_are_supported():
    values = body(lines=[{'description':'free item','quantity':'0.001','unit_price':'0','stated_total':'0.0'}],
                  stated_subtotal='0', tax_percent='0', stated_tax='0.00', stated_total='0')
    assert calculate(QuotationReview(**values))['arithmetic_consistent'] is True
    assert calculate(QuotationReview(**body(tax_percent='100', stated_tax='20', stated_total='40')))['arithmetic_consistent'] is True


def test_current_source_snapshot_readonly_response_and_no_sensitive_source_echo(ctx):
    document = upload(ctx, text='quotationreviewneedle pump quantity 2 price 10 total 21')
    headers, _ = auth(ctx)
    with ctx['db']() as db:
        before = (db.scalar(select(func.count()).select_from(KnowledgeDocument)),
                  db.scalar(select(func.count()).select_from(DocumentChunk)))
    response = ctx['client'].post('/v1/documents/'+document['id']+'/quotation-review',
                                  headers=headers, json=body(document))
    assert response.status_code == 200, response.text
    result = response.json()
    assert response.headers['cache-control'] == 'no-store'
    assert result['source'] == {'document_id': document['id'], 'version': 1,
                                'content_hash': document['content_hash'], 'environment': 'staging'}
    assert result['arithmetic_consistent'] is True
    assert 'quotationreviewneedle' not in str(result)
    with ctx['db']() as db:
        assert before == (db.scalar(select(func.count()).select_from(KnowledgeDocument)),
                          db.scalar(select(func.count()).select_from(DocumentChunk)))
        assert db.get(KnowledgeDocument, document['id']).version == 1


def test_route_requires_csrf_operate_role_and_current_workspace_source_acl(ctx):
    document = upload(ctx, allowed_roles=['auditor'])
    assert ctx['client'].post('/v1/documents/'+document['id']+'/quotation-review', json=body(document)).status_code == 403
    assert call(ctx, document, role='auditor').status_code == 403
    assert call(ctx, document, org='other').status_code == 404
    with ctx['db'].begin() as db:
        reader = User(id='quotation-engineer', org_id='northstar', email='quotation@test.invalid',
                      name='Quotation reviewer', role='engineer')
        db.add(reader); db.flush(); assign_staging(db, reader)
    assert call(ctx, document, role='engineer').status_code == 404


def test_shared_operating_reader_loses_review_access_when_acl_is_revoked(ctx):
    with ctx['db'].begin() as db:
        reader = User(id='quotation-reader', org_id='northstar', email='quotation-reader@test.invalid',
                      name='Quotation reader', role='engineer')
        db.add(reader); db.flush(); assign_staging(db, reader)
    document = upload(ctx, allowed_roles=['engineer'])
    assert call(ctx, document, role='engineer').status_code == 200
    headers, _ = auth(ctx)
    assert ctx['client'].put('/v1/documents/'+document['id']+'/access', headers=headers,
        json={'expected_version':1,'allowed_roles':[],'allowed_users':[],'note':'Revoke quotation reader access.'}).status_code == 200
    assert call(ctx, document, role='engineer').status_code == 404
    assert call(ctx, document).status_code == 409


def test_replaced_deleted_corrupt_and_unpublished_sources_cannot_be_checked(ctx):
    document = upload(ctx)
    assert replace(ctx, document['id']).status_code == 200
    response = call(ctx, document)
    assert response.status_code == 409 and response.json()['error']['code'] == 'QUOTATION_SOURCE_CHANGED'
    current = ctx['client'].get('/v1/documents/'+document['id']).json()
    with ctx['db'].begin() as db:
        db.get(KnowledgeDocument, document['id']).content = 'out of band changed text'
    response = call(ctx, current)
    assert response.status_code == 409 and response.json()['error']['code'] == 'QUOTATION_SOURCE_UNAVAILABLE'
    with ctx['db'].begin() as db:
        db.get(KnowledgeDocument, document['id']).status = 'deleted'
    assert call(ctx, current).status_code == 404
    from test_ingestion import create
    intake = create(ctx)
    assert call(ctx, {**document, 'id': intake['id']}).status_code == 404


def test_internal_environment_binding_does_not_reuse_another_source(ctx):
    document = upload(ctx)
    request = QuotationReview(**body(document))
    with ctx['db']() as db:
        owner = db.scalar(select(User).where(User.org_id=='northstar', User.role=='owner'))
        bind_runtime_context(db, owner.org_id, 'production')
        with pytest.raises(HTTPException) as denied:
            review_document(db, owner, document['id'], request)
        assert denied.value.status_code == 404


def test_public_caller_cannot_choose_a_different_environment(ctx):
    document = upload(ctx)
    headers, _ = auth(ctx); headers['X-Nexus-Environment'] = 'production'
    result = ctx['client'].post('/v1/documents/'+document['id']+'/quotation-review',
                                headers=headers, json=body(document))
    assert result.status_code == 409
