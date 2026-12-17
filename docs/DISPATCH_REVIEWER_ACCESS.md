# Reviewer access revalidation before dispatch

Approval-required queued work now requires the recorded independent reviewer to
remain active, hold the `approve` permission and have access to the action's
workspace/environment at the worker's dispatch cutoff. The worker also checks
that the approval still binds the same action, requester, policy version and
payload fingerprint.

Previously, dispatch revalidated approval status, expiry and payload alongside
the requester's authority, but did not independently recheck reviewer access.
The new conservative rule makes pre-dispatch reviewer revocation effective for
queued work that has already been approved.

If these reviewer checks fail, the worker records `blocked` with reason
`DISPATCH_REVIEWER_ACCESS_CHANGED` and an `execution.blocked` audit event, without
calling the connector. The approval history is preserved. There is no automatic
retry, approval rewrite or unblock. Investigate the record and submit a new
permitted intent for fresh review when appropriate.

Requests that policy allows without independent approval do not acquire a new
reviewer requirement. Existing approval-expiry, tool, identity, grant, policy,
payload and destination checks continue to apply. No schema migration or new
identity-management API is introduced. Revocation after the worker's documented
authorization commit cannot undo an external call already admitted.

## Verification

From the repository root:

```sh
python -m unittest discover -s scripts/tests -p test_dispatch_contract.py -v
```

With backend development requirements installed, from `backend`:

```sh
python -m pytest tests/test_tool_dispatch_contract.py tests/test_reviewer_dispatch.py
```

The reviewer integration cases cover deactivation, role removal, environment
membership removal, absent or substituted reviewers, changed requester/policy
bindings, foreign workspace identities, unchanged approved execution and a
policy-allowed request without a reviewer. They check the scoped blocked audit
event and absence of connector effects. The focused Windows/Linux dispatch CI
workflow runs both tool and reviewer regressions; use results for the tested
source revision. Synthetic tests do not grant deployment acceptance.

[Worker source](../backend/nexus/worker.py) �
[Binding guard](../backend/nexus/dispatch_contract.py) �
[Integration regressions](../backend/tests/test_reviewer_dispatch.py)
