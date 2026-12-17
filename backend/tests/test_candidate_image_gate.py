"""Fail-closed scan evidence and refusal to delete a foreign review image."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import pytest

SPEC = importlib.util.spec_from_file_location('candidate_image_gate', Path(__file__).resolve().parents[2] / 'scripts/verify_candidate_image.py')
gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gate)


def inventory():
    return {'artifacts': [{'name': 'fastapi', 'type': 'python'}, {'name': 'python3.14', 'type': 'deb'}]}


def test_empty_inventory_cannot_report_zero_critical_pass():
    with pytest.raises(RuntimeError, match='APPLICATION_INVENTORY_MISSING'):
        gate.scan_summary({'artifacts': []}, {'matches': []})


def test_application_only_catalog_cannot_hide_os_findings():
    with pytest.raises(RuntimeError, match='OS_INVENTORY_MISSING'):
        gate.scan_summary({'artifacts': inventory()['artifacts'][:1]}, {'matches': []})


def test_critical_and_lower_findings_remain_intact_when_gate_fails():
    scan = {'matches': [{'vulnerability': {'severity': s}} for s in ['Critical', 'High', 'Medium']]}
    before = copy.deepcopy(scan)
    result = gate.scan_summary(inventory(), scan)
    assert result['critical_gate_passed'] is False
    assert result['matches_by_severity'] == {'Critical': 1, 'High': 1, 'Medium': 1}
    assert scan == before


def test_high_findings_are_reported_without_being_suppressed():
    scan = {'matches': [{'vulnerability': {'severity': 'High'}}] * 2}
    result = gate.scan_summary(inventory(), scan)
    assert result['critical_gate_passed'] is True
    assert result['matches_by_severity'] == {'High': 2}
    assert len(scan['matches']) == 2
    assert 'risk_acceptance' not in result


def test_foreign_image_tag_is_never_deleted_or_reported_as_pass(tmp_path, monkeypatch):
    commands = []
    foreign = [{'Id': 'sha256:' + 'f' * 64, 'Config': {'Labels': {'io.nexus.candidate-ci': 'someone-else'}}}]

    def execute(args, **kwargs):
        commands.append(args)
        if args[:2] == ['git', 'status']:
            return subprocess.CompletedProcess(args, 0, '', '')
        if args[:2] == ['git', 'rev-parse']:
            return subprocess.CompletedProcess(args, 0, 'a' * 40 + '\n', '')
        if args[:3] == ['docker', 'image', 'inspect']:
            return subprocess.CompletedProcess(args, 0, json.dumps(foreign), '')
        if args[:3] == ['docker', 'container', 'inspect']:
            return subprocess.CompletedProcess(args, 1, '', 'Error: No such container')
        raise AssertionError('Unexpected external command')

    monkeypatch.setattr(gate, 'execute', execute)
    monkeypatch.setattr(gate.secrets, 'token_hex', lambda size: 'a' * 32)
    output = tmp_path / 'fresh-evidence'
    monkeypatch.setattr(sys, 'argv', ['verify_candidate_image.py', '--output-dir', str(output)])
    assert gate.main() == 1
    result = json.loads((output / 'candidate-build-evidence.json').read_text())
    assert result['passed'] is False
    assert result['owned_image_tag_cleanup_verified'] is False
    assert result['failure']['phase'] == 'source'
    assert not any('rm' in command or 'build' in command for command in commands)
