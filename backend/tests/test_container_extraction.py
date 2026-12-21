"""Parser-container launch protocol and fail-closed intake; no daemon needed here."""
import io
from pathlib import Path
from types import SimpleNamespace

import pytest
from nexus import container_extraction as container
from nexus.config import Settings
from nexus.ingestion import run_ingestion_once
from test_ingestion import create, detail, publish


def settings(**changes):
    return Settings(ingestion_extraction_backend="container",
                    ingestion_container_image="sha256:" + "a" * 64, **changes)


def job():
    return SimpleNamespace(format="txt", language="English", extraction_mode="auto")


@pytest.mark.parametrize("image", ["latest", "registry.invalid/image:tag", "sha256:short", "sha256:" + "A" * 64])
def test_container_requires_an_installed_content_addressed_image(image):
    value = settings()
    value.ingestion_container_image = image
    with pytest.raises(RuntimeError):
        container.validate_container(value)


@pytest.mark.parametrize("socket", ["tcp://daemon:2375", "relative.sock", "/tmp/a,b", "/tmp/private\nsocket"])
def test_remote_or_ambiguous_daemon_routes_are_rejected(socket):
    value = settings(ingestion_container_socket=socket)
    with pytest.raises(RuntimeError):
        container.validate_container(value)


def test_launch_contract_does_not_mount_the_app_or_allow_runtime_pulls(tmp_path):
    argv = container.command(settings(), tmp_path / "source.bin", tmp_path / "config.json", "nexus-extract-test")
    assert argv[argv.index("--network") + 1] == "none"
    assert "--read-only" in argv and argv[argv.index("--pull") + 1] == "never"
    assert argv[argv.index("--user") + 1] == "65532:65532"
    assert argv[argv.index("--memory") + 1] == argv[argv.index("--memory-swap") + 1] == "1g"
    assert argv[argv.index("--pids-limit") + 1] == "32"
    mounts = [argv[index + 1] for index, value in enumerate(argv) if value == "--mount"]
    assert len(mounts) == 2 and all(value.endswith(",readonly") for value in mounts)
    assert all("target=/input/" in value for value in mounts)
    assert not any(value in argv for value in ("--privileged", "--volume", "--device", "--publish"))
    assert argv[-1] == settings().ingestion_container_image
    with pytest.raises(ValueError):
        container.command(settings(), tmp_path / "ambiguous,file", tmp_path / "config.json", "nexus-extract-test")


@pytest.mark.parametrize("raw", [b"", b"x" * (container.MAX_RESULT + 1), b"not json", b"\xff",
    b'{"text":"a","text":"b"}', b'{"value":NaN}'])
def test_invalid_or_oversized_process_protocol_is_rejected(raw):
    assert container.decode_result(raw) == {"error_code": "EXTRACTOR_RESULT_INVALID"}


class Process:
    def __init__(self, raw=b'{"text":"Synthetic extraction","info":{}}', code=0):
        self.stdout = io.BytesIO(raw)
        self.returncode = code
        self.killed = False

    def poll(self):
        return self.returncode

    def wait(self, timeout=None):
        return self.returncode

    def kill(self):
        self.killed = True
        self.returncode = -9


def fake_runtime(monkeypatch, process, cleanup=0):
    calls = []
    monkeypatch.setattr(container, "sys", SimpleNamespace(platform="linux"))
    def start(argv, **kwargs):
        calls.append((argv, kwargs))
        return process
    monkeypatch.setattr(container.subprocess, "Popen", start)
    monkeypatch.setattr(container.subprocess, "run", lambda *args, **kwargs: SimpleNamespace(returncode=cleanup))
    return calls


def test_result_is_bounded_and_application_credentials_are_not_forwarded(monkeypatch):
    process = Process()
    calls = fake_runtime(monkeypatch, process)
    monkeypatch.setenv("NEXUS_SECRET", "PRIVATE-APP-SECRET")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "PRIVATE-CLOUD-SECRET")
    monkeypatch.setenv("HTTP_PROXY", "http://private.invalid")
    value = container.run_container(b"source", job(), settings())
    assert value["text"] == "Synthetic extraction"
    env = calls[0][1]["env"]
    assert not any(key.startswith(("NEXUS_", "AWS_")) for key in env)
    assert "HTTP_PROXY" not in env and "DOCKER_HOST" not in env
    assert env["HOME"] == env["DOCKER_CONFIG"]
    assert process.stdout.closed


@pytest.mark.parametrize("code", [1, 125, 137])
def test_container_exit_failure_never_falls_back_to_local_parsing(monkeypatch, code):
    fake_runtime(monkeypatch, Process(code=code))
    assert container.run_container(b"source", job(), settings()) == container.UNAVAILABLE


def test_cleanup_failure_discards_an_otherwise_successful_result(monkeypatch):
    fake_runtime(monkeypatch, Process(), cleanup=125)
    assert container.run_container(b"source", job(), settings()) == {"error_code": "EXTRACTOR_CONTAINER_CLEANUP_FAILED"}


def test_unsupported_host_does_not_invoke_a_runtime(monkeypatch):
    monkeypatch.setattr(container, "sys", SimpleNamespace(platform="win32"))
    monkeypatch.setattr(container.subprocess, "Popen", lambda *a, **k: pytest.fail("Unexpected runtime"))
    assert container.run_container(b"source", job(), settings()) == container.UNAVAILABLE


def test_opt_in_container_failure_stays_unpublished_and_is_a_fixed_error(ctx, monkeypatch):
    ctx["settings"].ingestion_extraction_backend = "container"
    ctx["settings"].ingestion_container_image = "sha256:" + "a" * 64
    monkeypatch.setattr(container, "run_container", lambda *args: dict(container.UNAVAILABLE))
    record = create(ctx)
    assert run_ingestion_once(ctx["db"], ctx["settings"])
    result = detail(ctx, record["id"])
    assert result["status"] == "failed" and result["error_code"] == "EXTRACTOR_CONTAINER_UNAVAILABLE"
    assert publish(ctx, result).status_code == 409
    capability = ctx["client"].get("/v1/ingestion-capabilities").json()
    assert capability["extraction_backend"] == "container" and capability["container_image_configured"]
    assert ctx["client"].get("/v1/documents").json()["items"] == []
