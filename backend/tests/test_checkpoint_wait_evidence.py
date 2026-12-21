"""Read-only timing evidence from synthetic persisted workflows."""
import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest
from sqlalchemy import select

from test_durable import control
from test_durable_waits import clock, submit, wake, detail  # noqa: F401
from nexus.db import DurableStep, Agent
from nexus.evidence_verifier import verify_report, parse_report


def evidence(ctx, run):
    return ctx["client"].get("/v1/agent-runs/" + run["id"] + "/evidence")


@pytest.mark.parametrize("state", ["unstarted", "waiting", "paused", "cancelled", "failed", "completed"])
def test_timing_snapshot_matches_recorded_state_without_dispatch(ctx, clock, monkeypatch, state):
    response, _, _ = submit(ctx, review=False, purchase=False)
    assert response.status_code == 201
    run = response.json()
    if state != "unstarted":
        assert wake(ctx, run)
        run = detail(ctx, run)
    if state in ("paused", "cancelled"):
        response = control(ctx, run, "pause" if state == "paused" else "cancel")
        assert response.status_code == 200
        run = response.json()
    if state == "failed":
        with ctx["db"].begin() as db:
            db.get(Agent, run["agent_id"]).generation += 1
        assert wake(ctx, run)
        run = detail(ctx, run)
        assert run["status"] == "failed"
    if state == "completed":
        clock[0] += 60
        assert wake(ctx, run)
        run = detail(ctx, run)
    before = copy.deepcopy(run)
    def forbidden(*args, **kwargs):
        pytest.fail("Evidence export contacted a business tool")
    monkeypatch.setattr(ctx["connector"], "invoke", forbidden)
    monkeypatch.setattr(ctx["connector"], "lookup", forbidden)
    response = evidence(ctx, run)
    assert response.status_code == 200, response.text
    value = response.json()
    assert response.headers["cache-control"] == "no-store"
    timing = value["payload"]["steps"][0]["wait"]
    assert set(timing) == {"delay_seconds", "started_at_utc", "resume_at_utc", "completed_at_utc"}
    assert timing["delay_seconds"] == 60
    assert (timing["started_at_utc"] is None) == (state == "unstarted")
    assert (timing["resume_at_utc"] is None) == (state == "unstarted")
    assert (timing["completed_at_utc"] is not None) == (state == "completed")
    summary = verify_report(parse_report(json.dumps(value).encode()))
    assert summary["recorded_timed_checkpoint_count"] == 1
    assert summary["authenticated_signature"] is False
    assert summary["recorded_action_count"] == 0
    assert "SUP-DEMO-104" not in response.text and "Validate input" not in response.text
    assert detail(ctx, run) == before
    assert ctx["connector"].count() == 0


@pytest.mark.parametrize("corruption", ["missing_start", "wrong_deadline", "early_completion", "partial_completion"])
def test_inconsistent_timing_records_are_not_exported(ctx, clock, corruption):
    response, _, _ = submit(ctx, review=False, purchase=False)
    run = response.json()
    assert wake(ctx, run)
    with ctx["db"].begin() as db:
        step = db.scalar(select(DurableStep).where(
            DurableStep.run_id == run["id"], DurableStep.position == 0))
        result = dict(step.result)
        if corruption == "missing_start":
            result.pop("wait_started_at")
        elif corruption == "wrong_deadline":
            result["resume_at"] += 1
        elif corruption == "early_completion":
            step.status = "completed"
            result["completed_at"] = result["resume_at"] - 1
        else:
            result["completed_at"] = result["resume_at"]
        step.result = result
    response = evidence(ctx, run)
    assert response.status_code == 409, response.text
    assert response.json()["error"]["code"] == "RUN_EVIDENCE_INCONSISTENT"
    assert ctx["connector"].count() == 0


def test_timed_report_cli_needs_no_database_network_or_environment(ctx, clock, tmp_path):
    response, _, _ = submit(ctx, review=False, purchase=False)
    run = response.json()
    assert wake(ctx, run)
    response = evidence(ctx, run)
    assert response.status_code == 200
    file = tmp_path / "timed report.json"
    file.write_text(json.dumps(response.json()), encoding="utf-8")
    (tmp_path / ".env").write_text("NEXUS_DATABASE_URL=invalid")
    script = Path(__file__).resolve().parents[2] / "scripts" / "verify_supplier_evidence.py"
    runner = "import runpy,socket,sys; socket.socket=lambda *a,**k: (_ for _ in ()).throw(RuntimeError('network forbidden')); sys.modules.update({name:None for name in ('sqlite3','sqlalchemy','nexus.config','nexus.db')}); sys.argv=sys.argv[1:]; runpy.run_path(sys.argv[0],run_name='__main__')"
    result = subprocess.run([sys.executable, "-I", "-S", "-c", runner, str(script), str(file)],
                            cwd=tmp_path, capture_output=True, text=True, encoding="utf-8")
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["recorded_timed_checkpoint_count"] == 1
    assert not result.stderr
