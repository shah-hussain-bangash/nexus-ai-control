"""Real Linux Docker boundary checks, only on an explicitly selected disposable runner."""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest
from nexus.container_extraction import command, run_container
from nexus.ingestion import run_ingestion_once
from test_ingestion import create, detail, publish, payload, docx, make_pdf

IMAGE = os.environ.get("NEXUS_TEST_EXTRACTOR_IMAGE", "")
pytestmark = pytest.mark.skipif(sys.platform != "linux" or not IMAGE,
    reason="Explicit local Linux parser image required")


@pytest.mark.parametrize("filename,data", [
    ("source.txt", b"NEXUS synthetic procurement evidence"),
    ("source.docx", docx("NEXUS synthetic procurement evidence")),
    ("source.pdf", make_pdf("NEXUS synthetic procurement evidence")),
])
def test_real_container_extracts_without_automatic_publication(ctx, filename, data):
    settings = ctx["settings"]
    settings.ingestion_extraction_backend = "container"
    settings.ingestion_container_image = IMAGE
    record = create(ctx, payload(data=data, filename=filename))
    assert run_ingestion_once(ctx["db"], settings)
    parsed = detail(ctx, record["id"])
    assert parsed["status"] == "awaiting_review", parsed
    assert "NEXUS" in parsed["extracted_text"]
    assert ctx["client"].get("/v1/documents").json()["items"] == []
    assert publish(ctx, parsed).status_code == 200
    assert not subprocess.check_output(["docker", "ps", "-aq", "--filter", "name=nexus-extract-"], text=True).strip()


def test_actual_user_network_mount_and_cgroup_boundaries(ctx, tmp_path, monkeypatch):
    settings = ctx["settings"]
    settings.ingestion_extraction_backend = "container"
    settings.ingestion_container_image = IMAGE
    source, config = tmp_path / "source", tmp_path / "config"
    source.write_text("synthetic source")
    config.write_text("{}")
    source.chmod(0o444)
    config.chmod(0o444)
    argv = command(settings, source, config, "nexus-extract-boundary-test")
    probe = """
import json,os,pathlib
def blocked(path):
    try:
        pathlib.Path(path).write_text('must fail')
        return False
    except OSError:
        return True
status=pathlib.Path('/proc/self/status').read_text()
print(json.dumps({'uid':os.geteuid(),'interfaces':sorted(os.listdir('/sys/class/net')),
 'input_readonly':blocked('/input/source.bin'),'root_readonly':blocked('/opt/extractor/probe'),
 'no_app':not pathlib.Path('/app/backend').exists(),
 'no_secrets':not any(key.startswith(('NEXUS_','AWS_')) for key in os.environ),
 'no_new_privs':'NoNewPrivs:\\t1' in status,
 'no_caps':'CapEff:\\t0000000000000000' in status,
 'memory':pathlib.Path('/sys/fs/cgroup/memory.max').read_text().strip(),
 'pids':pathlib.Path('/sys/fs/cgroup/pids.max').read_text().strip(),
 'cpu':pathlib.Path('/sys/fs/cgroup/cpu.max').read_text().strip()}))
"""
    monkeypatch.setenv("NEXUS_SECRET", "synthetic-not-forwarded")
    result = subprocess.run([*argv[:-1], "--entrypoint", "python", argv[-1], "-c", probe],
                            capture_output=True, text=True, timeout=20, check=True)
    state = json.loads(result.stdout)
    assert state["uid"] == 65532 and state["interfaces"] == ["lo"]
    assert all(state[key] for key in ("input_readonly", "root_readonly", "no_app", "no_secrets", "no_new_privs", "no_caps"))
    assert state["memory"] == "1073741824" and state["pids"] == "32"
    quota, period = map(int, state["cpu"].split())
    assert quota == period


def test_wall_timeout_removes_a_stalled_container(ctx, tmp_path):
    dockerfile = tmp_path / "Dockerfile"
    dockerfile.write_text('FROM nexus-extractor-ci\nENTRYPOINT ["python","-c","import time; time.sleep(120)"]\n')
    subprocess.run(["docker", "build", "--quiet", "--tag", "nexus-extractor-stalled-ci", str(tmp_path)],
                   check=True, capture_output=True, timeout=90)
    image = subprocess.check_output(["docker", "image", "inspect", "--format={{.Id}}",
                                    "nexus-extractor-stalled-ci"], text=True).strip()
    settings = ctx["settings"]
    settings.ingestion_extraction_backend = "container"
    settings.ingestion_container_image = image
    settings.ingestion_timeout_seconds = 5
    job = type("Job", (), {"format":"txt", "language":"English", "extraction_mode":"auto"})()
    assert run_container(b"Synthetic bounded input", job, settings) == {"error_code": "EXTRACTION_TIMEOUT"}
    assert not subprocess.check_output(["docker", "ps", "-aq", "--filter", "name=nexus-extract-"], text=True).strip()


@pytest.mark.parametrize("accepted", [True, False])
def test_real_container_preserves_docx_table_review_protocol(ctx, accepted):
    from test_docx_tables import document, quote, table
    settings = ctx["settings"]
    settings.ingestion_extraction_backend = "container"
    settings.ingestion_container_image = IMAGE
    body = quote() if accepted else table([["a", "b"], ["c"]])
    record = create(ctx, payload(data=document(body), filename="quotation.docx", language="Bilingual"))
    assert run_ingestion_once(ctx["db"], settings)
    parsed = detail(ctx, record["id"])
    assert ctx["client"].get("/v1/documents").json()["items"] == []
    if accepted:
        assert parsed["status"] == "awaiting_review", parsed
        assert parsed["extraction"]["docx_tables"] == 1
        assert parsed["extraction"]["docx_rows"] == 3
        assert 'Table 1 Row 2: ["مضخة docxquoteneedle","001","125.00"]' in parsed["extracted_text"]
        assert publish(ctx, parsed).status_code == 200
    else:
        assert parsed["status"] == "failed" and parsed["error_code"] == "DOCX_UNSUPPORTED_TABLE"
        assert "extracted_text" not in parsed
        assert publish(ctx, parsed).status_code == 409
    assert not subprocess.check_output(["docker", "ps", "-aq", "--filter", "name=nexus-extract-"], text=True).strip()
