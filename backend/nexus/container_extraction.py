"""Linux-only, no-network parser container; the Docker daemon is operator-trusted."""
from copy import copy
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from threading import Thread
from uuid import uuid4

MAX_RESULT = 131072
IMAGE_ID = re.compile(r"sha256:[a-f0-9]{64}")
UNAVAILABLE = {"error_code": "EXTRACTOR_CONTAINER_UNAVAILABLE"}


def validate_container(settings):
    if settings.ingestion_extraction_backend not in ("process", "container"):
        raise RuntimeError("Extraction backend must be process or container.")
    if settings.ingestion_extraction_backend != "container":
        return
    if not IMAGE_ID.fullmatch(settings.ingestion_container_image):
        raise RuntimeError("Container extraction requires an installed sha256 image ID.")
    socket = settings.ingestion_container_socket
    if (not isinstance(socket, str) or not socket.startswith("/") or
            len(socket) > 200 or any(ord(c) < 33 or c == "," for c in socket)):
        raise RuntimeError("Container extraction requires a local absolute Unix socket path.")


def command(settings, source, config, name, *, scanner=False):
    """No shell, automatic pulls, host networking, output mounts or application env."""
    validate_container(settings)
    mounts = []
    for host, target in ((source, "/input/source.bin"), (config, "/input/config.json")):
        host = str(Path(host).resolve())
        if "," in host or any(ord(c) < 32 for c in host):
            raise ValueError("Unsupported container input path")
        mounts += ["--mount", "type=bind,source=" + host + ",target=" + target + ",readonly"]
    memory = "2g" if scanner else "1g"
    return ["docker", "--host", "unix://" + settings.ingestion_container_socket,
            "run", "--name", name, "--rm", "--pull", "never", "--init",
            "--network", "none", "--read-only", "--user", "65532:65532",
            "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
            "--memory", memory, "--memory-swap", memory, "--cpus", "1",
            "--pids-limit", "32", "--ulimit", "fsize=16777216:16777216",
            "--tmpfs", "/work:rw,noexec,nosuid,nodev,size=16777216,mode=1777",
            "--tmpfs", "/tmp:rw,noexec,nosuid,nodev,size=16777216,mode=1777",
            "--env", "OMP_THREAD_LIMIT=1", *mounts, settings.ingestion_container_image]


def decode_result(raw):
    if not 1 <= len(raw) <= MAX_RESULT:
        return {"error_code": "EXTRACTOR_RESULT_INVALID"}
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate result field")
            result[key] = value
        return result
    def reject(value):
        raise ValueError("Nonfinite result")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=reject)
    except (ValueError, UnicodeError, RecursionError):
        return {"error_code": "EXTRACTOR_RESULT_INVALID"}


def run_container(data, job, settings, *, scanner=False):
    if sys.platform != "linux":
        return dict(UNAVAILABLE)
    if scanner:
        settings = copy(settings)
        settings.ingestion_extraction_backend = "container"
        settings.ingestion_container_image = settings.ingestion_scanner_image
    name = ("nexus-scan-" if scanner else "nexus-extract-") + uuid4().hex
    with tempfile.TemporaryDirectory(prefix="nexus-container-intake-") as temp:
        root = Path(temp)
        os.chmod(root, 0o700)
        source, config = root / "source.bin", root / "config.json"
        source.write_bytes(data)
        config.write_text(json.dumps({"format": job.format, "language": job.language,
            "mode": job.extraction_mode, "ocr_enabled": bool(settings.ingestion_ocr_enabled),
            "ocr_languages": settings.ingestion_ocr_languages, "tesseract": "tesseract",
            "timeout_seconds": settings.ingestion_timeout_seconds}), encoding="utf-8")
        # The daemon mounts only these two files; the private parent directory is not mounted.
        source.chmod(0o444)
        config.chmod(0o444)
        env = {key: os.environ[key] for key in ("PATH", "SystemRoot", "SYSTEMROOT", "WINDIR") if key in os.environ}
        env.update(HOME=temp, DOCKER_CONFIG=temp)
        process = None
        reader = None
        chunks = []
        result = dict(UNAVAILABLE)
        try:
            argv = command(settings, source, config, name, scanner=scanner)
            process = subprocess.Popen(argv, env=env, stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            def read():
                try:
                    chunks.append(process.stdout.read(MAX_RESULT + 1))
                except OSError:
                    pass
            reader = Thread(target=read, daemon=True)
            reader.start()
            reader.join(settings.ingestion_timeout_seconds + 5)
            if reader.is_alive():
                result = {"error_code": "EXTRACTION_TIMEOUT"}
            elif not chunks or len(chunks[0]) > MAX_RESULT:
                result = {"error_code": "EXTRACTOR_RESULT_INVALID"}
            else:
                try:
                    process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    result = {"error_code": "EXTRACTOR_RESOURCE_OR_PROCESS_FAILURE"}
                else:
                    result = decode_result(chunks[0]) if process.returncode == 0 else dict(UNAVAILABLE)
        except (OSError, ValueError, RuntimeError):
            result = dict(UNAVAILABLE)
        finally:
            if process is not None and process.poll() is None:
                process.kill()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    result = {"error_code": "EXTRACTOR_CONTAINER_CLEANUP_FAILED"}
            if process is not None:
                # Name is generated here, never supplied by an uploaded file.
                # Removing a missing (--rm) container returns nonzero; no raw diagnostics escape.
                try:
                    cleanup = subprocess.run(["docker", "--host", "unix://" + settings.ingestion_container_socket,
                        "rm", "--force", name], env=env, stdin=subprocess.DEVNULL,
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10, check=False)
                    if cleanup.returncode not in (0, 1):
                        result = {"error_code": "EXTRACTOR_CONTAINER_CLEANUP_FAILED"}
                except (OSError, subprocess.TimeoutExpired):
                    result = {"error_code": "EXTRACTOR_CONTAINER_CLEANUP_FAILED"}
            if reader is not None:
                reader.join(timeout=2)
                if reader.is_alive():
                    result = {"error_code": "EXTRACTOR_CONTAINER_CLEANUP_FAILED"}
            if process is not None and process.stdout is not None and (reader is None or not reader.is_alive()):
                process.stdout.close()
        return result
