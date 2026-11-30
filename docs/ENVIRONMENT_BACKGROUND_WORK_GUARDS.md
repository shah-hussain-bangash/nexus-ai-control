# Environment lifecycle checks for background work

The environment inventory and pause/resume/retire controls now include the newer
retrieval and notification work records. This closes a reproduced gap where an
environment could be paused while a durable index job was still queued.

## Inventory and blocking work

The existing dashboard automatically displays three additional unfinished-work
counts returned by the environment inventory:

- **Retrieval operations:** direct hybrid search and stored-index builds.
  Completed, failed and interrupted receipts are terminal. Interrupted direct
  receipts are fenced and nonresumable; late completion cannot publish into them.
- **Neural index jobs:** queued, processing, paused, interrupted and unrecognized
  states block lifecycle changes. Completed, failed and cancelled jobs do not.
  Durable interrupted jobs remain resumable, unlike interrupted direct receipts.
- **Alert notifications:** queued, pending, unknown and unrecognized states block
  lifecycle changes. Accepted and cancelled intents do not. Owner-reported
  receipt/nonreceipt does not settle transport or bypass this check.

Collection records are metadata; their runnable child index jobs are counted
separately. Active policies, objective samples and review receipts are metadata,
not background execution, and do not block an otherwise idle environment.
Existing action, durable-run, intake and inference counts are retained. Missing
or unrecognized statuses in tracked work classes fail closed.

Intake now recognizes the actual successful `indexed` state as terminal, while
retaining compatibility with historical `published` records. These completed
jobs no longer make an otherwise idle environment appear busy. No job, source,
vector, notification, policy, session or audit history is deleted by the review.

## Scope and ordering

Inventory uses explicit workspace/target-environment database predicates. The
initiating owner's selected runtime context is not retargeted. Other workspaces
and environments do not contaminate the counts. Pause/retire still rechecks work
and selected sessions under the existing shared workspace admission lock;
stale environment/session reviews, wrong roles and missing CSRF remain rejected.

A deterministic concurrency check holds a mocked notification transport open
after its durable pending intent is committed. Pause is rejected while that
attempt is in flight. Queued work cannot disappear from the lifecycle review
merely because a delivery worker changes it to pending.

The controls remain local-mode, assigned-owner operations initiated from staging
for another environment. Staging cannot be paused. Retirement remains permanent,
retains records and reserves its key. This change does not force-cancel jobs,
settle unknown outcomes or bypass unfinished work in a previously inactive
environment. Such legacy/inconsistent work requires separate investigation and
reviewed resolution before further lifecycle changes.

## Monitor and dispatcher fences

After acquiring the same workspace lock, the periodic monitor and alert delivery
dispatcher verify that their explicitly selected environment exists, is active
and is supported in the current operating mode. Otherwise they return
`environment_unavailable`, without sampling, queueing, claiming, cancelling,
settling or rewriting existing work records. No receiver is contacted. Missing
environment keys are no longer reported merely as disabled/idle work.

In particular, repeated worker passes do not keep rewriting monitor state or
cancel queued notifications in suspended, retired, archived or preparation
namespaces. An explicitly reviewed later lifecycle change is required before
normal active-environment work can proceed. No runtime is resumed by a worker.

These are database/application fences, not operating-system process termination
or service supervision. Already running read-only computation and external
receiver processing are outside those guarantees. Other workers retain their
existing authorization and completion fencing. No new worker, default schedule,
schema, dependency or environment setting is introduced.

## Development verification

```text
python -m pytest tests/test_environment_background_guards.py tests/test_environment_runtime.py tests/test_local_switching.py tests/test_operational_monitor.py tests/test_alert_routing.py -q
```

The regression first demonstrated HTTP 200 for pause with a queued index job;
after the fix it requires HTTP 409 `ENVIRONMENT_BUSY`. Checks cover resumable and
future states, terminal/history exclusions, retained indexed intake, target scope,
retirement rechecks, unchanged inactive-worker records and the in-flight mock
notification scenario. All databases and HTTP transports are disposable. No
actual environment was paused, retired, resumed or sent a notification.

General runtime promotion, real deployment process supervision, acceptance,
merging and deployment remain separate work.
