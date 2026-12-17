"""Fault injection for measured-image native evidence, using disposable files only."""
import base64
import hashlib
from importlib import metadata
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest

SPEC = importlib.util.spec_from_file_location(
    'native_artifact_evidence', Path(__file__).resolve().parents[2] / 'scripts/native_artifacts.py')
native = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(native)


@pytest.fixture
def installed(tmp_path, monkeypatch):
    environment = tmp_path / 'environment'
    environment.mkdir()
    path = environment / 'module.so'
    contents = b'synthetic native file'
    path.write_bytes(contents)
    digest = base64.urlsafe_b64encode(hashlib.sha256(contents).digest()).decode().rstrip('=')
    entry = metadata.PackagePath('module.so')
    entry.hash = metadata.FileHash('sha256=' + digest)
    distribution = SimpleNamespace(version='1.0', files=[entry], locate_file=lambda item: environment / item)
    monkeypatch.setattr(native.sys, 'prefix', str(environment))
    monkeypatch.setattr(native.metadata, 'distribution', lambda name: distribution)
    return path, entry, distribution


def test_manifest_measures_actual_bytes_and_discloses_unsigned_record_boundary(installed):
    path, entry, distribution = installed
    report = native.collect_native_artifacts()
    assert len(report['packages']) == 5
    assert report['selected_distributions'] == [p['name'] for p in report['packages']]
    assert 'Other wheel distributions, operating-system' in report['scope']
    file = report['packages'][0]['files'][0]
    assert file['sha256'] == hashlib.sha256(path.read_bytes()).hexdigest()
    assert file['path_in_environment'] == 'module.so'
    assert file['size_bytes'] == path.stat().st_size
    assert 'Not independent publisher authentication' in report['scope']


def test_modified_native_file_cannot_keep_record_consistency_pass(installed):
    path, entry, distribution = installed
    path.write_bytes(b'modified after installation')
    with pytest.raises(RuntimeError, match='NATIVE_RECORD_HASH_MISMATCH'):
        native.collect_native_artifacts()


def test_missing_file_cannot_be_omitted_from_native_evidence(installed):
    path, entry, distribution = installed
    path.unlink()
    with pytest.raises(FileNotFoundError):
        native.collect_native_artifacts()


def test_record_pointing_outside_environment_is_rejected_before_read(installed):
    path, entry, distribution = installed
    outside = path.parent.parent / 'outside.so'
    outside.write_bytes(path.read_bytes())
    distribution.locate_file = lambda item: outside
    with pytest.raises(RuntimeError, match='NATIVE_FILE_OUTSIDE_ENVIRONMENT'):
        native.collect_native_artifacts()


def test_missing_record_digest_cannot_be_reported_as_consistent(installed):
    path, entry, distribution = installed
    entry.hash = None
    with pytest.raises(RuntimeError, match='NATIVE_RECORD_SHA256_MISSING'):
        native.collect_native_artifacts()


def test_missing_native_inventory_cannot_report_empty_success(installed):
    path, entry, distribution = installed
    distribution.files = []
    with pytest.raises(RuntimeError, match='NATIVE_FILES_MISSING'):
        native.collect_native_artifacts()


@pytest.fixture
def pillow_file(installed, monkeypatch):
    path, _, base_distribution = installed
    pillow_path = path.parent / 'PIL' / '_imaging.so'
    pillow_path.parent.mkdir()
    contents = b'synthetic Pillow native component'
    pillow_path.write_bytes(contents)
    entry = metadata.PackagePath('PIL/_imaging.so')
    digest = base64.urlsafe_b64encode(hashlib.sha256(contents).digest()).decode().rstrip('=')
    entry.hash = metadata.FileHash('sha256=' + digest)
    distribution = SimpleNamespace(version='13.0.0', files=[entry],
                                   locate_file=lambda item: path.parent / item)
    monkeypatch.setattr(native.metadata, 'distribution',
                        lambda name: distribution if name == 'Pillow' else base_distribution)
    return pillow_path, distribution


def test_pillow_rendering_library_is_measured(pillow_file):
    path, _ = pillow_file
    report = native.collect_native_artifacts()
    package = next((p for p in report['packages'] if p['name'] == 'Pillow'), None)
    assert package is not None, 'The native renderer must not be absent from the selected inventory'
    assert package['version'] == '13.0.0'
    assert package['files'] == [{'path_in_environment': 'PIL/_imaging.so',
                                 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                                 'size_bytes': path.stat().st_size,
                                 'matches_installed_record': True}]


def test_changed_pillow_bytes_cannot_keep_inventory_pass(pillow_file):
    path, _ = pillow_file
    path.write_bytes(b'changed Pillow bytes')
    with pytest.raises(RuntimeError, match='NATIVE_RECORD_HASH_MISMATCH'):
        native.collect_native_artifacts()


def test_empty_pillow_record_cannot_keep_inventory_pass(pillow_file):
    _, distribution = pillow_file
    distribution.files = []
    with pytest.raises(RuntimeError, match='NATIVE_FILES_MISSING:Pillow'):
        native.collect_native_artifacts()


def test_missing_pillow_distribution_cannot_keep_inventory_pass(installed, monkeypatch):
    _, _, distribution = installed
    def lookup(name):
        if name == 'Pillow':
            raise metadata.PackageNotFoundError(name)
        return distribution
    monkeypatch.setattr(native.metadata, 'distribution', lookup)
    with pytest.raises(metadata.PackageNotFoundError):
        native.collect_native_artifacts()
