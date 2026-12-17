# Tool registry revalidation before dispatch

Queued work now rechecks its registered tool in the same worker transaction as
the existing identity, grant, policy, payload and approval checks. The scoped tool
row is locked where supported by the database. The worker requires a validated
tool, supported kind/version, matching workspace/environment and the same
tool/schema/action/resource identity recorded in the request envelope.

Previously, submission checked the tool's current status/version, while the
worker checked the agent, grant, policy, destination, payload and approval. A
registry change after submission was not independently revalidated at dispatch.

A mismatch now sets the action to `blocked` with reason
`DISPATCH_TOOL_CONTRACT_CHANGED` and records the existing `execution.blocked`
audit event. The connector is not called. This applies to both policy-allowed
and independently approved queued actions. Blocking does not retry, migrate or
rewrite the request; operators must investigate and submit a new permitted
intent when appropriate.

The current supported fixed contracts remain version `1.0`, schema `1`, with
supplier/read and purchase/create kinds. Future contract versions require an
explicit implementation update. No tool lifecycle API or schema migration is
introduced. The existing dispatch cutoff still applies: changes after the
worker commits authorization cannot undo an external call already admitted.

## Verification

Pure contract regressions, runnable without a database:

```sh
python -m unittest discover -s scripts/tests -p test_dispatch_contract.py -v
```

Worker/database integration regressions, with backend development requirements
installed, from `backend`:

```sh
python -m pytest tests/test_tool_dispatch_contract.py
```

The integration cases cover changed status, version and kind after independent
approval; changed status for a policy-allowed request; the scoped blocked audit
event; no connector effects; and one successful unchanged request. The main
backend CI suite discovers these cases. Local pure tests do not establish that
the worker integration suite has passed; use results for the exact source
revision under review.

[Pure guard](../backend/nexus/dispatch_contract.py) �
[Worker](../backend/nexus/worker.py) �
[Worker regressions](../backend/tests/test_tool_dispatch_contract.py)
