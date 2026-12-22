"""Run selected synthetic backend regressions across eight delivery phases."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

PHASES = {
    "customer_integration": [
        "test_business_connector.py",
        "test_business_reference.py",
        "test_business_sandbox.py",
        "test_reference_handoff.py",
        "test_reference_publication_recovery.py",
        "test_reference_published_history.py"
    ],
    "governed_workflows": [
        "test_control_plane.py",
        "test_durable.py",
        "test_durable_waits.py",
        "test_tool_dispatch_contract.py",
        "test_reviewer_dispatch.py",
        "test_execution_completion.py",
        "test_reference_intent_recovery.py",
        "test_proposal_source_dispatch.py",
        "test_proposal_evidence_origin.py"
    ],
    "document_bilingual": [
        "test_ingestion.py",
        "test_arabic_search.py",
        "test_hybrid.py",
        "test_answer_evaluation.py",
        "test_document_lifecycle.py",
        "test_docx_tables.py",
        "test_quotation_review.py",
        "test_quotation_comparison.py"
    ],
    "identity_infrastructure": [
        "test_membership.py",
        "test_environment_membership.py",
        "test_oidc_security.py",
        "test_secret_inputs.py",
        "test_core_environment_context.py"
    ],
    "model_cost": [
        "test_inference.py",
        "test_model_spending.py",
        "test_provider_failure.py",
        "test_model_uncertainty.py",
        "test_cost_groups.py",
        "test_runtime_context.py"
    ],
    "audit_retention": [
        "test_signed_audit.py",
        "test_audit_retention.py",
        "test_check_evidence.py",
        "test_run_evidence_verifier.py",
        "test_quotation_evidence.py",
        "test_quotation_verifier.py",
        "test_comparison_evidence.py",
        "test_comparison_verifier.py"
    ],
    "monitoring_recovery": [
        "test_operational_monitor.py",
        "test_operational_alerts.py",
        "test_alert_routing.py",
        "test_encrypted_backup.py",
        "test_recovery_drill.py",
        "test_backup_schedule.py",
        "test_reference_recovery_drill.py"
    ],
    "staging_release": [
        "test_staging_preflight.py",
        "test_docker_recovery_tooling.py",
        "test_local_runtime.py",
        "test_interfaces.py"
    ]
}
SELECTION_VERSION = 9
TIMEOUT = 300
MAX_XML = 2 * 1024 * 1024
MAX_SOURCE_BYTES = 32 * 1024 * 1024
BOUNDARY = (
    'Selected synthetic backend regression coverage only. Passing tests do not '
    'complete missing software, customer integration, representative AI quality, '
    'live security/load/accessibility testing or deployment acceptance.'
)


def selection_manifest(selected):
    return {phase: ['backend/tests/' + name for name in PHASES[phase]]
            for phase in selected}


def child_environment(project):
    allowed = {
        'PATH', 'SYSTEMROOT', 'WINDIR', 'COMSPEC', 'PATHEXT', 'TEMP', 'TMP',
        'TMPDIR', 'HOME', 'USERPROFILE', 'APPDATA', 'LOCALAPPDATA',
        'VIRTUAL_ENV', 'LD_LIBRARY_PATH', 'SYSTEMDRIVE',
    }
    result = {key: value for key, value in os.environ.items() if key.upper() in allowed}
    result.update(PYTHONPATH=str(project / 'backend'),
                  PYTHONIOENCODING='utf-8', PYTHONDONTWRITEBYTECODE='1',
                  PYTEST_DISABLE_PLUGIN_AUTOLOAD='1')
    return result


def source_state(project):
    project = Path(project).resolve()
    paths = []
    for folder in ('backend/nexus', 'backend/tests', 'scripts'):
        root = project / folder
        if not root.is_dir() or root.is_symlink() or root.resolve() != root:
            raise ValueError('source_unavailable')
        def walk_error(error):
            raise error
        for directory, dirs, files in os.walk(root, onerror=walk_error, followlinks=False):
            dirs[:] = sorted(name for name in dirs if name != '__pycache__')
            for name in dirs:
                child = Path(directory) / name
                if child.is_symlink() or child.resolve() != child:
                    raise ValueError('source_redirected')
            for name in files:
                if name.endswith('.py'):
                    paths.append(Path(directory) / name)
                    if len(paths) > 4096:
                        raise ValueError('source_limit')
    digest = hashlib.sha256(b'NEXUS-PHASE-SOURCE-V1\0')
    remaining = MAX_SOURCE_BYTES
    for path in sorted(paths):
        if path.is_symlink() or path.resolve() != path:
            raise ValueError('source_redirected')
        with path.open('rb') as stream:
            data = stream.read(remaining + 1)
        if len(data) > remaining:
            raise ValueError('source_limit')
        remaining -= len(data)
        name = path.relative_to(project).as_posix().encode()
        digest.update(len(name).to_bytes(4, 'big') + name)
        digest.update(hashlib.sha256(data).digest())
    if not paths:
        raise ValueError('source_unavailable')
    completed = subprocess.run(
        ['git', '-C', str(project), 'rev-parse', 'HEAD'],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=10,
        env=child_environment(project), check=False)
    revision = completed.stdout.decode('ascii').strip()
    if completed.returncode != 0 or not re.fullmatch(r'[a-f0-9]{40}', revision):
        raise ValueError('source_unavailable')
    return {'revision': revision, 'python_files': len(paths), 'sha256': digest.hexdigest()}


def junit_counts(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError('invalid_report')
    with path.open('rb') as stream:
        raw = stream.read(MAX_XML + 1)
    if len(raw) > MAX_XML:
        raise ValueError('invalid_report')
    decoded = raw.decode('utf-8')
    if '<!DOCTYPE' in decoded.upper() or '<!ENTITY' in decoded.upper():
        raise ValueError('invalid_report')
    root = ET.fromstring(decoded)
    if root.tag not in ('testsuite', 'testsuites'):
        raise ValueError('invalid_report')
    cases = list(root.iter('testcase'))
    if not cases or len(cases) > 20000:
        raise ValueError('invalid_report')
    return {
        'tests': len(cases),
        'failures': len(list(root.iter('failure'))),
        'errors': len(list(root.iter('error'))),
        'skipped': len(list(root.iter('skipped'))),
    }


def run_phase(project, output, phase):
    report = output / (phase + '.xml')
    temporary = output / ('temporary-' + phase)
    command = [sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider',
               '--basetemp', str(temporary), '--junitxml', str(report)]
    command.extend(str(project / 'backend/tests' / name) for name in PHASES[phase])
    row = {'id': phase, 'status': 'could_not_run', 'tests': 0,
           'failures': 0, 'errors': 0, 'skipped': 0, 'elapsed_seconds': 0.0}
    started = time.monotonic()
    try:
        completed = subprocess.run(
            command, cwd=project / 'backend', env=child_environment(project),
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            timeout=TIMEOUT, check=False)
        row.update(junit_counts(report))
        row['status'] = (
            'failed' if completed.returncode != 0 or row['failures'] or row['errors']
            else 'incomplete' if row['skipped'] else 'passed')
    except subprocess.TimeoutExpired:
        row['status'] = 'timed_out'
    except (ValueError, ET.ParseError):
        row['status'] = 'invalid_report'
    except OSError:
        row['status'] = 'could_not_run'
    row['elapsed_seconds'] = round(time.monotonic() - started, 3)
    return row


def summary_markdown(result):
    lines = [
        '# Eight-phase synthetic validation', '', BOUNDARY, '',
        'Selection version: ' + str(result['selection_version']) + '.',
        'All eight phases requested: ' + str(result['all_phases_selected']).lower() + '.', '',
        '| Phase | Status | Tests | Failures | Errors | Skipped | Seconds |',
        '| --- | --- | ---: | ---: | ---: | ---: | ---: |',
    ]
    for row in result['phases']:
        lines.append('| {id} | {status} | {tests} | {failures} | {errors} | {skipped} | {elapsed_seconds} |'.format(**row))
    lines.extend(['', 'Source status: ' + result['source_status'] + '.',
                  'Synthetic checks passed: ' + str(result['synthetic_passed']).lower() + '.',
                  'All development complete: false. Customer acceptance: false. Production ready: false.', ''])
    lines.extend(['## Declared regression selection', '',
                  'Declared files identify the selection; observed results appear above.', ''])
    for phase, paths in result['test_files'].items():
        lines.extend(['**' + phase + '**', ''])
        lines.extend('- `' + path + '`' for path in paths)
        lines.append('')
    return '\n'.join(lines)


def run_phases(project, output, selected=None):
    project = Path(project).resolve()
    output = Path(output).absolute()
    selected = tuple(PHASES if selected is None else selected)
    for configured in (project / '.env', project / 'backend' / '.env'):
        if configured.exists() or configured.is_symlink():
            raise ValueError('operator_configuration_present')
    if not selected or len(set(selected)) != len(selected) or any(item not in PHASES for item in selected):
        raise ValueError('invalid_phase_selection')
    # Keep generated artifacts outside the source directories.
    output = output.parent.resolve() / output.name
    if any(output == project / folder or (project / folder) in output.parents
           for folder in ('backend/nexus', 'backend/tests', 'scripts')):
        raise ValueError('invalid_output')
    output.mkdir(mode=0o700, parents=False, exist_ok=False)
    before = after = None
    try:
        before = source_state(project)
    except (OSError, ValueError, subprocess.SubprocessError, UnicodeError):
        pass
    rows = []
    for phase in selected:
        if before is None:
            rows.append({'id': phase, 'status': 'not_run', 'tests': 0, 'failures': 0,
                         'errors': 0, 'skipped': 0, 'elapsed_seconds': 0.0})
        else:
            row = run_phase(project, output, phase)
            rows.append(row)
            print('Synthetic phase: {} status={} tests={}'.format(phase, row['status'], row['tests']),
                  file=sys.stderr, flush=True)
    if before is not None:
        try:
            after = source_state(project)
        except (OSError, ValueError, subprocess.SubprocessError, UnicodeError):
            pass
    state = 'unavailable' if before is None or after is None else 'unchanged' if before == after else 'changed'
    result = {
        'format': 'nexus-eight-phase-synthetic-validation-v1',
        'selection_version': SELECTION_VERSION,
        'test_files': selection_manifest(selected),
        'all_phases_selected': len(selected) == len(PHASES),
        'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'source_before': before, 'source_after': after, 'source_status': state,
        'synthetic_passed': state == 'unchanged' and all(row['status'] == 'passed' for row in rows),
        'phases_requested': len(selected), 'phases_passed': sum(row['status'] == 'passed' for row in rows),
        'tests': sum(row['tests'] for row in rows), 'phases': rows,
        'all_development_complete': False, 'customer_acceptance': False,
        'production_ready': False, 'boundary': BOUNDARY,
    }
    with (output / 'phase-report.json').open('x', encoding='utf-8') as stream:
        json.dump(result, stream, indent=2)
    with (output / 'phase-report.md').open('x', encoding='utf-8') as stream:
        stream.write(summary_markdown(result))
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', action='store_true', help='Execute the fixed synthetic tests')
    parser.add_argument('--output-dir', type=Path, help='New private directory under an existing parent')
    parser.add_argument('--phase', choices=tuple(PHASES), action='append')
    args = parser.parse_args(argv)
    if not args.run:
        if args.output_dir is not None:
            parser.error('--output-dir requires --run')
        print(json.dumps({'mode': 'plan', 'selection_version': SELECTION_VERSION,
                          'test_files': selection_manifest(args.phase or PHASES), 'phases': {name: PHASES[name] for name in (args.phase or PHASES)},
                          'boundary': BOUNDARY}, indent=2))
        return 0
    if args.output_dir is None:
        parser.error('--run requires --output-dir')
    try:
        result = run_phases(Path(__file__).resolve().parents[1], args.output_dir, args.phase)
    except (OSError, ValueError):
        print(json.dumps({'synthetic_passed': False, 'failure': 'phase_run_could_not_complete',
                          'production_ready': False, 'boundary': BOUNDARY}))
        return 2
    print(json.dumps({key: result[key] for key in (
        'synthetic_passed', 'selection_version', 'all_phases_selected', 'phases_requested', 'phases_passed', 'tests', 'source_status',
        'all_development_complete', 'customer_acceptance', 'production_ready', 'boundary')},
        sort_keys=True))
    return 0 if result['synthetic_passed'] else 1


if __name__ == '__main__':
    sys.exit(main())
