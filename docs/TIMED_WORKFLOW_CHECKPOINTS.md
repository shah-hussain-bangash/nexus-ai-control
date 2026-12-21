# Persisted timed workflow checkpoints

A checkpoint may include an optional strict integer `delay_seconds` from 1 to
3600. The worker records one wall-clock deadline when it first reaches that
checkpoint. The run stays queued at the same cursor until the deadline, without
sleeping inside the worker or calling a business tool.

```json
{
  "kind": "checkpoint",
  "label": "Wait before purchase review",
  "delay_seconds": 60
}
```

Place this step inside an existing `POST /v1/agent-runs` request. The workflow
still begins with a checkpoint and ends with output. Delays on approval, action,
condition or output steps are rejected. This is an API capability; a dedicated
visual delay editor is not added by this increment.

## Execution behavior

- The first visit persists `wait_started_at` and `resume_at` in the existing step
  result and records `agent_run.checkpoint_wait_started`.
- `next_poll` remains a wake-up hint. An early hint cannot complete the checkpoint;
  repeated early polls preserve its deadline and review version.
- Store/app reopening and expired worker-claim recovery preserve the original
  anchor. The worker does not restart the delay on every claim.
- Pause/resume preserves the wall-clock deadline. Time continues while paused;
  resuming after the deadline still requires the normal current-authority checks.
- An operator-reviewed retry after an authorization failure preserves the original wait anchor; current authority must be restored first. Invalid wait metadata remains invalid.
- Cancellation stops the run. Due time does not reactivate a cancelled workflow.
- At or after the deadline, the worker completes the checkpoint and advances one
  step. Subsequent governed actions keep their current grant, policy, destination,
  requester/reviewer and independent purchase-approval requirements.
- Inconsistent persisted wait metadata fails with
  `CHECKPOINT_WAIT_INCONSISTENT`, without a new business call.

The run response exposes `next_checkpoint_at` for a pending timed checkpoint.
After it completes or is cancelled, this field is null. The completed checkpoint
retains its wait timestamps alongside its existing completion metadata.

Immediate/legacy checkpoints omit the new field in serialized definitions,
including an explicit null input. This preserves their original immutable
request fingerprints and replay behavior. A changed delay under the same intent
key is a conflict. No database schema migration or new worker process is needed.

This is a bounded persisted wait using the existing wall-clock scheduler. It is
not a general graph/parallel planner, cron scheduler, hard real-time guarantee,
external cancellation/compensation system or customer acceptance.

## Verification

From the project root:

```sh
python -m unittest discover -s scripts/tests -p test_timed_checkpoints.py -v
```

With backend development dependencies installed, from `backend`:

```sh
python -m pytest tests/test_durable.py tests/test_durable_schedule.py tests/test_durable_waits.py
```

The synthetic cases exercise early hints, restart, pause/resume/cancel, expired
claims, strict bounds, changed state, legacy idempotency, due-time revocation,
and an intermediate wait followed by independent purchase approval. No test
needs to sleep through the requested delay. The focused Windows/Linux workflow
and eight-phase matrix include the new coverage.

Existing unsigned workflow evidence remains generic checkpoint evidence; it does
not add an authenticated scheduling/timing attestation.

[Engine](../backend/nexus/durable.py) ·
[Deadline helper](../backend/nexus/durable_waits.py) ·
[Integration tests](../backend/tests/test_durable_waits.py)
