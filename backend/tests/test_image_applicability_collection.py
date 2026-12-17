"""Evidence identity/selection and ownership controls; no local Docker daemon required."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import pytest


def load_collector():
    path = Path(__file__).resolve().parents[2] / 'scripts/collect_image_applicability.py'
    spec = importlib.util.spec_from_file_location('applicability_collector', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def inventories():
    item = {'id': 'pkg-id', 'name': 'libsqlite3-0', 'version': '3.46.1-7', 'type': 'deb'}
    return {'artifacts': [item], 'source': {'metadata': {'imageID': 'sha256:' + 'b' * 64}}}, {'matches': [{'artifact': dict(item),
            'vulnerability': {'id': 'CVE-FIXTURE', 'severity': 'High'}}]}


@pytest.mark.parametrize('tamper', ['version', 'artifact_id', 'package_argument'])
def test_collection_refuses_inconsistent_or_option_like_package_input(tamper):
    module = load_collector()
    sbom, scan = inventories()
    if tamper == 'version':
        scan['matches'][0]['artifact']['version'] = 'other'
    elif tamper == 'artifact_id':
        scan['matches'][0]['artifact']['id'] = 'unknown'
    else:
        sbom['artifacts'][0]['name'] = scan['matches'][0]['artifact']['name'] = '--help'
    with pytest.raises((ValueError, KeyError)):
        module.selection(sbom, scan)


def test_non_dpkg_high_matches_stay_explicit_and_duplicates_do_not_repeat_package_queries():
    module = load_collector()
    sbom, scan = inventories()
    scan['matches'].append(scan['matches'][0])
    item = {'id': 'wheel', 'name': 'example', 'version': '1', 'type': 'python'}
    sbom['artifacts'].append(item)
    scan['matches'].append({'artifact': item, 'vulnerability': {'id': 'CVE-WHEEL', 'severity': 'High'}})
    selected = module.selection(sbom, scan)
    assert selected['high_match_count'] == 3
    assert selected['debian_packages'] == [{'name': 'libsqlite3-0', 'version': '3.46.1-7'}]
    assert selected['unhandled_high_matches'][0]['reason'] == 'not-dpkg-scope'
    # Compile the exact Linux probe locally without executing Linux/native observations.
    compile(module.PROBE, 'container-applicability-probe', 'exec')


def test_foreign_sbom_image_is_rejected_before_starting_a_container(tmp_path, monkeypatch):
    module = load_collector()
    sbom, scan = inventories()
    sbom['source']['metadata']['imageID'] = 'sha256:' + 'e' * 64
    sp, vp = tmp_path / 'sbom.json', tmp_path / 'scan.json'
    sp.write_text(json.dumps(sbom)); vp.write_text(json.dumps(scan))
    monkeypatch.setattr(sys, 'argv', ['probe', '--image', 'tag', '--sbom', str(sp), '--scan', str(vp),
        '--source-revision', 'c' * 40, '--source-tree', 'd' * 40, '--output', str(tmp_path / 'facts.json')])
    monkeypatch.setattr(module.subprocess, 'check_output', lambda *a, **k: json.dumps([{'Id': 'sha256:' + 'b' * 64}]))
    def must_not_run(*a, **k):
        pytest.fail('A foreign SBOM must not start or remove a container')
    monkeypatch.setattr(module.subprocess, 'run', must_not_run)
    with pytest.raises(SystemExit, match='SBOM image identity'):
        module.main()


@pytest.mark.parametrize('scenario', ['success', 'repo_digest_binding', 'timeout', 'probe_failure', 'foreign', 'daemon_unavailable', 'cleanup_failure', 'package_mismatch'])
def test_collection_never_removes_foreign_containers_or_writes_a_false_receipt(tmp_path, monkeypatch, scenario):
    module = load_collector()
    sbom, scan = inventories()
    if scenario == 'repo_digest_binding':
        # Containerd may inspect an index ID while Syft records distinct config/manifest IDs.
        sbom['source']['metadata'] = {'imageID': 'sha256:' + 'e' * 64,
            'manifestDigest': 'sha256:' + 'f' * 64, 'repoDigests': ['nexus-fixture@sha256:' + 'b' * 64]}
    sp, vp = tmp_path / 'sbom.json', tmp_path / 'scan.json'
    sp.write_text(json.dumps(sbom)); vp.write_text(json.dumps(scan))
    output = tmp_path / 'public' / 'facts.json'
    token, image_id = 'a' * 32, 'sha256:' + 'b' * 64
    monkeypatch.setattr(sys, 'argv', ['probe', '--image', 'tag', '--sbom', str(sp), '--scan', str(vp),
        '--source-revision', 'c' * 40, '--source-tree', 'd' * 40, '--output', str(output)])
    monkeypatch.setattr(module.secrets, 'token_hex', lambda n: token)
    monkeypatch.setattr(module.subprocess, 'check_output', lambda *a, **k: json.dumps([{'Id': image_id, 'Config': {'User': 'nexus', 'Env': ['PRIVATE=never-publish']}}]))
    calls = []
    def run(command, **kwargs):
        calls.append(command)
        if command[1] == 'run':
            assert image_id in command and '--network' in command and 'none' in command
            assert '--cap-drop' in command and '--read-only' in command and '-B' in command
            if scenario == 'timeout':
                raise subprocess.TimeoutExpired(command, 120)
            report = {'collected': True, 'uid': 10001,
                      'packages': [{'name': 'libsqlite3-0', 'version': 'wrong' if scenario == 'package_mismatch' else '3.46.1-7'}]}
            return subprocess.CompletedProcess(command, 1 if scenario == 'probe_failure' else 0, json.dumps(report), 'PRIVATE=never-publish')
        if command[2] == 'inspect':
            if scenario == 'daemon_unavailable':
                return subprocess.CompletedProcess(command, 1, '', 'Cannot connect to daemon')
            return subprocess.CompletedProcess(command, 0, json.dumps({'io.nexus.verification': 'foreign' if scenario == 'foreign' else token}), '')
        assert command[2] == 'rm'
        return subprocess.CompletedProcess(command, 1 if scenario == 'cleanup_failure' else 0, '', '')
    monkeypatch.setattr(module.subprocess, 'run', run)
    if scenario in ('success', 'repo_digest_binding'):
        module.main()
        receipt = json.loads(output.read_text())
        assert receipt['owned_container_cleanup_verified'] and receipt['docker_inspect_id'] == image_id
        assert receipt['disposition'].startswith('OPEN:')
        assert 'PRIVATE' not in output.read_text()
    else:
        with pytest.raises(SystemExit):
            module.main()
        assert not output.exists()
    removals = [c for c in calls if c[1:3] == ['container', 'rm']]
    assert bool(removals) == (scenario not in ('foreign', 'daemon_unavailable'))
    assert all(c[-1] == 'nexus-applicability-' + token for c in removals)
    assert not list(tmp_path.rglob('*.private.log'))
