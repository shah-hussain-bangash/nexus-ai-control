"""Exercise the actual HTTP adapter through synthetic httpx transports."""
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'backend'))
from nexus.business_connector import HTTPBusiness, connector_identity
from nexus.mock_connector import UncertainOutcome


class BusinessResponseTests(unittest.TestCase):
    def setUp(self):
        self.settings = SimpleNamespace(
            business_connector='http', business_timeout_seconds=5,
            business_response_bytes=4096, business_ca_bundle='',
            business_base_url='https://synthetic.invalid/api/v1',
            business_host='synthetic.invalid', business_tenant='demo-tenant',
            business_token_env='NEXUS_RESPONSE_TEST_TOKEN')
        self.environment = patch.dict(os.environ, {
            'NEXUS_RESPONSE_TEST_TOKEN': 'synthetic-test-token-0001',
            'NEXUS_RESPONSE_TEST_TOKEN_FILE': ''})
        self.environment.start()
        self.addCleanup(self.environment.stop)
        self.envelope = {'org_id': 'northstar', 'action': 'purchase:create',
                         'destination': connector_identity(self.settings),
                         'arguments': {'supplier_id': 'SUP-DEMO-104', 'amount': '12.00',
                                       'currency': 'USD', 'purpose': 'Synthetic ???? [] {} "quote"'}}
        self.receipt = {'operation_id': 'operation-001', 'organization_id': 'northstar',
                        'tenant_id': 'demo-tenant', 'result': {
                            **self.envelope['arguments'], 'state': 'created',
                            'external_ref': 'SYN-001'}}
        self.raw = json.dumps(self.receipt, ensure_ascii=False).encode('utf-8')

    def adapter(self, raw, headers=None, status=201):
        self.calls = []
        def respond(request):
            self.calls.append(request.method)
            return httpx.Response(status, content=raw, headers=(
                {'Content-Type': 'application/json'} if headers is None else headers))
        return HTTPBusiness(self.settings, transport=httpx.MockTransport(respond))

    def reject(self, raw, headers=None):
        adapter = self.adapter(raw, headers)
        with self.assertRaises(UncertainOutcome) as caught:
            adapter.invoke('operation-001', self.envelope)
        self.assertEqual(self.calls, ['POST'])
        self.assertNotIn('private-sentinel', str(caught.exception))

    def test_utf8_bilingual_receipt_and_json_media_parameters(self):
        result = self.adapter(self.raw, {'Content-Type': 'application/json; charset=utf-8'}).invoke(
            'operation-001', self.envelope)
        self.assertEqual(result, self.receipt['result'])
        self.assertEqual(self.calls, ['POST'])

    def test_duplicate_top_level_and_nested_fields_are_uncertain(self):
        text = self.raw.decode('utf-8')
        for raw in [text.replace('{', '{"operation_id":"private-sentinel",', 1),
                    text.replace('"result": {', '"result": {"amount":"private-sentinel",', 1),
                    text.replace('"operation_id":', '"operation_id":"wrong", "operation_\\u0069d":', 1)]:
            with self.subTest(case=raw[:50]):
                self.reject(raw.encode('utf-8'))

    def test_non_utf8_bom_and_malformed_receipts_are_uncertain(self):
        for raw in [self.raw.decode('utf-8').encode('utf-16'),
                    self.raw.decode('utf-8').encode('utf-32'), b'\xef\xbb\xbf' + self.raw,
                    self.raw + b'\xff', self.raw + b' trailing-private-sentinel']:
            self.reject(raw)

    def test_nonfinite_values_in_discarded_fields_are_uncertain(self):
        for number in [b'NaN', b'Infinity', b'-Infinity', b'1e9999']:
            self.reject(self.raw[:-1] + b',"diagnostic":' + number + b'}')

    def test_excess_nesting_in_discarded_fields_is_uncertain(self):
        self.reject(self.raw[:-1] + b',"diagnostic":' + b'[' * 65 + b'0' + b']' * 65 + b'}')

    def test_missing_conflicting_or_repeated_media_headers_are_uncertain(self):
        for headers in [{}, {'Content-Type': 'text/plain'},
                        [('Content-Type', 'application/json'), ('Content-Type', 'text/plain')],
                        [('Content-Type', 'application/json'), ('Content-Type', 'application/json')]]:
            self.reject(self.raw, headers)

    def test_valid_diagnostics_are_discarded_and_size_limit_is_preserved(self):
        receipt = {**self.receipt, 'diagnostic': {'safe': ['[quoted]', 1.5]}}
        result = self.adapter(json.dumps(receipt).encode()).invoke('operation-001', self.envelope)
        self.assertEqual(result, self.receipt['result'])
        self.reject(b' ' * 4097)

    def test_lookup_uses_strict_decoder_and_missing_receipt_stays_inconclusive(self):
        adapter = self.adapter(self.raw[:-1] + b',"tenant_id":"demo-tenant"}')
        with self.assertRaises(UncertainOutcome):
            adapter.lookup('operation-001', self.envelope)
        self.assertEqual(self.calls, ['GET'])
        adapter = self.adapter(b'', headers={}, status=404)
        self.assertIsNone(adapter.lookup('operation-001', self.envelope))
        self.assertEqual(self.calls, ['GET'])


if __name__ == '__main__':
    unittest.main()
