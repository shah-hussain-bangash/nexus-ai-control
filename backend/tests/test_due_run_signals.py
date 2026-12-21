"""Due queued polling hints, not authorization or a worker heartbeat."""
from conftest import auth
from test_durable import control
from test_durable_waits import clock, submit, wake, detail  # noqa: F401
from test_operational_alerts import save, sample, rule
from test_operational_metrics import samples
from test_collector_metrics import configure, scrape
from nexus.db import DurableRun
from nexus import operational_alerts
from nexus.operational_metrics import METRICS

METRIC = "due_queued_agent_run_count"


def row(ctx, key, status="queued", next_poll=1000, org="northstar", env="staging"):
    with ctx["db"].begin() as db:
        item = DurableRun(org_id=org, env=env, author_id="synthetic", agent_id="synthetic",
                          generation=1, name="PRIVATE-RUN-" + key, definition={},
                          payload_hash="synthetic", idem_key=key, request_digest="synthetic",
                          status=status, next_poll=next_poll, lease_until=2000)
        db.add(item)
        db.flush()
        return item.id


def reading(ctx):
    auth(ctx)
    response = ctx["client"].get("/v1/operational-alerts")
    assert response.status_code == 200, response.text
    return response.json()["live"]


def test_due_cutoff_statuses_and_scopes_match_the_fixed_metrics_export(ctx, monkeypatch):
    monkeypatch.setattr(operational_alerts, "now", lambda: 1000)
    row(ctx, "past", next_poll=999)
    row(ctx, "boundary")
    row(ctx, "future", next_poll=1001)
    for status in ("paused", "processing", "waiting_action", "waiting_review", "cancelled", "succeeded", "failed"):
        row(ctx, status, status=status, next_poll=0)
    row(ctx, "other-workspace", org="other")
    row(ctx, "other-environment", env="development")
    assert reading(ctx)["values"][METRIC] == 2
    response = ctx["client"].get("/v1/operational-metrics/preview")
    assert response.status_code == 200
    value = response.json()
    assert value["metric_families"] == 9
    assert samples(value["content"])[("nexus_" + METRIC, "staging")] == 2
    assert "PRIVATE" not in response.text and "other-workspace" not in response.text
    assert ctx["connector"].count() == 0


def test_timed_wait_and_early_hint_keep_the_actual_checkpoint_boundary(ctx, clock, monkeypatch):
    monkeypatch.setattr(operational_alerts, "now", lambda: clock[0])
    response, _, _ = submit(ctx, review=False, purchase=False)
    run = response.json()
    assert reading(ctx)["values"][METRIC] == 1
    assert wake(ctx, run)
    waiting = detail(ctx, run)
    assert reading(ctx)["values"][METRIC] == 0
    with ctx["db"].begin() as db:
        db.get(DurableRun, run["id"]).next_poll = 0
    assert reading(ctx)["values"][METRIC] == 1
    assert wake(ctx, run)
    assert detail(ctx, run)["cursor"] == 0
    assert detail(ctx, run)["next_checkpoint_at"] == waiting["next_checkpoint_at"]
    assert reading(ctx)["values"][METRIC] == 0
    paused = control(ctx, detail(ctx, run), "pause")
    assert paused.status_code == 200
    clock[0] += 120
    assert reading(ctx)["values"][METRIC] == 0
    resumed = control(ctx, paused.json(), "resume")
    assert resumed.status_code == 200
    assert reading(ctx)["values"][METRIC] == 0
    clock[0] += 1  # Resume preserves the scheduler\'s one-second polling backoff.
    assert reading(ctx)["values"][METRIC] == 1
    assert control(ctx, resumed.json(), "cancel").status_code == 200
    assert reading(ctx)["values"][METRIC] == 0
    assert ctx["connector"].count() == 0


def test_eight_rule_policy_and_due_sample_keep_prior_receipts_immutable(ctx, monkeypatch):
    monkeypatch.setattr(operational_alerts, "now", lambda: 1000)
    identifier = row(ctx, "due-for-alert")
    response = save(ctx, [rule(metric=name) for name, _ in METRICS])
    assert response.status_code == 201, response.text
    assert len(response.json()["rules"]) == 8
    response = sample(ctx)
    assert response.status_code == 201
    stored = response.json()
    assert stored["status"] == "firing"
    assert next(item for item in stored["rules"] if item["metric"] == METRIC)["value"] == 1
    with ctx["db"].begin() as db:
        db.get(DurableRun, identifier).next_poll = 1001
    assert reading(ctx)["status"] == "clear"
    assert sample(ctx).json() == stored
    assert ctx["connector"].count() == 0


def test_fixed_scope_collector_includes_due_gauge_without_private_run_data(ctx, monkeypatch):
    monkeypatch.setattr(operational_alerts, "now", lambda: 1000)
    row(ctx, "collector-due")
    row(ctx, "collector-other", org="other")
    configure(ctx)
    response = scrape(ctx)
    assert response.status_code == 200, response.text
    assert samples(response.text)[("nexus_" + METRIC, "staging")] == 1
    assert len(samples(response.text)) == 9
    assert "PRIVATE" not in response.text and "collector-other" not in response.text
    assert ctx["connector"].count() == 0
