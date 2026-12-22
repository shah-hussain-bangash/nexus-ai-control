"""Private unsigned quotation exports repeat source authorization and save nothing."""
import json
import pytest
from pydantic import ValidationError
from sqlalchemy import select, func
from conftest import auth, assign_staging
from test_documents import upload
from test_document_lifecycle import replace
from test_quotation_review import body, call
from nexus.db import User, KnowledgeDocument, DocumentChunk, Action, Approval, WorkbenchRun, Audit
from nexus.quotation_review import QuotationReview
from nexus.security import digest
from nexus.service import canonical


def export(ctx, document, changes=None, role='owner', org='northstar'):
    headers, _ = auth(ctx, role, org)
    return ctx['client'].post('/v1/documents/'+document['id']+'/quotation-review/evidence',
                              headers=headers, json=body(document, **(changes or {})))


def counts(ctx):
    with ctx['db']() as db:
        return [db.scalar(select(func.count()).select_from(model))
                for model in (KnowledgeDocument, DocumentChunk, Action, Approval, WorkbenchRun, Audit)]


def test_packet_contains_exact_entered_values_current_source_scope_and_an_unsigned_checksum(ctx):
    document = upload(ctx, text='sourceonlyquotationmarker hidden from the export')
    response = export(ctx, document)
    assert response.status_code == 200, response.text
    assert response.headers['cache-control'] == 'no-store'
    packet = response.json()
    payload = packet['payload']
    assert payload['format'] == 'nexus-quotation-review-evidence' and payload['format_version'] == 1
    assert payload['entered_values'] == body(document)
    assert payload['scope']['workspace_id'] == 'northstar'
    assert payload['scope']['environment'] == 'staging'
    assert payload['scope']['account_id'] == ctx['client'].get('/v1/me').json()['user']['id']
    assert payload['review']['source']['document_id'] == document['id']
    assert payload['review']['source']['content_hash'] == document['content_hash']
    assert payload['review']['arithmetic_consistent'] is True
    assert payload['review']['approval_granted'] is False and payload['review']['purchase_created'] is False
    assert payload['review']['values_verified_from_source'] is False and payload['review']['provider_calls'] == 0
    assert packet['integrity'] == {'algorithm':'sha256','canonicalization':'sorted-ascii-json-v1',
        'digest':digest(canonical(payload)),'authenticated_signature':False}
    assert 'sourceonlyquotationmarker' not in json.dumps(packet)
    assert 'credentials' not in payload and 'source_text' not in payload
    assert payload['all_development_complete'] is False
    assert payload['customer_acceptance'] is False and payload['production_ready'] is False


def test_bilingual_descriptions_are_included_and_mismatches_remain_mismatches(ctx):
    document = upload(ctx)
    values = body(document)
    values['lines'][0]['description'] = 'مضخة 🛠 sensor'
    values['stated_total'] = '22'
    response = export(ctx, document, values)
    assert response.status_code == 200, response.text
    packet = response.json()
    assert packet['payload']['entered_values']['lines'][0]['description'] == 'مضخة 🛠 sensor'
    assert packet['payload']['review']['arithmetic_consistent'] is False
    assert packet['payload']['review']['mismatches'] == ['total']
    assert packet['integrity']['digest'] == digest(canonical(packet['payload']))


def test_repeated_exports_create_no_quote_receipt_audit_action_workflow_or_purchase(ctx):
    document = upload(ctx)
    headers, _ = auth(ctx)
    before = counts(ctx)
    for _ in range(2):
        response = ctx['client'].post('/v1/documents/'+document['id']+'/quotation-review/evidence',
                                      headers=headers, json=body(document))
        assert response.status_code == 200, response.text
    assert counts(ctx) == before
    assert ctx['connector'].count() == 0


def test_source_replacement_after_arithmetic_preview_blocks_export(ctx):
    document = upload(ctx)
    assert call(ctx, document).status_code == 200
    assert replace(ctx, document['id']).status_code == 200
    response = export(ctx, document)
    assert response.status_code == 409 and response.json()['error']['code'] == 'QUOTATION_SOURCE_CHANGED'
    assert 'payload' not in response.json()


def test_current_operating_reader_can_export_but_revoked_source_access_cannot(ctx):
    with ctx['db'].begin() as db:
        reader = User(id='export-quotation-reader',org_id='northstar',email='export-reader@test.invalid',
                      name='Export reader',role='engineer')
        db.add(reader); db.flush(); assign_staging(db, reader)
    document = upload(ctx, allowed_roles=['engineer'])
    assert export(ctx, document, role='engineer').status_code == 200
    headers, _ = auth(ctx)
    response = ctx['client'].put('/v1/documents/'+document['id']+'/access',headers=headers,
        json={'expected_version':1,'allowed_roles':[],'allowed_users':[],'note':'Revoke quotation export access.'})
    assert response.status_code == 200
    assert export(ctx, document, role='engineer').status_code == 404


def test_export_requires_csrf_operating_permission_and_current_workspace(ctx):
    document = upload(ctx, allowed_roles=['auditor'])
    assert ctx['client'].post('/v1/documents/'+document['id']+'/quotation-review/evidence',
                              json=body(document)).status_code == 403
    assert export(ctx, document, role='auditor').status_code == 403
    assert export(ctx, document, org='other').status_code == 404
    headers, _ = auth(ctx); headers['X-Nexus-Environment'] = 'production'
    assert ctx['client'].post('/v1/documents/'+document['id']+'/quotation-review/evidence',
                              headers=headers,json=body(document)).status_code == 409


def test_deleted_and_inconsistent_indexed_source_produce_no_packet(ctx):
    document = upload(ctx)
    with ctx['db'].begin() as db:
        db.get(KnowledgeDocument, document['id']).content = 'changed without its recorded hash'
    response = export(ctx, document)
    assert response.status_code == 409 and response.json()['error']['code'] == 'QUOTATION_SOURCE_UNAVAILABLE'
    with ctx['db'].begin() as db:
        db.get(KnowledgeDocument, document['id']).status = 'deleted'
    assert export(ctx, document).status_code == 404


@pytest.mark.parametrize('change', [
    {'compared_with_source':False}, {'stated_total':'NaN'}, {'stated_total':1}, {'unexpected':'ignored'},
])
def test_export_reuses_the_strict_arithmetic_request_contract(ctx, change):
    document = upload(ctx)
    assert export(ctx, document, change).status_code == 422


@pytest.mark.parametrize('description', ['invalid\nline', 'invalid\tline', 'invalid\x7fline', '\ud800'])
def test_descriptions_must_be_single_line_well_formed_unicode(description):
    values = body(); values['lines'][0]['description'] = description
    with pytest.raises(ValidationError):
        QuotationReview(**values)
