"""Synthetic recovery demonstration checks using real adapter/store code."""
from contextlib import redirect_stdout
import importlib.util
import io
import json
import logging
import os
from pathlib import Path
import unittest
from unittest.mock import patch

import httpx

SPEC = importlib.util.spec_from_file_location(
    'procurement_recovery_demo', Path(__file__).resolve().parents[1] / 'run_procurement_recovery_demo.py')
demo = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(demo)


class RecoveryDemoTests(unittest.TestCase):
    def setUp(self):
        self.network = patch.object(httpx.HTTPTransport, 'handle_request',
                                    side_effect=AssertionError('Real network forbidden'))
        self.network.start()
        self.addCleanup(self.network.stop)

    def test_committed_timeout_reopen_and_no_replay(self):
        before = dict(os.environ)
        logger = logging.getLogger('nexus.http')
        logging_before = logger.disabled
        result = demo.run_demo()
        self.assertTrue(result['completed'])
        self.assertTrue(result['post_commit_timeout_observed'])
        self.assertTrue(result['receipt_survived_reopen'])
        self.assertTrue(result['immutable_result_verified'])
        self.assertTrue(result['missing_receipt_inconclusive'])
        self.assertEqual(result['purchase_post_count'], 1)
        self.assertEqual(result['receipt_lookup_count'], 2)
        self.assertEqual(result['synthetic_purchase_count'], 1)
        self.assertTrue(result['temporary_workspace_removed'])
        self.assertFalse(result['customer_acceptance'])
        self.assertFalse(result['production_ready'])
        self.assertEqual(dict(os.environ), before)
        self.assertEqual(logger.disabled, logging_before)
        for private in ['Authorization', 'Bearer', 'northstar', 'SUP-DEMO', '12500', 'NEXUS_RECOVERY_DEMO_']:
            self.assertNotIn(private, json.dumps(result))

    def test_failure_removes_temporary_database_and_credential(self):
        roots = []
        original = demo.ReferenceBusinessStore.create
        def create(directory):
            roots.append(Path(directory))
            return original(directory)
        before = dict(os.environ)
        output = io.StringIO()
        with patch.object(demo.ReferenceBusinessStore, 'create', side_effect=create), \
             patch.object(demo.HTTPBusiness, 'verified_result', side_effect=ValueError('private-sentinel')), \
             redirect_stdout(output):
            self.assertEqual(demo.main(), 1)
        self.assertTrue(roots)
        self.assertTrue(all(not root.parent.exists() for root in roots))
        self.assertEqual(dict(os.environ), before)
        self.assertFalse(json.loads(output.getvalue())['completed'])
        self.assertNotIn('private-sentinel', output.getvalue())

    def test_missing_committed_effect_cannot_report_success(self):
        with patch.object(demo, 'counts', return_value=(0, 0)):
            with self.assertRaises(RuntimeError):
                demo.run_demo()

    def test_missing_recovered_receipt_cannot_report_success(self):
        with patch.object(demo.HTTPBusiness, 'lookup', return_value=None):
            with self.assertRaises(demo.UncertainOutcome):
                demo.run_demo()

    def test_success_stdout_is_one_json_report(self):
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(demo.main(), 0)
        self.assertEqual(len(output.getvalue().splitlines()), 1)
        self.assertTrue(json.loads(output.getvalue())['completed'])


if __name__ == '__main__':
    unittest.main()
