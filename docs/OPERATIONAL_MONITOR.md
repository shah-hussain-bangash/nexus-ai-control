# Opt-in periodic operational monitor

Operations → Signals contains a **Periodic operational monitor** panel below the
existing manual threshold controls. This adds periodic local database evaluation
when an operator explicitly starts a separate worker. Saving the schedule never
starts a process. No schedule is enabled by default.

## Review and scope

An owner configures a 60–3600 second whole-number interval, a visible reason, and
whether periodic checking is enabled. Enabling requires at least one enabled
alert threshold. The configuration pins the exact current alert-policy ID and
version. Editing thresholds immediately makes monitor state blocked; sampling
resumes only after an owner reviews/saves a new monitor revision for the current
thresholds. A configuring owner must remain active, retain owner permission and
belong to an active selected environment. Revocation prevents further sampling.

The worker receives one explicit workspace and environment. Every transaction
binds that context and serializes with policy changes through the workspace
mutex. Concurrent worker passes cannot create duplicate state or resample before
the due time. No automatic discovery of workspaces, switching to another
environment or fallback to staging is performed.

A due pass reads the same eight fixed database signals used by manual checks:
oldest queued action age, unknown action/inference counts, overdue inference and
expired ingestion/index/agent processing leases and queued durable runs with due
polling hints. A due polling hint does not authorize checkpoint advancement. One database statement takes
the signal snapshot. It never reads prompts, answers, source contents, provider
credentials or private record identifiers into its result.

## Operator commands

From the backend directory, with the intended application's existing environment
and database configuration:

```text
python -m nexus.operational_monitor_worker --workspace northstar --environment staging --once
python -m nexus.operational_monitor_worker --workspace northstar --environment staging --run
```

Both explicit scope arguments and one execution mode are required. `--once`
performs one due check; it does not bypass the configured interval or enable a
disabled schedule. `--run` checks for due work every five seconds until stopped
with Ctrl+C. Restarting uses the persisted next-due time. A new monitor revision
is due immediately. Failed transactions roll back; the CLI reports a fixed
unavailable status without raw database errors and retries only in explicit run
mode. The worker refuses a database schema that differs from the source's current
schema before writing monitor state. This command does not migrate, seed, enable
or supervise the application.

These commands are documented for later operator use. Development verification
uses disposable databases and deterministic single passes; no persistent worker
or actual-app schedule is started by this source increment.

## Stored state and dashboard meaning

There is one mutable latest observation per workspace/environment, including
check time, next-due time, monitor and alert policy versions, evaluated coarse
signals and up to 20 recent status transitions. Repeated unchanged checks update
the latest state without appending transitions. The oldest transition rolls out
after 20. Manual alert-check receipts and their history are untouched. No
per-poll audit event or unbounded automatic sample history is added.

Dashboard states include disabled, awaiting worker, blocked, stale, clear and
firing. A sample is recent only when it matches the current monitor revision,
has no current authorization/threshold block, contains an actual sample and is
no older than the larger of 120 seconds or twice its interval. Future timestamps
are not considered fresh. The assessment occurs when the panel reloads; it is
not a browser liveness timer. Prior samples are explicitly historical after
disabling, configuration changes or staleness. Wall-clock jumps can postpone a
due check; process scheduling and clock synchronization require operator care.

A recent observation proves only that this database check was persisted. It
does not prove every worker is running, every service is healthy, notifications
were delivered or service objectives were met. A blocked worker pass never
performs the signal evaluation or repairs the condition.

## APIs and versioned controls

- `GET /v1/operational-monitor`: saved configuration, current alert-policy
  version, latest worker state and freshness. Read-only; no sample is triggered.
- `PUT /v1/operational-monitor`: owner only, CSRF and 16–100 character intent
  key, `expected_version`, `expected_alert_policy_version`, `enabled`,
  `interval_seconds` and `note`.
- `GET /v1/operational-monitor/history`: paginated configuration receipts,
  default 20, maximum 50.
- `POST /v1/operational-monitor/recover`: own original receipt by key, with
  CSRF. Replay/recovery never reactivates a superseded configuration, starts a
  worker or resamples signals.

Authenticated environment members can read the same coarse state and policy
history. Keys/fingerprints are excluded. Configuration history is bounded to 200
revisions; the final slot is reserved for disabling. No existing configuration
receipt is deleted. Monitor records are excluded from generic workbench results.
Existing schema 12 storage is reused; no migration, dependency or new startup
environment setting is required.

External logs/metrics/traces, notification transport/delivery, automated
remediation, process supervision, service-objective acceptance, merges and
deployment remain outside this increment.

## Focused disposable verification

```text
python -m pytest tests/test_operational_monitor.py tests/test_operational_alerts.py tests/test_runtime_operations.py tests/test_runtime_context.py -q
```

Checks cover default-disabled reads, fixed interval boundaries, stale status,
threshold pinning, revocation, disabled historical state, owner/CSRF boundaries,
strict input validation, own idempotent recovery, organization/environment
isolation, bounded transitions, concurrent passes and final-slot disabling.

Explicit delivery of saved manual firing checks is documented in
[Alert webhook delivery](ALERT_WEBHOOK_DELIVERY.md). Periodic observations queue
notifications only under a separately owner-reviewed
[automatic route](AUTOMATIC_ALERT_ROUTING.md). The monitor process never sends
HTTP notifications itself.

For missing or inactive environments, the monitor now skips its pass and leaves
existing observations unchanged. It does not queue, sample, resume a runtime or
write a fresh blocked-state heartbeat there. See
[Environment lifecycle guards](ENVIRONMENT_BACKGROUND_WORK_GUARDS.md).
