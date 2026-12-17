# Runnable procurement recovery demonstration

This demonstration exercises the real HTTP Business v1 adapter against the
persistent synthetic reference gateway through in-process transports. It
simulates loss of the response after a purchase commits, then closes the first
gateway, reopens its SQLite store and reconciles the original operation without
submitting another purchase.

## Run

With the project's backend requirements installed, run from the repository root:

```sh
python scripts/run_procurement_recovery_demo.py
```

The command prints one JSON summary. Exit 0 means every demonstration check
passed; exit 1 means it could not complete. There is no saved report unless the
operator explicitly captures stdout. No server is started and no network
listener or customer endpoint is used. The HTTPS-shaped URL belongs to an
in-process mock transport and does not test TLS.

## What happens

1. Create a fresh temporary reference store and a random synthetic credential.
   The command uses a fresh credential variable and does not load operator settings.
2. Submit a synthetic purchase using the HTTP adapter. The reference gateway
   commits the purchase and receipt in its transaction; the transport then raises
   a simulated read timeout before returning the response to the adapter.
3. Require an uncertain outcome, exactly one purchase POST and exactly one stored
   purchase. The adapter performs no automatic retry.
4. Close the first gateway and explicitly reopen the same reference store.
5. Look up the original operation, verify its scope through the adapter and check
   the returned effect against the immutable requested arguments and expected state.
6. Look up a missing operation and require an inconclusive result with no effect.
7. Remove the temporary database directory and credential variable; restore the
   prior logger state before returning the summary.

| Successful summary field | Expected result |
| --- | --- |
| `purchase_post_count` | 1 |
| `receipt_lookup_count` | 2, including the missing-operation lookup |
| `synthetic_purchase_count` | 1 |
| `receipt_survived_reopen` | true |
| `immutable_result_verified` | true |
| `temporary_workspace_removed` | true |
| `customer_acceptance` / `production_ready` | false / false |

The summary excludes tokens, tenant identifiers, business amounts, request
payloads and local file paths. Failures return a fixed error category.

This demonstrates connector-level recovery using existing implementation. It
does not implement a new retry engine or prove independent approval, worker
restart, customer-system behavior or production readiness. The
[reference gateway integration tests](../backend/tests/test_business_reference.py)
cover the separate control-plane approval/worker path; the
[external sandbox plan](acceptance/EXTERNAL_SANDBOX_VERIFICATION.md) remains open.

## Regression checks

```sh
python -m unittest discover -s scripts/tests -p test_procurement_recovery_demo.py -v
```

Five synthetic tests cover recovery without replay, failure cleanup, absent
effects/receipts and JSON output. They block real HTTP transport. The existing
Windows/Linux CI scripts-test steps discover this suite automatically.

[Demo source](../scripts/run_procurement_recovery_demo.py) �
[Test source](../scripts/tests/test_procurement_recovery_demo.py) �
[Gateway contract and boundaries](PHASE1_BUSINESS_REFERENCE.md)
