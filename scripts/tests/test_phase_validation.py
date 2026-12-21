import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location(
    'phase_runner', Path(__file__).resolve().parents[1] / 'run_phase_validation.py')
runner = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(runner)
STATE = {'revision': 'a' * 40, 'python_files': 3, 'sha256': 'b' * 64}
XML = b'<testsuites><testsuite><testcase name="synthetic"/></testsuite></testsuites>'


class PhaseValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.project = self.root / 'project'
        for folder in ('backend/nexus', 'backend/tests', 'scripts'):
            path = self.project / folder
            path.mkdir(parents=True, exist_ok=True)
            (path / 'example.py').write_text('synthetic = True\n', encoding='utf-8')
        self.output = self.root / 'reports'

    def xml(self, raw=XML):
        path = self.root / 'result.xml'
        path.write_bytes(raw)
        return path

    def test_junit_counts_cases_and_nonpassing_results(self):
        raw = b'<testsuites><testsuite><testcase/><testcase><failure/></testcase><testcase><error/></testcase><testcase><skipped/></testcase></testsuite></testsuites>'
        self.assertEqual(runner.junit_counts(self.xml(raw)),
                         {'tests': 4, 'failures': 1, 'errors': 1, 'skipped': 1})

    def test_malformed_empty_entity_or_oversized_junit_is_rejected(self):
        for raw in [b'not XML', b'<testsuites/>', b'<!DOCTYPE x><testsuite><testcase/></testsuite>',
                    b'<other><testcase/></other>', b'x' * (runner.MAX_XML + 1)]:
            with self.assertRaises((ValueError, runner.ET.ParseError)):
                runner.junit_counts(self.xml(raw))

    def test_child_environment_drops_operator_database_and_credentials(self):
        with patch.dict(os.environ, {'NEXUS_DATABASE_URL': 'private-database',
                                     'NEXUS_BACKUP_ENCRYPTION_KEY': 'private-key',
                                     'AWS_SECRET_ACCESS_KEY': 'private-secret',
                                     'PYTEST_ADDOPTS': '--override-ini=unsafe',
                                     'PYTHONPATH': 'untrusted'}):
            env = runner.child_environment(self.project)
        self.assertFalse(any(key.startswith(('NEXUS_', 'AWS_')) for key in env))
        self.assertNotIn('PYTEST_ADDOPTS', env)
        self.assertEqual(env['PYTHONPATH'], str(self.project / 'backend'))
        self.assertEqual(env['PYTEST_DISABLE_PLUGIN_AUTOLOAD'], '1')

    def test_fixed_commands_use_argument_lists_and_observed_junit(self):
        self.output.mkdir()
        def execute(command, **options):
            self.assertIsInstance(command, list)
            self.assertNotIn('shell', options)
            self.assertEqual(options['cwd'], self.project / 'backend')
            self.assertEqual(options['timeout'], runner.TIMEOUT)
            self.assertEqual(command[command.index('--junitxml') + 2:],
                             [str(self.project / 'backend/tests' / name)
                              for name in runner.PHASES['customer_integration']])
            report = Path(command[command.index('--junitxml') + 1])
            report.write_bytes(XML)
            return subprocess.CompletedProcess(command, 0)
        with patch.object(runner.subprocess, 'run', side_effect=execute):
            row = runner.run_phase(self.project, self.output, 'customer_integration')
        self.assertEqual(row['status'], 'passed')
        self.assertEqual(row['tests'], 1)

    def test_process_failure_cannot_be_overridden_by_passing_xml(self):
        self.output.mkdir()
        def execute(command, **options):
            Path(command[command.index('--junitxml') + 1]).write_bytes(XML)
            return subprocess.CompletedProcess(command, 1)
        with patch.object(runner.subprocess, 'run', side_effect=execute):
            self.assertEqual(runner.run_phase(self.project, self.output, 'customer_integration')['status'], 'failed')

    def test_timeout_has_fixed_status_without_private_errors(self):
        self.output.mkdir()
        with patch.object(runner.subprocess, 'run',
                          side_effect=subprocess.TimeoutExpired('private-sentinel', 1)):
            row = runner.run_phase(self.project, self.output, 'customer_integration')
        self.assertEqual(row['status'], 'timed_out')
        self.assertNotIn('private-sentinel', json.dumps(row))

    def fake_phase(self, project, output, phase):
        return {'id': phase, 'status': 'passed', 'tests': 1, 'failures': 0,
                'errors': 0, 'skipped': 0, 'elapsed_seconds': 0.1}

    def run_with(self, states=None, execute=None):
        with patch.object(runner, 'source_state', side_effect=states or [STATE, STATE]), \
             patch.object(runner, 'run_phase', side_effect=execute or self.fake_phase):
            return runner.run_phases(self.project, self.output)

    def test_eight_passes_remain_synthetic_only_with_observed_totals(self):
        result = self.run_with()
        self.assertTrue(result['synthetic_passed'])
        self.assertTrue(result['all_phases_selected'])
        self.assertEqual(result['selection_version'], runner.SELECTION_VERSION)
        self.assertEqual(result['test_files'], runner.selection_manifest(runner.PHASES))
        self.assertEqual((result['phases_requested'], result['phases_passed'], result['tests']), (8, 8, 8))
        self.assertFalse(result['all_development_complete'])
        self.assertFalse(result['customer_acceptance'])
        self.assertFalse(result['production_ready'])
        self.assertEqual(json.loads((self.output / 'phase-report.json').read_text())['phases_passed'], 8)
        self.assertIn('All development complete: false', (self.output / 'phase-report.md').read_text())

    def test_skips_prevent_pass_and_other_phases_continue(self):
        seen = []
        def execute(project, output, phase):
            seen.append(phase)
            row = self.fake_phase(project, output, phase)
            if len(seen) == 1:
                row.update(status='incomplete', skipped=1)
            return row
        result = self.run_with(execute=execute)
        self.assertEqual(len(seen), 8)
        self.assertFalse(result['synthetic_passed'])
        self.assertEqual(result['phases_passed'], 7)

    def test_source_changes_prevent_overall_pass(self):
        result = self.run_with(states=[STATE, {**STATE, 'sha256': 'c' * 64}])
        self.assertEqual(result['source_status'], 'changed')
        self.assertFalse(result['synthetic_passed'])

    def test_unavailable_source_prevents_execution(self):
        with patch.object(runner, 'source_state', side_effect=ValueError('private-sentinel')), \
             patch.object(runner, 'run_phase') as execute:
            result = runner.run_phases(self.project, self.output)
        execute.assert_not_called()
        self.assertEqual(result['tests'], 0)
        self.assertEqual(result['test_files'], runner.selection_manifest(runner.PHASES))
        self.assertTrue(all(row['status'] == 'not_run' for row in result['phases']))
        self.assertFalse(result['synthetic_passed'])

    def test_private_dotenv_refuses_execution_and_preserves_config(self):
        configured = self.project / '.env'
        configured.write_text('NEXUS_DATABASE_URL=private-sentinel')
        with self.assertRaises(ValueError), patch.object(runner, 'run_phase') as execute:
            runner.run_phases(self.project, self.output)
        execute.assert_not_called()
        self.assertFalse(self.output.exists())
        self.assertEqual(configured.read_text(), 'NEXUS_DATABASE_URL=private-sentinel')

    def test_existing_output_is_preserved(self):
        self.output.mkdir()
        sentinel = self.output / 'preserve'
        sentinel.write_text('existing')
        with self.assertRaises(FileExistsError):
            runner.run_phases(self.project, self.output)
        self.assertEqual(sentinel.read_text(), 'existing')

    def test_unknown_duplicate_or_source_output_selections_are_rejected(self):
        for selected in [[], ['unknown'], ['customer_integration', 'customer_integration']]:
            with self.assertRaises(ValueError):
                runner.run_phases(self.project, self.output, selected)
        with self.assertRaises(ValueError):
            runner.run_phases(self.project, self.project / 'scripts' / 'output')

    def test_default_command_only_prints_a_plan(self):
        output = io.StringIO()
        with patch.object(runner, 'run_phases') as execute, contextlib.redirect_stdout(output):
            self.assertEqual(runner.main([]), 0)
        execute.assert_not_called()
        self.assertEqual(len(json.loads(output.getvalue())['phases']), 8)

    def test_fingerprint_changes_when_source_bytes_change(self):
        completed = subprocess.CompletedProcess([], 0, stdout=('a' * 40).encode())
        with patch.object(runner.subprocess, 'run', return_value=completed):
            first = runner.source_state(self.project / '..' / 'project')
            self.assertEqual(first, runner.source_state(self.project.resolve()))
            (self.project / 'scripts/example.py').write_text('synthetic = False\n')
            second = runner.source_state(self.project)
        self.assertNotEqual(first['sha256'], second['sha256'])

    def test_publication_failure_cannot_print_success_or_private_errors(self):
        output = io.StringIO()
        with patch.object(runner, 'run_phases', side_effect=OSError('private-sentinel')), \
             contextlib.redirect_stdout(output):
            self.assertEqual(runner.main(['--run', '--output-dir', str(self.output)]), 2)
        self.assertFalse(json.loads(output.getvalue())['synthetic_passed'])
        self.assertNotIn('private-sentinel', output.getvalue())

    def test_reference_regressions_are_selected_and_all_declared_files_exist(self):
        required = {
            'customer_integration': {'test_reference_handoff.py',
                'test_reference_publication_recovery.py', 'test_reference_published_history.py'},
            'governed_workflows': {'test_reference_intent_recovery.py',
                'test_proposal_source_dispatch.py', 'test_proposal_evidence_origin.py'},
            'monitoring_recovery': {'test_backup_schedule.py', 'test_reference_recovery_drill.py'},
        }
        for phase, names in required.items():
            self.assertTrue(names.issubset(runner.PHASES[phase]))
        repository = Path(__file__).resolve().parents[2]
        declared = [path for paths in runner.selection_manifest(runner.PHASES).values()
                    for path in paths]
        self.assertEqual(len(declared), len(set(declared)))
        self.assertTrue(all((repository / path).is_file() for path in declared))

    def test_subset_report_identifies_only_requested_files_and_keeps_boundaries(self):
        selected = ['monitoring_recovery']
        with patch.object(runner, 'source_state', side_effect=[STATE, STATE]), patch.object(
                runner, 'run_phase', side_effect=self.fake_phase):
            result = runner.run_phases(self.project, self.output, selected)
        self.assertTrue(result['synthetic_passed'])
        self.assertFalse(result['all_phases_selected'])
        self.assertEqual(result['test_files'], runner.selection_manifest(selected))
        saved = json.loads((self.output / 'phase-report.json').read_text())
        self.assertEqual(saved, result)
        markdown = (self.output / 'phase-report.md').read_text()
        self.assertIn('All eight phases requested: false', markdown)
        for path in result['test_files']['monitoring_recovery']:
            self.assertIn(path, markdown)
        self.assertNotIn('test_business_connector.py', markdown)
        for flag in ('all_development_complete', 'customer_acceptance', 'production_ready'):
            self.assertFalse(result[flag])

    def test_subset_plan_is_versioned_and_does_not_execute(self):
        output = io.StringIO()
        with patch.object(runner, 'run_phases') as execute, contextlib.redirect_stdout(output):
            self.assertEqual(runner.main(['--phase', 'governed_workflows']), 0)
        execute.assert_not_called()
        plan = json.loads(output.getvalue())
        self.assertEqual(plan['selection_version'], runner.SELECTION_VERSION)
        self.assertEqual(plan['test_files'], runner.selection_manifest(['governed_workflows']))


if __name__ == '__main__':
    unittest.main()
