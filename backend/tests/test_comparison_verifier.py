"""Offline comparison consistency uses shared contracts and never live authority."""
import copy
from dataclasses import replace as relabel
from types import SimpleNamespace
import pytest
from pydantic import ValidationError
from conftest import auth
from test_quotation_comparison import comparison, result, source
from test_quotation_verifier import raw, seal
from test_document_lifecycle import replace
from nexus.quotation_comparison import QuotationComparison
from nexus.comparison_evidence import build_comparison_evidence
from nexus.comparison_values import validate_comparison, InvalidComparisonValues
from nexus.quotation_values import InvalidQuotationValues
from nexus.comparison_verifier import (
    ExpectedComparison,ExpectedComparedSource,verify_comparison_report,MAX_BYTES,
)
from nexus.evidence_verifier import InvalidEvidence

EXPECTED=ExpectedComparison('northstar','reviewer','staging',
    ExpectedComparedSource('first-source',1,'a'*64,'First quotation'),
    ExpectedComparedSource('second-source',1,'b'*64,'Second quotation'),('sensor-1',))

def packet(data=None):
    data=data or comparison()
    return build_comparison_evidence(QuotationComparison(**data),result(data),
                                    SimpleNamespace(org_id='northstar',id='reviewer'))

def test_valid_comparison_checks_both_pins_and_omits_private_values_from_summary():
    report=verify_comparison_report(raw(packet()),EXPECTED)
    assert report['packet_consistent'] and report['comparable'] and report['arithmetic_consistent']
    assert report['source_count']==2 and report['item_count']==1 and report['reason_count']==0
    for name in ('authenticated_signature','source_freshness_verified','values_verified_from_source',
                 'item_equivalence_verified','supplier_identity_verified','independent_review_verified',
                 'approval_granted','purchase_created','all_development_complete','customer_acceptance','production_ready'):
        assert report[name] is False
    for private in ('First quotation','sensor-1','first-source','reviewer','a'*64):
        assert private not in str(report)

@pytest.mark.parametrize('change',[
    lambda d:d['quotes'][1]['values'].update(currency='USD'),
    lambda d:d['quotes'][0]['values'].update(stated_total='22'),
    lambda d:d['quotes'][1]['values']['lines'][0].update(quantity='3'),
    lambda d:d['quotes'][1]['values'].update(tax_percent='0'),
    lambda d:d['item_refs'].append('second-item'),
])
def test_recorded_incompatibility_is_consistent_without_becoming_comparable(change):
    data=comparison();change(data);value=packet(data)
    report=verify_comparison_report(raw(value),relabel(EXPECTED,item_refs=tuple(data['item_refs'])))
    assert report['packet_consistent'] and report['comparable'] is False and report['reason_count']>0
    value['payload']['comparison']['lower_entered_total']='second';seal(value)
    with pytest.raises(InvalidEvidence):verify_comparison_report(raw(value),EXPECTED)

@pytest.mark.parametrize('expected',[
    relabel(EXPECTED,workspace_id='other'),relabel(EXPECTED,account_id='other'),
    relabel(EXPECTED,environment='production'),relabel(EXPECTED,item_refs=('other',)),
    relabel(EXPECTED,first=EXPECTED.second,second=EXPECTED.first),
    relabel(EXPECTED,second=relabel(EXPECTED.second,document_version=2)),
    relabel(EXPECTED,second=relabel(EXPECTED.second,content_hash='c'*64)),
    relabel(EXPECTED,second=relabel(EXPECTED.second,label='Other quotation')),
])
def test_independent_ordered_source_account_and_basket_labels_are_required(expected):
    with pytest.raises(InvalidEvidence):verify_comparison_report(raw(packet()),expected)

@pytest.mark.parametrize('change',[
    lambda p:p.update(extra=True),
    lambda p:p['payload'].update(format_version=True),
    lambda p:p['payload'].update(production_ready=True),
    lambda p:p['payload']['comparison'].update(provider_calls=False),
    lambda p:p['payload']['comparison']['rows'][0].update(difference='-1.00'),
    lambda p:p['payload']['comparison'].update(lower_entered_total='first'),
    lambda p:p['payload']['comparison'].update(extra=True),
    lambda p:p['payload']['comparison']['quotes'][1]['review']['source'].update(version=2),
    lambda p:p['payload']['comparison_input']['quotes'][0].update(label=' First quotation '),
    lambda p:p['payload']['comparison_input'].update(compared_scope=1),
    lambda p:p['integrity'].update(authenticated_signature=True),
])
def test_strict_shape_types_normalization_and_calculation_are_enforced(change):
    value=packet();change(value);seal(value)
    with pytest.raises(InvalidEvidence):verify_comparison_report(raw(value),EXPECTED)

def test_changed_payload_and_other_packet_formats_are_refused():
    value=packet();value['payload']['boundary']='Changed snapshot.'
    with pytest.raises(InvalidEvidence,match='checksum'):verify_comparison_report(raw(value),EXPECTED)
    value=packet();value['payload']['format']='nexus-quotation-review-evidence';seal(value)
    with pytest.raises(InvalidEvidence):verify_comparison_report(raw(value),EXPECTED)

@pytest.mark.parametrize('data',[
    b'',b'not JSON',b'\\xff',b'{"payload":{},"payload":{}}',b'{"value":1.5}',
    b'{"value":NaN}',b'{"value":9007199254740992}',b'['*33+b'0'+b']'*33,
])
def test_input_encoding_duplicates_depth_and_numeric_bounds(data):
    with pytest.raises(InvalidEvidence):verify_comparison_report(data,EXPECTED)

def test_exact_file_bound_and_maximum_bilingual_basket():
    data=raw(packet())
    assert verify_comparison_report(data+b' '*(MAX_BYTES-len(data)),EXPECTED)['packet_consistent']
    with pytest.raises(InvalidEvidence):verify_comparison_report(data+b' '*(MAX_BYTES-len(data)+1),EXPECTED)
    data=comparison();data['item_refs']=['🛠'*62+str(i) for i in range(25)]
    for quote in data['quotes']:
        quote['values'].update(lines=[{'description':'🛠'*120,'quantity':'1','unit_price':'1','stated_total':'1'} for _ in range(25)],
            stated_subtotal='25',tax_percent='0',stated_tax='0',stated_total='25')
    encoded=raw(packet(data))
    assert len(encoded)<=MAX_BYTES
    assert verify_comparison_report(encoded,relabel(EXPECTED,item_refs=tuple(data['item_refs'])))['item_count']==25

@pytest.mark.parametrize('change',[
    lambda d:None,
    lambda d:d.update(compared_scope=False),
    lambda d:d.update(compared_scope='true'),
    lambda d:d.update(item_refs=['x',' x ']),
    lambda d:d.update(item_refs=[' '*70+'x']),
    lambda d:d['quotes'][0].update(label='x'*81),
    lambda d:d['quotes'][0].update(document_id=1),
    lambda d:d['quotes'][1].update(document_id='first-source'),
    lambda d:d['quotes'][1].update(label='First quotation'),
    lambda d:d['quotes'][0]['values']['lines'][0].update(description=' padded '),
    lambda d:d['quotes'][0]['values'].update(stated_total='NaN'),
])
def test_api_and_offline_comparison_input_contracts_agree(change):
    data=comparison();change(data)
    try:model=QuotationComparison(**copy.deepcopy(data))
    except ValidationError:
        with pytest.raises((InvalidComparisonValues,InvalidQuotationValues)):validate_comparison(data)
    else:assert validate_comparison(data)==model.model_dump(mode='json')

def test_actual_pair_export_remains_offline_after_source_change(ctx,monkeypatch):
    documents=[source(ctx,1),source(ctx,2)];headers,user_id=auth(ctx)
    response=ctx['client'].post('/v1/quotation-comparisons/evidence',headers=headers,json=comparison(documents))
    assert response.status_code==200,response.text
    captured=response.content
    assert replace(ctx,documents[1]['id']).status_code==200
    def forbidden(*args,**kwargs):pytest.fail('Offline verification must not read live source authority.')
    monkeypatch.setattr('nexus.quotation_comparison.compare_documents',forbidden)
    sources=[ExpectedComparedSource(d['id'],d['version'],d['content_hash'],label)
             for d,label in zip(documents,('First quotation','Second quotation'))]
    expected=ExpectedComparison('northstar',user_id,'staging',*sources,('sensor-1',))
    report=verify_comparison_report(captured,expected)
    assert report['packet_consistent'] and report['source_freshness_verified'] is False
