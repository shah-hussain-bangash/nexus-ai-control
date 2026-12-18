# Worker completion claims and late results

The action worker now captures the persisted attempt number and lease deadline
when authorization commits. On completion it rereads the scoped action and
requires the same executing status, attempt and lease before writing a result.
The final update also checks that identity atomically, so a changed claim cannot
be overwritten between the read and write.

Previously, the completion path wrote its result by action ID after returning
from the connector. A late return could overwrite an action already moved to an
unknown or reconciled state while the call was in flight.

| Completion condition | Result |
| --- | --- |
| Same executing claim, before deadline | Existing result validation and status recording apply. |
| Same claim, at or after deadline | Preserve uncertainty as `outcome_unknown`, reason `EXECUTION_COMPLETION_AFTER_LEASE`, and record `execution.completion_expired`. Do not publish the late result as verified or failed. |
| Changed status, attempt or lease | Preserve the newer action/result fields and record `execution.completion_ignored`. |
| Scoped action no longer exists | Do not recreate it or publish a completion. |

Expired-lease recovery also uses a conditional status/attempt/lease update before
recording its existing recovery audit event. It does not overwrite a record
whose claim changed after the recovery scan. Expiry includes the exact deadline.

The worker never retries a purchase as a consequence of these checks. Use the
existing authoritative reconciliation workflow for unknown effects. This does
not cancel an in-flight remote call, reverse a purchase or establish exactly-once
execution at a customer system. The dispatch authorization cutoff is unchanged.
No database schema migration or new API is required.

## Verification

From the repository root:

```sh
python -m unittest discover -s scripts/tests -p test_execution_completion.py -v
```

With backend development requirements installed, from `backend`:

```sh
python -m pytest tests/test_execution_completion.py tests/test_control_plane.py::test_worker_crash_lease_is_not_replayed
```

Four pure checks cover current, expired, changed and absent claims. Nine
worker/database cases cover newer status/attempt/lease preservation, late success
and failure handling, no replay and current successful completion. The focused
Windows/Linux workflow also runs the existing tool/reviewer and crash-recovery
regressions. These synthetic results do not close customer or deployment acceptance.

[Worker](../backend/nexus/worker.py) �
[Claim classifier](../backend/nexus/execution_completion.py) �
[Worker regressions](../backend/tests/test_execution_completion.py)
