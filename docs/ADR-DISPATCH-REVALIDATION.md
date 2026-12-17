# Architecture decision record — Revalidate authority before dispatch

**Status.** Implemented in [PR #121](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/121) and [PR #122](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/122).

## Context

A governed request can be approved while its action is queued. Before the worker dispatches it, the independent reviewer can lose approval permission or workspace access, or the registered tool contract can change. The approval remains part of the historical record and the operating conditions may have changed.

## Decision

At the worker's authorization cutoff, revalidate the scoped tool contract and, for requests requiring approval, the recorded reviewer's current eligibility. Confirm that approval still binds the exact action, requester, policy version and payload fingerprint. On mismatch, record a scoped block reason and audit event before any connector call and preserve the original approval history. A replacement intent follows the normal approval process.

## Alternatives considered for this record

| Approach | Trade-off |
| --- | --- |
| Rely on authorization at approval time | Fewer dispatch-time checks. Changes in reviewer authority or tool configuration can leave an approved action eligible while queued. |
| Cancel queued actions immediately on every change | Faster operator feedback. Requires complete event coverage and durable coordination with dispatch. A worker-side check still guards the admission boundary. |
| Revalidate in the worker | Checks the current state at the boundary that controls connector admission. Adds a database check and can require fresh approval for affected work. |

Revocation after the authorization commit does not undo an external call already admitted. The audit record identifies when the system admitted or blocked the action.

## Verification

The [focused Windows and Linux workflow](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/50063176238) passed for candidate `02c3d4a71603418102d6e16eb94ace2ce2473e3e`, with ten pure checks and seventeen worker/database integration cases per operating system. The cases include reviewer deactivation, approval-permission changes, tool contract changes and unchanged permitted dispatch. The focused results cover the tested revision.

[Reviewer access behavior](DISPATCH_REVIEWER_ACCESS.md) · [Tool contract behavior](DISPATCH_TOOL_CONTRACT.md) · [Worker implementation](../backend/nexus/worker.py)
