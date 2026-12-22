"""Offline packet checking shares arithmetic but never consults live authority."""
import copy
from dataclasses import replace as relabel
import json
from types import SimpleNamespace
import pytest
from pydantic import ValidationError
from conftest import auth
from test_documents import upload
from test_document_lifecycle import replace
from test_quotation_review import body
from nexus.quotation_review import QuotationReview, calculate
from nexus.quotation_values import validate_values, calculate_values, InvalidQuotationValues
from nexus.quotation_evidence import build_evidence
from nexus.quotation_verifier import verify_quotation_report, ExpectedQuotation, MAX_BYTES
from nexus.evidence_verifier import InvalidEvidence
from nexus.security import digest
from nexus.service import canonical

EXPECTED = ExpectedQuotation('northstar', 'offline-reviewer', 'staging', 'quotation-source', 1, 'a'*64)


def packet(**changes):
    request = QuotationReview(**body(**changes))
    result = calculate(request)
    result['source'] = {'document_id':EXPECTED.document_id,'version':1,
                        'content_hash':EXPECTED.content_hash,'environment':'staging'}
    return build_evidence(request, result, SimpleNamespace(org_id='northstar', id='offline-reviewer'))


def raw(value):
    return json.dumps(value, ensure_ascii=True, allow_nan=False).encode('utf-8')


def seal(value):
    value['integrity']['digest'] = digest(canonical(value['payload']))
    return value


def test_valid_packet_matches_labels_and_math_without_asserting_identity_freshness_or_approval():
    result = verify_quotation_report(raw(packet()), EXPECTED)
    assert result['packet_consistent'] is True and result['arithmetic_consistent'] is True
    assert result['checksum_matches'] is True and result['expected_labels_matched'] is True
    assert result['line_count'] == 1 and result['mismatch_count'] == 0
    for name in ('authenticated_signature','source_freshness_verified','values_verified_from_source',
                 'independent_review_verified','approval_granted','purchase_created',
                 'all_development_complete','customer_acceptance','production_ready'):
        assert result[name] is False
    assert EXPECTED.account_id not in str(result) and EXPECTED.content_hash not in str(result)


def test_a_well_formed_report_of_differences_stays_an_arithmetic_failure():
    result = verify_quotation_report(raw(packet(stated_total='22')), EXPECTED)
    assert result['packet_consistent'] is True
    assert result['arithmetic_consistent'] is False and result['mismatch_count'] == 1
    assert result['approval_granted'] is False


@pytest.mark.parametrize('patch', [
    {'workspace_id':'other'}, {'account_id':'other'}, {'environment':'production'},
    {'document_id':'other'}, {'document_version':2}, {'content_hash':'b'*64},
])
def test_expected_labels_are_independent_required_matches(patch):
    with pytest.raises(InvalidEvidence):
        verify_quotation_report(raw(packet()), relabel(EXPECTED, **patch))


@pytest.mark.parametrize('change', [
    lambda p: p['payload'].update(production_ready=True),
    lambda p: p['payload'].update(customer_acceptance=0),
    lambda p: p['payload'].update(format_version=True),
    lambda p: p['payload'].update(extra='excluded field'),
    lambda p: p['payload'].update(source_release='\ud800'),
    lambda p: p['payload']['review'].update(approval_granted=True),
    lambda p: p['payload']['review'].update(provider_calls=False),
    lambda p: p['payload']['review']['lines'][0].update(calculated='19.00'),
    lambda p: p['payload']['review'].update(arithmetic_consistent=1),
    lambda p: p['payload']['entered_values']['lines'][0].update(description=' padded '),
])
def test_well_formed_json_still_requires_exact_types_normalization_and_recorded_calculation(change):
    value = packet(); change(value); seal(value)
    with pytest.raises(InvalidEvidence):
        verify_quotation_report(raw(value), EXPECTED)


def test_changed_bytes_invalid_signature_claims_and_unsupported_policy_are_refused():
    value = packet(); value['payload']['exported_at_utc'] = '2026-12-22T01:00:00.000000Z'
    with pytest.raises(InvalidEvidence, match='checksum'):
        verify_quotation_report(raw(value), EXPECTED)
    value = packet(); value['integrity']['authenticated_signature'] = True
    with pytest.raises(InvalidEvidence):
        verify_quotation_report(raw(value), EXPECTED)
    value = packet(); value['payload']['review']['rounding'] = 'another policy'; seal(value)
    with pytest.raises(InvalidEvidence):
        verify_quotation_report(raw(value), EXPECTED)


@pytest.mark.parametrize('data', [
    b'', b'\xff', b'not json', b'{"payload":{},"payload":{}}',
    b'{"value":1.5}', b'{"value":NaN}', b'{"value":9007199254740992}',
    b'['*33+b'0'+b']'*33,
])
def test_json_encoding_duplicates_numbers_and_depth_are_bounded(data):
    with pytest.raises(InvalidEvidence):
        verify_quotation_report(data, EXPECTED)


def test_exact_byte_bound_and_maximum_bilingual_line_count_are_supported():
    data = raw(packet())
    assert verify_quotation_report(data+b' '*(MAX_BYTES-len(data)), EXPECTED)['packet_consistent']
    with pytest.raises(InvalidEvidence):
        verify_quotation_report(data+b' '*(MAX_BYTES-len(data)+1), EXPECTED)
    values = body(); values['lines'] = [dict(values['lines'][0], description='🛠'*120)]*25
    data = raw(packet(**values))
    assert len(data) <= MAX_BYTES
    assert verify_quotation_report(data, EXPECTED)['line_count'] == 25


@pytest.mark.parametrize('change', [
    {}, {'compared_with_source':False}, {'compared_with_source':1}, {'expected_version':True},
    {'currency':'JPY'}, {'stated_total':'1.001'}, {'stated_total':1}, {'stated_total':'1\n'},
    {'tax_percent':'100.001'}, {'lines':[]}, {'unknown':'field'},
    {'lines':[{'description':'x','quantity':'0','unit_price':'1','stated_total':'0'}]},
    {'lines':[{'description':'bad\nline','quantity':'1','unit_price':'1','stated_total':'1'}]},
    {'lines':[{'description':'  حساس 🛠  ','quantity':'0.1','unit_price':'0.05','stated_total':'0.01'}]},
])
def test_public_json_input_contract_and_standard_library_contract_stay_in_agreement(change):
    values = body(**copy.deepcopy(change))
    try:
        api = QuotationReview(**values)
    except ValidationError:
        with pytest.raises(InvalidQuotationValues):
            validate_values(values)
    else:
        assert validate_values(values) == api.model_dump()
        assert calculate_values(values) == calculate(api)


def test_actual_api_export_is_checkable_after_source_changes_without_claiming_current_freshness(ctx, monkeypatch):
    document = upload(ctx)
    headers, user_id = auth(ctx)
    response = ctx['client'].post('/v1/documents/'+document['id']+'/quotation-review/evidence',
                                  headers=headers, json=body(document))
    assert response.status_code == 200, response.text
    captured = response.content
    assert replace(ctx, document['id']).status_code == 200
    def no_live_check(*args, **kwargs):
        pytest.fail('An offline verifier must not consult the live source.')
    monkeypatch.setattr('nexus.quotation_review.review_document', no_live_check)
    expected = ExpectedQuotation('northstar', user_id, 'staging', document['id'],
                                 document['version'], document['content_hash'])
    result = verify_quotation_report(captured, expected)
    assert result['packet_consistent'] is True
    assert result['source_freshness_verified'] is False and result['approval_granted'] is False
