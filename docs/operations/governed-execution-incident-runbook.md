# Governed execution incident runbook

Assessed product **389e63ae15800f92ec19ced5c36a725ebc5514cb**, schema **12** / console **0.16.2**. [Current source-bound evidence](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bcfe2ef0d89e34b3ef0b9f251c221181abf0a782/projects/nexus-ai-control/evidence/dispatch-envelope-389e63a-2026-12-16/README.md) · [CI/images](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bcfe2ef0d89e34b3ef0b9f251c221181abf0a782/projects/nexus-ai-control/evidence/dispatch-envelope-389e63a-2026-12-16/ci-completion.json) · [Source/dependency bindings](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bcfe2ef0d89e34b3ef0b9f251c221181abf0a782/projects/nexus-ai-control/evidence/dispatch-envelope-389e63a-2026-12-16/source/binding.json). Documentation publication revisions can differ; all eight product subtrees and selected build inputs must match this assessed source.

This runbook is for the verified synthetic procurement scope. Actual customer incident response, primary restart/restore and production cutover need separate ownership and authorization. [Current gates](../PRODUCTION_ACCEPTANCE.md) stay unaccepted.

## Identify the original operation

Record workspace/environment, action reference, request fingerprint, policy/approval identity, current status, claim attempts, exact receiver receipt and audit timeline. The client request idempotency key is scoped admission identity; Action.id is the stable business operation identity used by the reviewed adapter. Do not create a replacement request to discover an uncertain outcome. Claim counts are not receiver-effect counts.

| Saved state | Interpretation and next action |
| --- | --- |
| awaiting_approval / queued | No effect is established by policy/approval/queue events. Current eligibility and expiry still apply at dispatch. Verify worker consumption separately from API health. |
| denied / rejected / expired / blocked | Preserve the reason, request and review evidence. A blocked claim can have attempts1 and effects 0. Earlier completed workflow steps remain; do not copy approval into a changed payload. |
| executing | An authorized external invocation may be in progress. Do not race it with purchase replay or assume cancellation reverses it. |
| outcome_unknown | Preserve the original operation and investigate through its reviewed authoritative lookup. Missing response is not absence of a purchase. |
| verified | Inspect matching scoped receipt and actual receiver evidence within its contract. The label alone is not independent customer acceptance. |
| failed | Examine connector scope and actual stored effects; synthetic mismatch can commit an effect before failure. Failed does not universally mean zero effects. |

Refresh saved history and reopen an existing detail after another actor changes state. A recovered row may leave the unknown filter. Current operate roles are engineer, owner, security; approver is the approve role. Reconciliation authorization and a new purchase approval are separate checks.

## Authority cutoff and stored-state faults

Workspace write admission is held until committed dispatch authorization. Current requester/reviewer/environment/agent/grant/tool/policy/destination/fingerprint/expiry checks happen before that cutoff. Revocation committed beforehand blocks execution; revocation arriving while admission is held waits; later revocation cannot undo the authorized call. Dispatch connector invocation is outside SQL. Reconciliation can hold authenticated workspace admission while awaiting a bounded lookup; representative contention/fairness remain pending.

Malformed stored object/action shape or a changed fingerprint is blocked before field access. The corrupt envelope and original approval/hash remain available for investigation; no automatic repair is attempted. Three explicit fixture corruptions now yield zero bad-row effects and let a healthy follower execute once. This does not establish recovery from arbitrary database-byte corruption or authorize primary database edits. [Regression/rows](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bcfe2ef0d89e34b3ef0b9f251c221181abf0a782/projects/nexus-ai-control/evidence/dispatch-envelope-389e63a-2026-12-16/integrity/fixed/selected-synthetic-rows.json).

Completion requires the same executing status, attempt and unexpired lease. A late callback cannot overwrite reconciled/recovered state. Natural expiry records unknown rather than automatic write replay. [Current-source local and hosted protocols](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bcfe2ef0d89e34b3ef0b9f251c221181abf0a782/projects/nexus-ai-control/evidence/dispatch-envelope-389e63a-2026-12-16/README.md) retain stale claims and owned worker loss; these are not multi-host or power-loss guarantees.

## Reconcile without redispatch

Authorized POST /v1/actions/{id}/reconcile calls connector.lookup with the original action ID/envelope. The reviewed HTTP adapter performs GET /operations/{action_id};it does not invoke another purchase. It validates destination/tenant/organization/operation scope and exact expected receipt fields.

| API result | Required interpretation |
| --- | --- |
|200 verified, matched true, reconciled true | Preserve original reference/receipt and audit; no second purchase is needed. |
|200 outcome_unknown, matched false | Lookup found no matching authoritative result. Continue investigation; HTTP success is not purchase success. |
|503 RECONCILIATION_UNAVAILABLE | Lookup response is unavailable or uncertain, including wrong scope. Keep unknown; do not blindly repeat. |
|409 NOT_UNKNOWN | Current row is not eligible. Refresh/reopen instead of manufacturing unknown state. |
|409 DESTINATION_CHANGED | Reviewed binding/configuration changed or unavailable. Resolve the original reviewed binding through normal authorized controls; do not point at another receiver to manufacture a match. |
|401/403 or stale context | Session/current permission/workspace context is not valid. Use normal authorized access. |

An execution.reconciled event can retain unknown; read saved status/verification. A receiver404 is not proof a possibly committed purchase is safe to repeat. Current TLS negative-lookup and guarded unmatched-UI protocols retain distinct fixture scopes. No universal exactly-once claim is made.

## Workflow control and operational recovery

Version-bound pause/cancel governs future progress and preserves earlier supplier steps. Before dispatch, it can cancel the queued/awaiting action and pending approval; executing or unknown work can remain cancelling/unknown and needs original-operation investigation. Retry rejects a step with an action ID as UNSAFE_RETRY. Cancellation does not undo committed effects.

Preserve queue/executing/unknown ages and safe logs within correct scope. recent_execution_failures counts execution.failed in its recorded 900s window, not unknown. A ready API is not proof of queue consumption. The coupled local launcher exits when its owned worker exits; independent API/worker test fixtures have a different lifecycle. Restart only explicitly owned/authorized compatible processes; no broad Python/port-owner kills or primary restart is authorized here.

Encrypted copies were quiesced and restored only to isolated same-version disposable state, with receiver state outside the snapshot. This does not authorize old-snapshot primary activation. Source/schema/version mismatch requires review, not automatic migration/seed. Key custody, off-host storage, retention, scheduling, matched receiver/control provenance and representative RPO/RTO remain pending. [Cleanup and source scope](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bcfe2ef0d89e34b3ef0b9f251c221181abf0a782/projects/nexus-ai-control/evidence/dispatch-envelope-389e63a-2026-12-16/local/fresh-setup/cleanup.json).

## Audit and closeout

The signed component check uses an explicit disposable fixture key; signature success authenticates bounded event metadata only. Arguments, fingerprints, audit detail and receiver receipt contents are not signed. The selected receipt/row report is an unsigned join through action IDs. Fixture keys/checksums are not organizational trust, database completeness, pre-export immutability, independent timestamping, current state or retention. Preserve customer-sensitive evidence privately if future authorized customer work exists.

Record exact source/tree/schema/dependencies/image, UTC timeline, original operation/approval/claim identities, receiver requests/effects/receipt, audit continuity, expected/observed result, failures/skips/warnings and residual uncertainty. Current source has fresh CI/images and frozen local protocols; do not transfer old scans or historical model/UI measurements as proof for a later revision. Both image adoption holds; supported vendor/native remediation and provenance review; independent semantic/English–Arabic review pending by user decision; human/AT accessibility; representative contention/capacity and recovery objectives; key custody/off-host recovery; authorized customer/real-IdP/managed-secret/cloud/production acceptance remain pending. No merge, primary schema upgrade, paid resource or deployment is authorized. Primary workspace/state/settings/credentials/services remain preserved. Testing stays archived with its NEXUS-only proposal in app docs; Cloud/MLOps and System Design drafts remain local. Synthetic local/hosted evidence is not production acceptance.

[Earlier runbook](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/2522625d36e46f13d63fbbe953eeacae570ba5c4/docs/operations/governed-execution-incident-runbook.md) preserves its original chronology/source. This document is guidance, not an incident authorization or independent signoff.
