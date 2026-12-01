# Owner-reviewed automatic monitor alert routing

Operations → Signals includes **Automatic monitor alert routing**, alongside
the monitor and explicit webhook delivery controls. It is disabled by default.
No route, monitor schedule, server receiver or process is enabled by this source
increment. All development requests use disposable databases and HTTP mocks.

## Separate approvals and processes

An owner must enable the existing monitor and scoped delivery policy first.
The route pins their exact record IDs, versions and receiver binding. Enabling
or changing the route requires a current route version, both current dependency
versions, CSRF, an idempotency key and a visible reason. Changing thresholds
requires reviewing the monitor again, followed by a route review for that new
monitor revision. The route, monitor and delivery configuring owners must remain
active owners assigned to the active environment.

Saving the route starts neither process. The monitor process reads signals and
may queue an immutable event. A separate delivery process claims one queued
event per pass, rechecks authorization/configuration/observations, commits its
pending state, and then performs one signed HTTPS attempt. Merely refreshing the
dashboard, recovering a receipt, recording a manual check or importing the app
does not queue or send an automatic notification.

Operator commands, from the backend directory with the intended existing
application environment and database configuration:

```text
python -m nexus.operational_monitor_worker --workspace northstar --environment staging --run
python -m nexus.alert_delivery_worker --workspace northstar --environment staging --once
python -m nexus.alert_delivery_worker --workspace northstar --environment staging --run
```

The dispatcher requires explicit workspace/environment and exactly one mode.
`--once` processes at most one queued event; `--run` checks every five seconds.
Ctrl+C stops it. It does not enable policies, migrate, seed or supervise the app.
Database schema must match the source's current schema. These commands are for
later operator use; no persistent process or real application schedule is started
as part of development verification.

An unavailable pass reports `attempted: null`, since a failure may happen before
or after transport. Inspect persisted intents before assuming that nothing was
sent. Raw exception details are not printed by the worker loop.

## Firing episodes and bounded queue

The first eligible firing observation creates one event. Repeated observations
while the overall monitor remains firing reuse that episode and do not enqueue
another event. Changing a value or adding a firing metric within the same ongoing
episode does not escalate or resend. There are no reminders or per-metric routes.
A clear/blocked observation followed by a later firing observation can start a
new episode. A new explicit route review can also queue an already-firing
condition at the next scheduled monitor observation; the dashboard explains this
before saving.

The event keeps its original coarse firing metrics, sampling time, policy
versions, scope and generated event ID. Later counts never rewrite it. It uses
the existing `nexus-alert-v1` signature, destination and acknowledgement contract;
see [Webhook delivery](ALERT_WEBHOOK_DELIVERY.md). No prompt, answer, excerpt,
private call/action identifier, user identifier, review note or credential is sent.

Automatic and manual notifications share a lifetime bound of 200 retained
intents per environment. At capacity, monitoring still records its readings but
reports routing blocked; no old intent is deleted. Route policy history is
bounded to 200 revisions, with the final slot reserved for disabling. Queueing
and dispatch audits are event-based; unchanged polls do not append audit events.

## Rechecks and outcomes

For missing or inactive environments, the dispatcher leaves queued records
unchanged and skips the pass entirely; see
[Environment lifecycle guards](ENVIRONMENT_BACKGROUND_WORK_GUARDS.md). The
cancellation checks below apply while the environment is active.

Before HTTP transport, the dispatcher cancels unclaimed work when the route,
monitor or delivery policy changed/disabled; a configuring owner lost access;
the receiver changed/unavailable; the latest monitor observation is not firing,
belongs to a different episode, or is stale; or the signing input is unavailable.
Events expire after 15 minutes. Monitor freshness also applies: the larger of
120 seconds or twice its configured interval. Future check timestamps are not
accepted. An old episode cannot send after clear/refire even if the latest
overall status is firing again.

Cancellation occurs without transport and is terminal. Repairing a dependency
does not revive that cancelled event. A later eligible episode or explicit new
owner review can create a distinct event. Disabling blocks later claims; an
attempt already admitted may finish. Its destination and signing key are pinned
at admission.

Concurrent dispatchers serialize claims under the workspace mutex. Once claimed,
an intent is pending and cannot be claimed again. Missing/invalid/late responses
become unknown, with no retry. A process interruption can leave pending state;
restarting will not replay it. Investigation and outcome reconciliation remain
operator work. Automatic routing does not promise guaranteed delivery, exactly
once receiver effects, human notification or service objectives.

Owners can record their findings using the separate
[uncertain-outcome review](NOTIFICATION_OUTCOME_REVIEWS.md) panel. Such reports
do not settle transport, revive events, retry sends or verify receiver claims.

## Dashboard and APIs

The dashboard shows enabled/blocked state, reviewed/current dependency versions,
the last saved routing observation and recent route receipts. Queued, cancelled,
pending, unknown and accepted events appear in the shared delivery history.
Routing state is separate from receiver acknowledgement and is not proof of
worker liveness or overall system health.

- `GET /v1/alert-routing`: current route, dependencies and last routing state.
- `PUT /v1/alert-routing`: owner review with exact expected revisions and reason.
- `GET /v1/alert-routing/history`: paginated revisions, default 20/max 50.
- `POST /v1/alert-routing/recover`: own original receipt by key, with CSRF;
  never reactivates an old route, queues a new episode or starts a worker.

Authenticated environment members can read these coarse records. Only owners
configure routing. Keys/fingerprints are omitted. Existing schema 12 storage is
reused and route receipts are excluded from generic workbench results. No schema
migration, dependency, default external effect or automatic process start is added.

Focused disposable verification:

```text
python -m pytest tests/test_alert_routing.py tests/test_alert_notifications.py tests/test_operational_monitor.py tests/test_operational_alerts.py tests/test_runtime_context.py -q
```

Real receiver acceptance, delivery investigation, process supervision, external
telemetry, service-objective acceptance, merging and deployment remain separate.
