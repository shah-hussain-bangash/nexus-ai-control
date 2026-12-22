"""Offline unsigned quotation checks; standard library only, no runtime imports."""
import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import sys
from .evidence_verifier import (
    InvalidEvidence, require, fields, text, integer, utc, sha256,
    parse_report, verify_scope, checksum,
)
from .quotation_values import validate_values, calculate_values, InvalidQuotationValues

MAX_BYTES = 65536
BOUNDARY = ('Unsigned snapshot consistency only. Expected labels are caller-supplied; '
            'no identity, source freshness, actual human review, source values, tax legality, '
            'approval, customer acceptance or production readiness is established.')


@dataclass(frozen=True)
class ExpectedQuotation:
    workspace_id: str
    account_id: str
    environment: str
    document_id: str
    document_version: int
    content_hash: str


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False)


def unicode_text(value, maximum):
    text(value, maximum)
    try:
        value.encode('utf-8')
    except UnicodeError:
        raise InvalidEvidence('Evidence metadata must use valid Unicode.') from None


def verify_quotation_report(raw, expected):
    require(type(raw) is bytes and 0 < len(raw) <= MAX_BYTES, 'Quotation evidence exceeds its 64 KiB input limit.')
    for value in (expected.workspace_id, expected.account_id, expected.environment, expected.document_id):
        text(value, 100)
        try:
            value.encode('utf-8')
        except UnicodeError:
            raise InvalidEvidence('Expected labels must use valid Unicode.') from None
    integer(expected.document_version, 1)
    sha256(expected.content_hash)
    data = parse_report(raw)
    fields(data, 'payload integrity')
    payload = data['payload']
    fields(payload, 'format format_version exported_at_utc source_release scope entered_values review all_development_complete customer_acceptance production_ready boundary')
    require(payload['format'] == 'nexus-quotation-review-evidence' and
            type(payload['format_version']) is int and payload['format_version'] == 1)
    utc(payload['exported_at_utc'])
    unicode_text(payload['source_release'], 32)
    unicode_text(payload['boundary'], 1500)
    verify_scope(payload['scope'], expected.workspace_id, expected.account_id, expected.environment)
    for name in ('all_development_complete', 'customer_acceptance', 'production_ready'):
        require(payload[name] is False)
    integrity = data['integrity']
    fields(integrity, 'algorithm canonicalization digest authenticated_signature')
    require(integrity['algorithm'] == 'sha256' and integrity['canonicalization'] == 'sorted-ascii-json-v1')
    require(integrity['authenticated_signature'] is False)
    sha256(integrity['digest'])
    checksum(payload, integrity)
    try:
        values = validate_values(payload['entered_values'])
    except InvalidQuotationValues:
        raise InvalidEvidence('Unsupported quotation input contract.') from None
    require(canonical(values) == canonical(payload['entered_values']), 'Quotation inputs are not in their exported normalized form.')
    require(values['expected_version'] == expected.document_version and
            values['expected_content_hash'] == expected.content_hash, 'Quotation source labels do not match expectations.')
    result = calculate_values(values)
    result['source'] = {'document_id': expected.document_id, 'version': expected.document_version,
                        'content_hash': expected.content_hash, 'environment': expected.environment}
    require(canonical(payload['review']) == canonical(result), 'Recorded calculation does not match the entered values and source labels.')
    return {
        'packet_consistent': True, 'expected_labels_matched': True, 'checksum_matches': True,
        'arithmetic_consistent': result['arithmetic_consistent'], 'line_count': len(result['lines']),
        'mismatch_count': len(result['mismatches']), 'authenticated_signature': False,
        'source_freshness_verified': False, 'values_verified_from_source': False,
        'independent_review_verified': False, 'approval_granted': False, 'purchase_created': False,
        'all_development_complete': False, 'customer_acceptance': False, 'production_ready': False,
        'boundary': BOUNDARY,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report', type=Path)
    parser.add_argument('--expected-workspace', required=True)
    parser.add_argument('--expected-account', required=True)
    parser.add_argument('--expected-environment', required=True)
    parser.add_argument('--expected-document', required=True)
    parser.add_argument('--expected-version', type=int, required=True)
    parser.add_argument('--expected-content-hash', required=True)
    args = parser.parse_args(argv)
    try:
        expected = ExpectedQuotation(args.expected_workspace, args.expected_account,
            args.expected_environment, args.expected_document, args.expected_version, args.expected_content_hash)
        require(args.report.is_file(), 'Choose a regular quotation evidence file.')
        with args.report.open('rb') as stream:
            raw = stream.read(MAX_BYTES + 1)
        result = verify_quotation_report(raw, expected)
    except (InvalidEvidence, OSError, UnicodeError, ValueError, TypeError, ArithmeticError):
        print(json.dumps({'packet_consistent': False, 'failure': 'quotation_evidence_could_not_be_verified',
                          'authenticated_signature': False, 'source_freshness_verified': False,
                          'approval_granted': False, 'purchase_created': False,
                          'values_verified_from_source': False, 'independent_review_verified': False,
                          'all_development_complete': False, 'customer_acceptance': False,
                          'production_ready': False, 'boundary': BOUNDARY},
                         sort_keys=True))
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0 if result['arithmetic_consistent'] else 1


if __name__ == '__main__':
    sys.exit(main())
