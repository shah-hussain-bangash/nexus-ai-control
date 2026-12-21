"""Opt-in maintenance backup cycle; never enables a timer or deletes an archive."""
import argparse
import base64
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import sys
import time
from uuid import uuid4

KEY = "NEXUS_BACKUP_ENCRYPTION_KEY"
UNIT = re.compile(r"nexus-[A-Za-z0-9_.@:-]{1,100}\.service")


class CycleError(RuntimeError):
    pass


class Systemd:
    def invoke(self, *args):
        if sys.platform != "linux":
            raise CycleError("supervisor_unavailable")
        try:
            result = subprocess.run(["systemctl", "--user", *args], stdin=subprocess.DEVNULL,
                capture_output=True, text=True, timeout=60, check=True)
        except (OSError, subprocess.SubprocessError):
            raise CycleError("supervisor_unavailable") from None
        return result.stdout.strip()

    def state(self, unit):
        if self.invoke("show", "--property=LoadState", "--value", unit) != "loaded":
            raise CycleError("writer_unit_unavailable")
        value = self.invoke("show", "--property=ActiveState", "--value", unit)
        if value not in ("active", "inactive", "failed"):
            raise CycleError("writer_unit_transitioning")
        return value

    def stop(self, units):
        if units:
            self.invoke("stop", *units)

    def start(self, unit):
        self.invoke("start", unit)


def validate_units(units):
    if (not 1 <= len(units) <= 16 or len(set(units)) != len(units) or
            any(type(unit) is not str or not UNIT.fullmatch(unit) or
                unit.startswith("nexus-scheduled-backup") for unit in units)):
        raise CycleError("invalid_writer_units")


def private_directory(value):
    requested = Path(value)
    if not requested.is_absolute() or requested.is_symlink():
        raise CycleError("invalid_destination")
    root = requested.resolve()
    if not root.is_dir() or (os.name == "posix" and stat.S_IMODE(root.stat().st_mode) & 0o077):
        raise CycleError("destination_not_private")
    return root


@contextmanager
def exclusive_cycle(root):
    path = root / ".nexus-backup-cycle.lock"
    flags = os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0)
    if path.is_symlink():
        raise CycleError("backup_lock_unavailable")
    fd = os.open(path, flags, 0o600)
    stream = os.fdopen(fd, "r+b")
    locked = False
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise CycleError("backup_lock_unavailable")
        if os.fstat(fd).st_size == 0:
            stream.write(b"0")
            stream.flush()
        stream.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise CycleError("backup_cycle_already_running") from None
        locked = True
        yield
    finally:
        if locked:
            stream.seek(0)
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(fd, fcntl.LOCK_UN)
        stream.close()


def child_environment():
    from .secret_inputs import read_secret
    try:
        value = read_secret(KEY)
        if len(base64.b64decode(value, validate=True)) != 32:
            raise ValueError()
    except (RuntimeError, ValueError):
        raise CycleError("backup_key_unavailable") from None
    env = dict(os.environ)
    env.pop(KEY + "_FILE", None)
    env[KEY] = value
    return env


def archive_command(operation, destination, env):
    argv = [sys.executable, "-m", "nexus.cli", operation,
            "--destination" if operation == "backup-encrypted" else "--source", str(destination)]
    if operation == "backup-encrypted":
        argv.append("--quiesced")
    process = None
    try:
        process = subprocess.Popen(argv, env=env, stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            start_new_session=os.name == "posix",
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0)
        process.wait(timeout=1000 if operation == "backup-encrypted" else 120)
        if process.returncode:
            raise CycleError("archive_operation_failed")
    except (OSError, subprocess.SubprocessError):
        raise CycleError("archive_operation_failed") from None
    finally:
        if process is not None and process.poll() is None:
            try:
                if os.name == "posix":
                    os.killpg(process.pid, signal.SIGKILL)
                else:
                    subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL, timeout=10, check=False)
                    process.kill()
                process.wait(timeout=10)
            except (OSError, subprocess.SubprocessError):
                raise CycleError("archive_process_cleanup_failed") from None


def run_cycle(directory, units, supervisor=None, operation=None, environment=None):
    """A caller must own the complete declared writer set and its maintenance window."""
    validate_units(units)
    root = private_directory(directory)
    supervisor = supervisor or Systemd()
    operation = operation or archive_command
    env = child_environment() if environment is None else environment
    with exclusive_cycle(root):
        started = time.monotonic()
        identifier = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex
        archive = root / ("nexus-" + identifier + ".enc")
        receipt = root / ("nexus-" + identifier + ".json")
        report = {"format":"nexus-scheduled-backup-run", "format_version":1,
            "archive_name":archive.name, "completed":False, "backup_created":False,
            "inspection_completed":False, "writers_restored":False,
            "initial_active_writers":0, "error":None,
            "restore_verified":False, "off_host_copy_verified":False}
        active = []
        stopping = False
        phase = "preflight_failed"
        try:
            active = [unit for unit in units if supervisor.state(unit) == "active"]
            report["initial_active_writers"] = len(active)
            phase = "writer_quiescence_failed"
            stopping = True
            supervisor.stop(active)
            if any(supervisor.state(unit) not in ("inactive", "failed") for unit in units):
                raise CycleError("writers_not_stopped")
            phase = "encrypted_backup_failed"
            operation("backup-encrypted", archive, env)
            if archive.is_symlink() or not archive.is_file() or archive.stat().st_size == 0:
                raise CycleError("archive_not_created")
            report["backup_created"] = True
            # A writer reactivated during the declared maintenance window invalidates this cycle.
            phase = "writer_quiescence_failed"
            if any(supervisor.state(unit) not in ("inactive", "failed") for unit in units):
                raise CycleError("writer_reactivated")
            phase = "archive_inspection_failed"
            operation("inspect-encrypted-backup", archive, env)
            report["inspection_completed"] = True
        except Exception:
            report["error"] = phase
        finally:
            restored = True
            if stopping:
                # Attempt every originally active unit even if an earlier restart fails.
                for unit in active:
                    try:
                        supervisor.start(unit)
                        if supervisor.state(unit) != "active":
                            restored = False
                    except Exception:
                        restored = False
            report["writers_restored"] = restored
            if not restored:
                report["error"] = "writer_restart_failed"
        report["completed"] = bool(report["backup_created"] and report["inspection_completed"] and
                                   report["writers_restored"] and report["error"] is None)
        report["duration_seconds"] = round(max(0, time.monotonic() - started), 3)
        report["boundary"] = ("Declared systemd writer units and recorded checks only. "
            "The operator must exclude undeclared writers and external reactivation throughout the maintenance window. "
            "No timer enabled, archive deleted, active data restored or RPO/RTO acceptance granted.")
        fd = os.open(receipt, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as output:
            json.dump(report, output, sort_keys=True)
            output.write("\n")
            output.flush()
            os.fsync(output.fileno())
        return report


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run one explicitly configured encrypted maintenance backup cycle.")
    parser.add_argument("--destination-directory", required=True)
    parser.add_argument("--writer-unit", action="append", required=True)
    args = parser.parse_args(argv)
    def interrupted(signum, frame):
        raise CycleError("cycle_interrupted")
    previous = {number: signal.signal(number, interrupted) for number in (signal.SIGTERM, signal.SIGINT)}
    try:
        report = run_cycle(args.destination_directory, args.writer_unit)
    except Exception:
        print(json.dumps({"completed":False, "error":"backup_cycle_unavailable"}))
        return 2
    finally:
        for number, handler in previous.items():
            signal.signal(number, handler)
    print(json.dumps(report, sort_keys=True))
    return 0 if report["completed"] else 2


if __name__ == "__main__":
    sys.exit(main())
