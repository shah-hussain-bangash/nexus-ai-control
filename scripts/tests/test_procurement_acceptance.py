"""Dependency-free regression checks; uses only disposable synthetic files."""
from contextlib import redirect_stdout
import copy
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'check_procurement_acceptance.py'
SPEC = importlib.util.spec_from_file_location('acceptance_checker', SCRIPT)
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)
REVISION = 'a' * 40


class AcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.record = checker.template()
        self.record['source_revision'] = REVISION
        self.file = self.root / 'synthetic.json'
        self.file.write_bytes(b'{"synthetic":true}')
        self.evidence = {'path': self.file.name,
                         'sha256': hashlib.sha256(self.file.read_bytes()).hexdigest()}

    def check(self):
        return checker.check(self.record, self.root, REVISION, 'staging')

    def complete(self):
        for gate in self.record['checks'].values():
            for entry in gate.values():
                entry.update(status='passed', evidence=[dict(self.evidence)])

    def first(self):
        return self.record['checks']['connector']['authorization']

    def test_pending_is_incomplete_and_never_signoff(self):
        result = self.check()
        self.assertEqual(result['record_status'], 'incomplete')
        self.assertEqual(len(result['checks']), 8)
        self.assertFalse(result['production_signoff'])

    def test_complete_records_validate_bytes_but_never_authenticate(self):
        self.complete()
        result = self.check()
        self.assertEqual(result['record_status'], 'complete')
        self.assertFalse(result['authenticated_evidence'])
        self.assertFalse(result['production_signoff'])

    def test_failed_check_keeps_record_incomplete(self):
        self.complete()
        self.first()['status'] = 'failed'
        self.assertEqual(self.check()['record_status'], 'incomplete')

    def test_pass_without_evidence_is_invalid(self):
        self.first()['status'] = 'passed'
        with self.assertRaises(checker.InvalidRecord):
            self.check()

    def test_tampered_artifact_is_invalid(self):
        self.complete()
        self.file.write_bytes(b'changed')
        with self.assertRaises(checker.InvalidRecord):
            self.check()

    def test_wrong_scope_or_same_reviewer_is_invalid(self):
        for key, value in [('source_revision', 'b' * 40), ('environment', 'production'),
                           ('reviewer', 'REQUESTER-ID')]:
            with self.subTest(key=key):
                record = copy.deepcopy(self.record)
                record[key] = value
                with self.assertRaises(checker.InvalidRecord):
                    checker.check(record, self.root, REVISION, 'staging')

    def test_missing_or_extra_gate_and_check_are_invalid(self):
        mutations = [lambda r: r['checks'].pop('connector'),
                     lambda r: r['checks'].update(extra={}),
                     lambda r: r['checks']['connector'].pop('authorization'),
                     lambda r: r['checks']['connector'].update(extra={})]
        for mutate in mutations:
            record = copy.deepcopy(self.record)
            mutate(record)
            with self.assertRaises(checker.InvalidRecord):
                checker.check(record, self.root, REVISION, 'staging')

    def test_unsafe_paths_are_rejected(self):
        for name in ['../outside', '/absolute', 'C:/private', 'dir\\file',
                     'file:stream', 'NUL.txt', 'CON', 'trailing.', 'a//b']:
            with self.subTest(path=name):
                self.first()['evidence'] = [{**self.evidence, 'path': name}]
                with self.assertRaises(checker.InvalidRecord):
                    self.check()

    def test_symbolic_or_junction_component_is_rejected(self):
        self.first()['evidence'] = [self.evidence]
        with patch.object(checker, 'linked_path', return_value=True):
            with self.assertRaises(checker.InvalidRecord):
                self.check()

    def test_artifact_and_total_read_limits_are_enforced(self):
        self.complete()
        for setting in ['MAX_ARTIFACT', 'MAX_TOTAL']:
            with patch.object(checker, setting, 1):
                with self.assertRaises(checker.InvalidRecord):
                    self.check()

    def test_duplicate_nonfinite_deep_or_oversize_json_is_rejected(self):
        for raw in [b'{"a":1,"a":2}', b'{"a":NaN}', b'{"a":Infinity}',
                    b'[' * 2000 + b']' * 2000, b' ' * (checker.MAX_MANIFEST + 1)]:
            with self.assertRaises(checker.InvalidRecord):
                checker.parse(raw)

    def test_cli_exit_statuses_and_private_error_output(self):
        manifest = self.root / 'manifest.json'
        args = [str(manifest), '--evidence-root', str(self.root),
                '--revision', REVISION, '--environment', 'staging']
        for complete, expected in [(False, 1), (True, 0)]:
            if complete:
                self.complete()
            manifest.write_text(json.dumps(self.record), encoding='utf-8')
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(checker.main(args), expected)
            self.assertFalse(json.loads(output.getvalue())['production_signoff'])
        manifest.write_text('{"private-secret": invalid}', encoding='utf-8')
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(checker.main(args), 2)
        self.assertNotIn('private-secret', output.getvalue())
        self.assertNotIn(str(self.root), output.getvalue())


if __name__ == '__main__':
    unittest.main()
