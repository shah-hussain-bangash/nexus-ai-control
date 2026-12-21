"""Maintenance orchestration against disposable fixtures; no real services stopped."""
import base64
import json
import os
from pathlib import Path

import pytest
from nexus import backup_schedule as schedule
from nexus.encrypted_backup import inspect_encrypted_backup

UNITS = ["nexus-api.service", "nexus-worker.service"]


class Supervisor:
    def __init__(self, states=None, restart_failure=None):
        self.states = dict(states or {unit:"active" for unit in UNITS})
        self.stopped = []
        self.started = []
        self.restart_failure = restart_failure

    def state(self, unit):
        return self.states[unit]

    def stop(self, units):
        self.stopped = list(units)
        self.states.update({unit:"inactive" for unit in units})

    def start(self, unit):
        self.started.append(unit)
        if unit == self.restart_failure:
            raise RuntimeError("PRIVATE-SUPERVISOR-ERROR")
        self.states[unit] = "active"


def root(tmp_path):
    directory = tmp_path / "backups"
    directory.mkdir(mode=0o700)
    return directory


def operation(kind, archive, env):
    if kind == "backup-encrypted":
        archive.write_bytes(b"Synthetic test artifact")


def test_success_stops_then_restores_only_initially_active_writers(tmp_path):
    directory = root(tmp_path)
    supervisor = Supervisor({UNITS[0]:"active", UNITS[1]:"inactive"})
    events = []
    def checked(kind, archive, env):
        assert all(state != "active" for state in supervisor.states.values())
        events.append(kind)
        operation(kind, archive, env)
    report = schedule.run_cycle(directory, UNITS, supervisor, checked, {})
    assert report["completed"] and report["inspection_completed"] and report["writers_restored"]
    assert supervisor.stopped == supervisor.started == [UNITS[0]]
    assert events == ["backup-encrypted", "inspect-encrypted-backup"]
    assert report["restore_verified"] is False and report["off_host_copy_verified"] is False
    assert json.loads(next(directory.glob("*.json")).read_text()) == report


@pytest.mark.parametrize("failure", ["backup-encrypted", "inspect-encrypted-backup"])
def test_failure_retains_partial_artifact_and_restores_writers(tmp_path, failure):
    directory = root(tmp_path)
    supervisor = Supervisor()
    def broken(kind, archive, env):
        if kind == failure:
            archive.write_bytes(b"Partial artifact retained")
            raise RuntimeError("PRIVATE-ERROR")
        operation(kind, archive, env)
    report = schedule.run_cycle(directory, UNITS, supervisor, broken, {})
    assert not report["completed"] and report["writers_restored"]
    assert set(supervisor.started) == set(UNITS)
    assert next(directory.glob("*.enc")).read_bytes() == b"Partial artifact retained"
    assert "PRIVATE" not in json.dumps(report)


def test_restart_failure_attempts_other_units_and_cannot_report_success(tmp_path):
    supervisor = Supervisor(restart_failure=UNITS[0])
    report = schedule.run_cycle(root(tmp_path), UNITS, supervisor, operation, {})
    assert report["error"] == "writer_restart_failed" and not report["completed"]
    assert supervisor.started == UNITS and supervisor.states[UNITS[1]] == "active"


def test_failed_quiescence_does_not_create_archive_and_attempts_restoration(tmp_path):
    supervisor = Supervisor()
    supervisor.stop = lambda units: None
    def forbidden(*args):
        pytest.fail("Backup ran while a declared writer was active")
    report = schedule.run_cycle(root(tmp_path), UNITS, supervisor, forbidden, {})
    assert report["error"] == "writer_quiescence_failed" and not report["backup_created"]
    assert supervisor.started == UNITS


def test_reactivation_during_snapshot_prevents_success(tmp_path):
    supervisor = Supervisor()
    def reactivated(kind, archive, env):
        operation(kind, archive, env)
        supervisor.states[UNITS[0]] = "active"
    report = schedule.run_cycle(root(tmp_path), UNITS, supervisor, reactivated, {})
    assert report["error"] == "writer_quiescence_failed"
    assert report["backup_created"] and not report["inspection_completed"] and not report["completed"]


def test_concurrent_cycle_is_rejected_before_any_service_control(tmp_path):
    directory = root(tmp_path)
    supervisor = Supervisor()
    with schedule.exclusive_cycle(directory):
        with pytest.raises(schedule.CycleError, match="already_running"):
            schedule.run_cycle(directory, UNITS, supervisor, operation, {})
    assert not supervisor.stopped and not list(directory.glob("*.enc"))


@pytest.mark.parametrize("units", [[], UNITS * 2, ["--all"], ["nexus-api.socket"],
                                  ["other-api.service"], ["nexus-scheduled-backup.service"]])
def test_undeclared_or_ambiguous_unit_lists_are_rejected(tmp_path, units):
    with pytest.raises(schedule.CycleError):
        schedule.run_cycle(root(tmp_path), units, Supervisor(), operation, {})


def test_destination_must_already_exist_and_be_private(tmp_path):
    with pytest.raises(schedule.CycleError):
        schedule.private_directory(tmp_path / "missing")
    if os.name == "posix":
        directory = root(tmp_path)
        directory.chmod(0o755)
        with pytest.raises(schedule.CycleError):
            schedule.private_directory(directory)


def test_each_cycle_preserves_previous_archives_and_receipts(tmp_path):
    directory = root(tmp_path)
    first = schedule.run_cycle(directory, UNITS, Supervisor(), operation, {})
    before = {path.name:path.read_bytes() for path in directory.glob("*.enc")}
    second = schedule.run_cycle(directory, UNITS, Supervisor(), operation, {})
    assert first["archive_name"] != second["archive_name"]
    assert all((directory / name).read_bytes() == raw for name, raw in before.items())
    assert len(list(directory.glob("*.enc"))) == len(list(directory.glob("*.json"))) == 2


def test_mounted_encryption_key_goes_only_to_the_child_environment(tmp_path, monkeypatch):
    monkeypatch.delenv(schedule.KEY, raising=False)
    key = base64.b64encode(os.urandom(32)).decode()
    path = tmp_path / "key"
    path.write_text(key + "\n")
    monkeypatch.setenv(schedule.KEY + "_FILE", str(path.resolve()))
    env = schedule.child_environment()
    assert env[schedule.KEY] == key and schedule.KEY + "_FILE" not in env
    assert schedule.KEY not in os.environ
    monkeypatch.setenv(schedule.KEY, key)
    with pytest.raises(schedule.CycleError):
        schedule.child_environment()


def test_actual_encrypted_cli_backup_and_inspection_are_scheduled_quiesced(ctx, tmp_path, monkeypatch):
    directory = root(tmp_path)
    settings = ctx["settings"]
    from sqlalchemy.engine import make_url
    if make_url(settings.database_url).get_backend_name() != "sqlite":
        pytest.skip("The disposable CLI scheduling exercise uses SQLite; target PostgreSQL acceptance is separate.")
    key = base64.b64encode(os.urandom(32)).decode()
    monkeypatch.setenv(schedule.KEY, key)
    monkeypatch.delenv(schedule.KEY + "_FILE", raising=False)
    env = {name:value for name,value in os.environ.items() if not name.startswith("NEXUS_")}
    env.update(NEXUS_DATABASE_URL=settings.database_url, NEXUS_MOCK_DATABASE=settings.mock_database,
               NEXUS_SECRET=settings.secret, NEXUS_AGENT_SECRET=settings.agent_secret)
    env[schedule.KEY] = key
    # The fixture has no service writers. The actual encryption/inspection CLI
    # uses its real disposable control/business databases after fake-unit quiescence.
    supervisor = Supervisor()
    report = schedule.run_cycle(directory, UNITS, supervisor=supervisor, environment=env)
    assert report["completed"], report
    assert inspect_encrypted_backup(directory / report["archive_name"])["authenticated"]
    assert supervisor.started == UNITS
    assert ctx["connector"].count() == 0


def test_missing_key_fails_before_stopping_any_writer(tmp_path, monkeypatch):
    monkeypatch.delenv(schedule.KEY, raising=False)
    monkeypatch.delenv(schedule.KEY + "_FILE", raising=False)
    supervisor = Supervisor()
    with pytest.raises(schedule.CycleError, match="key_unavailable"):
        schedule.run_cycle(root(tmp_path), UNITS, supervisor=supervisor)
    assert not supervisor.stopped


def test_partial_stop_failure_still_attempts_every_original_writer(tmp_path):
    supervisor = Supervisor()
    def partial(units):
        supervisor.states[units[0]] = "inactive"
        raise RuntimeError("PRIVATE-STOP-ERROR")
    supervisor.stop = partial
    report = schedule.run_cycle(root(tmp_path), UNITS, supervisor, operation, {})
    assert not report["completed"] and report["error"] == "writer_quiescence_failed"
    assert supervisor.started == UNITS and report["writers_restored"]


def test_archive_timeout_kills_its_owned_process_group(monkeypatch, tmp_path):
    from types import SimpleNamespace
    import subprocess
    process = SimpleNamespace(pid=12345, returncode=None)
    process.poll = lambda: process.returncode
    def wait(timeout):
        if process.returncode is None:
            raise subprocess.TimeoutExpired("private-command-not-printed", timeout)
        return process.returncode
    process.wait = wait
    killed = []
    def killpg(pid, signal):
        killed.append(pid)
        process.returncode = -9
    monkeypatch.setattr(schedule, "os", SimpleNamespace(name="posix", killpg=killpg))
    monkeypatch.setattr(schedule, "signal", SimpleNamespace(SIGKILL=9))
    monkeypatch.setattr(schedule.subprocess, "Popen", lambda *args, **kwargs: process)
    with pytest.raises(schedule.CycleError, match="archive_operation_failed"):
        schedule.archive_command("backup-encrypted", tmp_path / "new.enc", {})
    assert killed == [12345]
