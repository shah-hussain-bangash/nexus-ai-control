"""The opt-in query experiment must stay disposable and preserve prior artifacts."""
import importlib.util
import json
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[2] / 'scripts/measure_history_queries.py'
spec = importlib.util.spec_from_file_location('history_query_measurement', SOURCE)
measurement = importlib.util.module_from_spec(spec)
spec.loader.exec_module(measurement)


def args(tmp_path, *extra):
    return ['--run', '--rows', '100', '--samples', '3', '--warmups', '1',
            '--scratch-root', str(tmp_path / 'scratch'), '--output', str(tmp_path / 'receipt.json'), *extra]


def test_index_experiment_preserves_results_state_cleanup_and_ignores_operator_inputs(tmp_path, monkeypatch):
    primary = tmp_path / 'primary.db'; primary.write_bytes(b'Primary canary: do not open or migrate.')
    monkeypatch.setenv('NEXUS_DATABASE_URL', 'sqlite:///' + str(primary))
    monkeypatch.setenv('NEXUS_TEST_DATABASE_URL', 'postgresql://not-an-authorized-service.invalid/primary')
    monkeypatch.chdir(tmp_path)
    (tmp_path / '.env').write_text('NEXUS_DATABASE_URL=invalid-operator-input\nNEXUS_SECRET_FILE=absent-secret-file\n')
    argv = args(tmp_path)
    argv[2:3] = ['100', '200']
    assert measurement.main([*argv, '--compare-indexes']) == 0
    report = json.loads((tmp_path / 'receipt.json').read_text())
    assert report['passed'] and len(report['datasets']) == 2
    for fixture in report['datasets']:
        assert fixture['cleanup_passed'] and fixture['business_state_unchanged'] and fixture['downstream_effects'] == 0
        assert fixture['business_state_before'] == fixture['business_state_after']
        baseline = fixture['strategies']['baseline']; indexed = fixture['strategies']['temporary_indexes']
        assert all('benchmark_' not in row[1] for table in baseline['indexes'].values() for row in table)
        assert any('benchmark_' in row[1] for table in indexed['indexes'].values() for row in table)
        assert len(baseline['cases']) == 21
        for name, case in baseline['cases'].items():
            assert len(case['samples_ms']) == 3 and case['plans']
            assert case['semantic_page_sha256'] == indexed['cases'][name]['semantic_page_sha256']
        assert baseline['cases']['action_hidden_scope']['rows_returned'] == 0
        assert baseline['cases']['approval_older_reference']['rows_returned'] == 1
        assert baseline['cases']['action_reference_exact']['rows_returned'] == 1
        assert baseline['cases']['approval_reference_via_action']['rows_returned'] == 1
    assert primary.read_bytes() == b'Primary canary: do not open or migrate.'
    assert not list((tmp_path / 'scratch').iterdir())


def test_existing_receipt_is_not_overwritten_and_no_fixture_is_created(tmp_path):
    (tmp_path / 'receipt.json').write_text('Preserve previous evidence.')
    with pytest.raises(SystemExit) as error: measurement.main(args(tmp_path))
    assert error.value.code == 2
    assert (tmp_path / 'receipt.json').read_text() == 'Preserve previous evidence.'
    assert not (tmp_path / 'scratch').exists()


@pytest.mark.parametrize('extra', [['--rows', '99'], ['--rows', '25001'], ['--rows', '100', '100'],
                                  ['--samples', '2'], ['--samples', '31'], ['--warmups', '0']])
def test_invalid_bounds_stop_before_fixture_creation(tmp_path, extra):
    with pytest.raises(SystemExit) as error: measurement.main(args(tmp_path, *extra))
    assert error.value.code == 2 and not (tmp_path / 'scratch').exists()


def test_fixture_creation_requires_explicit_run(tmp_path):
    with pytest.raises(SystemExit) as error: measurement.main(args(tmp_path)[1:])
    assert error.value.code == 2 and not (tmp_path / 'scratch').exists()


def test_cleanup_refuses_wrong_ownership_without_removing_canary(tmp_path):
    fixture = tmp_path / 'nexus-history-foreign'; fixture.mkdir()
    (fixture / '.owner').write_text('another-owner')
    (fixture / 'canary.txt').write_text('Retain this fixture.')
    with pytest.raises(RuntimeError, match='ownership'): measurement.cleanup_owned(fixture, tmp_path, 'this-owner')
    assert (fixture / 'canary.txt').read_text() == 'Retain this fixture.'


def test_failed_query_cannot_produce_passing_receipt_and_owned_fixture_is_cleaned(tmp_path, monkeypatch):
    def unavailable(*unused): raise RuntimeError('Controlled measurement failure')
    monkeypatch.setattr(measurement, 'measure_cases', unavailable)
    assert measurement.main(args(tmp_path)) == 1
    report = json.loads((tmp_path / 'receipt.json').read_text())
    assert report['passed'] is False and report['failure_category'] == 'RuntimeError'
    assert not list((tmp_path / 'scratch').iterdir())
