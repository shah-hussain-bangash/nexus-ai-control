# Human-reviewed model workflow proposals

This source increment imports a saved model answer into the existing bounded workflow engine. It does not start a provider, generate a plan automatically, run a planning loop, add arbitrary tools or bypass approvals. It requires no schema change. Source development remains separate from pilot or production acceptance.

## Dashboard flow

1. Open **Durable execution → Review a saved model workflow proposal**. The expandable supplier lookup example uses a currently validated tool ID. Ask your already configured model for exactly that JSON shape, changing the intended supplier. No Markdown fences are accepted.
2. Enter your own completed saved inference call ID and select an active agent. The agent needs current grants for all proposed tools.
3. Preview and inspect every step, tool, supplier, amount and purpose. Preview never invokes inference, creates a run or dispatches business actions.
4. Type **QUEUE REVIEWED PROPOSAL** and queue. Only this human action creates a normal durable run. A separately operated worker advances it under existing authorization, policy and connector checks.
5. Each purchase must have an `approval` step immediately before it. The existing independent workflow reviewer cannot be the run author; business policy approval remains a separate gate when required. For multiple purchases, each purchase needs its own preceding approval.
6. If the response is lost, **Recover original run** reads the original intent instead of queueing a different one. Recovery metadata is isolated by workspace, user and environment. It contains a request fingerprint and idempotency key, not proposal text.

The supplier example does not promise model output quality. Proposals may be rejected; this feature does not repair or silently rewrite them. A document-derived answer that becomes inaccessible or is removed by answer retention cannot be imported or queued. There is no separate stored draft that could preserve a revoked answer.

## Supported API

Authenticated human operators with `operate`, current environment access and CSRF protection:

- `POST /v1/agent-plan-proposals/preview`: `{call_id, agent_id}`. Only the caller's completed inference call in the selected workspace/environment is accepted. Returns normalized `workflow`, `agent_generation`, `preview_digest` and boundary text. Preview is stateless and does not persist a draft.
- `POST /v1/agent-plan-proposals/queue`: same fields plus `preview_digest` and `confirmation: "QUEUE REVIEWED PROPOSAL"`, and an 8–128 character `Idempotency-Key` header. Revalidates source visibility and strict format before comparing current dependencies and creating/recovering the existing governed run.
- Existing `POST /v1/agent-runs/recover` with `{key}` retrieves an admitted run after an uncertain response. A 404 leaves the recovery intent retained; operators should investigate before discarding an uncertain intent.

Model JSON accepts only `{name, steps}`. The existing `StepInput`/`RunInput` limits apply: 2–12 steps, first checkpoint, final output, existing allowlist conditions, no unknown fields. Only versioned supplier reads and purchase creation with valid business argument schemas and current matching grants are admitted. Model-supplied agent selection, scheduling and non-normal simulation modes are rejected. Answers are bounded to 32 KiB; duplicate JSON keys are rejected.

The review digest binds the exact saved answer, normalized workflow, author/workspace/environment, agent generation, tool versions, grant identities, active business policy and connector destination. It is a change detector, not a signature or proof of human attention. Authentication and explicit confirmation enforce admission. Worker authorization and policy checks still run at execution time; queueing is not dispatch and does not guarantee eventual completion. Subsequent answer removal does not revoke an already admitted run; use the existing pause/cancel controls to manage it.

A new run records `agent_run.proposal_reviewed` with source call ID and digest. Replays do not add another review event. Audit details exclude answer text, business arguments and credentials; the normal run definition retains its reviewed executable request.

## Verification scope

Disposable SQLite/API tests cover read-only preview, strict untrusted input rejection, separate approval per purchase, stale dependencies, unavailable/retained/redacted answers, current grants, author/role/CSRF/environment isolation, queue idempotency and recovery, and a worker stopping at independent workflow review before a purchase. Frontend tests cover uncertain intent recovery and stale-preview rejection; a frontend production build checks the connected panel.

No live provider, customer system, running application database, credentials, persistent worker, merge or deployment is part of this increment. Autonomous planning, generated-plan quality, representative customer-workflow acceptance and deployment acceptance remain separate work.
