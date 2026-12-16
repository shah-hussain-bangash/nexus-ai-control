# Governed procurement operator runbook

Assessed product **b1446b761433e6b5e4e0bcd75f51127e37aa7c4b**, schema **12** / console **0.16.2**. [Current release](../RELEASE_CANDIDATE_2026_12_16.md) · [Pinned review/evidence](https://github.com/shah-hussain-bangash/ai-security-governance/blob/621af67be697d3f630fcdab6eadd3fde49c9652c/projects/nexus-ai-control/evidence/review-entrypoints-b1446b7-2026-12-16/README.md) · [operator source facts](https://github.com/shah-hussain-bangash/ai-security-governance/blob/621af67be697d3f630fcdab6eadd3fde49c9652c/projects/nexus-ai-control/evidence/review-entrypoints-b1446b7-2026-12-16/operator-claims.json). This reconciles current source and retained synthetic observations; it is not a new incident drill, customer acceptance or authority to change the primary workspace. Both images HOLD; all findings OPEN. No merge, primary upgrade, paid resource or deployment is authorized by this runbook.

## Establish scope and preserve identity

Use the active authenticated workspace/environment and its current session context. Operate permission is granted by source role mapping to owner, security and engineer; the seeded demo may show only owner as the eligible operator. Approver is a separate approve permission, not an operate permission. Current activity, workspace/environment access, CSRF and context revision checks still apply; an old session or role label is insufficient. Do not borrow another person's session or bypass a denial. [Role/session source](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/b1446b761433e6b5e4e0bcd75f51127e37aa7c4b/backend/nexus/security.py).

Preserve action ID, workflow/run ID if present, client idempotency key, request digest, payload fingerprint, policy/tool version, reviewer/decision/expiry, reviewed destination, tenant/organization/environment, claim/lease and UTC audit sequence. These identify distinct boundaries. The incoming client key deduplicates a request within its principal/workspace/environment; the HTTP receiver's operation/idempotency identity is the original **Action.id**. Do not substitute a new operation ID to discover an uncertain outcome. Preserve safe receipt/effect references privately; do not publish tokens, cookies, CSRF values, raw customer arguments, private paths or credentials in issues/screenshots.

Action evidence and workflow evidence are distinct. Supplier lookup and workflow checkpoint approval can finish before purchase admission and separate exact-purchase approval. A cancelled workflow does not erase completed supplier reads or undo a purchase. Use linked action IDs and audit/receiver records, not only the run's headline status.

## Refresh before deciding

In the request ledger, use **Latest requests** for changed/new outcomes; opening a row fetches current detail. An already-open detail remains a saved response without a live-update guarantee:close/reopen after another actor changes it. Refresh preserves applied filters but returns to page one. A recovered purchase may leave Outcome unknown; use All outcomes and its reference.

Workflow controls use expected_version. On 409 STALE_VERSION, keep current state, close the modal, refresh runs, review the new version/status and reopen the intended control. Do not silently patch the expected version or blindly repeat an old command. The retained stale-cancellation cases deliberately schedule stale GET delivery; they do not measure natural occurrence frequency. [Bounded current-source evidence](../acceptance/RUNTIME_FOCUS_PROCUREMENT_2026_12_16.md).

## Purchase action decision table

| Saved action state | Meaning to investigate | Bounded operator response |
| --- | --- | --- |
| denied | Intake policy/grant decision did not queue this action | Inspect exact reason and immutable request. Use normal reviewed configuration/request changes; do not bypass policy. |
| awaiting_approval | Exact purchase still needs an independent eligible reviewer | Review fingerprint, policy and expiry; approval queues work, it does not invoke the receiver. Workflow checkpoint approval is separate. |
| queued | Eligible outbox work awaits a worker claim | Check queue/process evidence and current authority. API readiness alone does not establish consumption. Do not create a duplicate request to accelerate it. |
| rejected / changes_requested / expired | No usable pending purchase approval | Inspect the actual approval/action state. Pending expiry can be materialized by a read; an already-approved action expiring before dispatch is instead blocked by the worker. Any new intent needs normal policy/independent review after the original outcome is understood. |
| blocked | Worker revalidation rejected this dispatch path before invoke | Inspect reason/current requester/reviewer, environment, grant, tool/policy version, destination, fingerprint and expiry. A claim attempt can already be counted; it is not a purchase count. Do not restore access or edit rows to force execution. |
| executing | A worker holds or held a claim; remote outcome may be unresolved | Inspect original 60s lease, claim and process evidence. Expiry alone does not abort a remote purchase; worker polling conservatively transitions expired current claims to unknown. Do not alter clocks/leases or requeue manually. |
| outcome_unknown | An external effect may already be committed | Preserve original operation identity and use authorized original-operation reconciliation. Never resubmit a purchase to test whether it happened. |
| failed | Worker did not record a verified result | This label alone does not prove zero effects. Adapter semantics and authoritative effect evidence matter; synthetic mismatch and fail-before-commit cases have different outcomes. No automatic retry permission follows. |
| verified | Stored result passed the configured receipt/effect checks | Preserve exact receipt/reference/arguments and audit continuity. A repeat reconcile returns NOT_UNKNOWN; do not reset the row or submit another purchase. Customer receipt trust and acceptance remain separate. |

Worker attempts are local claims, not observed receiver POSTs or stored purchases. Conversely, zero recent_execution_failures does not mean no unknown outcome. In synthetic acceptance, actual receiver rows and exact receipts were asserted independently; do not substitute a local counter for that evidence in another environment.

## Dispatch authority cutoff

The worker acquires workspace human-write admission before claiming and validating queued work, retaining it through the committed dispatch authorization. It checks current requester/agent/environment, grant/tool version, policy, destination, fingerprint and approval/expiry/current independent reviewer. Revocation committed before that cutoff blocks dispatch; revocation arriving while admission is held waits; revocation after the committed cutoff cannot undo the authorized invocation. Connector invocation is outside the SQL transaction. Same-workspace serialization has a contention trade-off without a representative measured objective. [Worker source](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/b1446b761433e6b5e4e0bcd75f51127e37aa7c4b/backend/nexus/worker.py) · [retained CI/source record](https://github.com/shah-hussain-bangash/ai-security-governance/blob/621af67be697d3f630fcdab6eadd3fde49c9652c/projects/nexus-ai-control/evidence/review-entrypoints-b1446b7-2026-12-16/inventory.json).

Claim completion is conditional on the same status, attempt and unexpired lease. Late callbacks produce execution.late_result_ignored without replacing reconciled/current state. A replacement worker observes natural expiry and marks unknown; it does not automatically replay the uncertain purchase. The retained abrupt-loss drill used an owned worker and synthetic HTTPS receiver, one POST/one GET/one stored effect; it is not power-loss, multi-host or universal exactly-once acceptance.

[Bounded workspace-admission schedules](../acceptance/WORKSPACE_ADMISSION_2026_12_16.md) add six PostgreSQL 16.15 passes: three same-workspace lock/order cases and three different-workspace commits while dispatch is held. One exact synthetic effect/receipt and original approval/audit per case. No representative latency, capacity, fairness or production acceptance; product/runtime inputs unchanged.

## Reconcile the original operation

The UI's authorized reconciliation invokes POST /v1/actions/{id}/reconcile under the current operate session/CSRF/context. This API command calls connector.lookup with the original action ID and envelope, not connector.invoke. The HTTP adapter performs GET /operations/{action_id} under the reviewed destination/tenant/organization binding. It checks receipt scope before returning whitelisted fields; effect verification then checks expected state and exact requested fields. [Control handler](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/b1446b761433e6b5e4e0bcd75f51127e37aa7c4b/backend/nexus/app.py#L291) · [HTTP adapter](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/b1446b761433e6b5e4e0bcd75f51127e37aa7c4b/backend/nexus/business_connector.py#L111).

| Response | Required interpretation |
| --- | --- |
|200 with status verified, verification.matched true and original scoped receipt | Preserve result/reference and audit; confirm authoritative effect evidence within the receiver contract. No second purchase is needed. |
|200 with status outcome_unknown / matched false | Lookup found no matching authoritative result. Continue investigation; HTTP success is not purchase success or permission to repeat. |
|409 NOT_UNKNOWN | Current row is not eligible for reconciliation. Refresh/reopen the record; do not change its state to manufacture eligibility. |
|409 DESTINATION_CHANGED | Reviewed binding/configuration differs or is unavailable. Preserve unknown state; resolve the original binding only through authorized reviewed controls. Never point at another receiver to manufacture a match. |
|503 RECONCILIATION_UNAVAILABLE | Authoritative lookup is unavailable or its response is uncertain. Preserve unknown; retain safe diagnostics and investigate. No blind purchase replay. |
|401/403 or stale context | Current operator/session/permission/context is not valid. Refresh or obtain normal authorized access; do not bypass it. |

[Negative authoritative TLS lookup recovery](../acceptance/TLS_NEGATIVE_LOOKUP_2026_12_16.md) adds four frozen passes: missing, mismatched, unavailable and wrong-tenant replies preserve unknown before a later valid GET verifies the original receipt. One POST/two GETs/one stored effect and claim per case; selected actual synthetic receiver/audit records retained. No product patch or production acceptance.

[Unmatched-lookup operator UI](../acceptance/UNMATCHED_LOOKUP_UI_2026_12_16.md) adds four guarded keyboard passes at 320/1440 in light/dark: HTTP200/matchedfalse retains unknown, warning, uncertain audit tone and enabled reconciliation; a later lookup verifies the original receipt. Explicit API-side synthetic lookup fixture, separate from real TLS. Twelve raw screenshots inspected; no product change or human/AT/production acceptance.

An execution.reconciled audit event is written for a completed lookup even when the saved status remains unknown. Read its status and verification fields, not only the event name. A 404 lookup/no result is not authoritative proof that a possibly committed purchase is safe to repeat. Current eligibility for a new dispatch and permission to look up an existing operation are separate checks; reconciliation does not rerun a purchase approval to create a new effect.

## Workflow pause, cancel and retry

Pause/cancel controls govern future workflow progress; they do not reverse receiver effects. A version-bound cancellation can cancel the current queued/awaiting-approval action and pending approval, while preserving completed steps. If the action is executing or unknown, the run can remain cancelling/unknown and needs original-operation investigation. A prior supplier read remains completed. [Workflow source](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/b1446b761433e6b5e4e0bcd75f51127e37aa7c4b/backend/nexus/durable.py).

The workflow retry control rejects a step that already has an action ID with UNSAFE_RETRY. It is not an escape hatch for a submitted business action. Stale workflow review or expired review must follow fresh review rules; do not copy old approval evidence into a changed request.

[Recovered procurement signed-metadata check](../acceptance/SIGNED_PROCUREMENT_2026_12_16.md):one frozen case passes with one existing warning,one TLS receiver effect/claim and authorized receipt lookup. Explicit fixture-key offline verification succeeds;tampered/wrong-key/wrong-scope controls reject. Only metadata is signed,not receipt contents/fingerprints;organizational trust,key custody,immutability and production gates remain pending.

## Process health and recovery boundaries

Compare queue age, executing age, expired claims, unknown counts and safe worker logs within the correct workspace/environment. recent_execution_failures counts execution.failed in its recorded 900s window; it excludes unknown outcomes. The coupled local launcher exits when its owned worker exits; an independently started API/worker fixture has a different lifecycle. No independent distributed heartbeat, accepted paging threshold or representative SLO is established by these records.

Preserve safe diagnostics before restarting only an explicitly owned/authorized compatible process. A ready API does not establish resumed consumption. Do not stop a port owner, broadly kill Python, delete shared state or restart primary services under this synthetic runbook. No primary restart/upgrade is authorized here.

Recovery copies were quiesced, encrypted and reopened in isolated disposable state with a receiver outside the backup. They do not authorize arbitrary old-snapshot activation or primary restore. Schema/version mismatch is a stop/review condition; do not automatically migrate/seed the primary database because a startup message suggests it. Establish backup provenance, key custody, matched-version control/receiver state, isolated destination, reviewed rollback and separate authorization before any actual restore. Existing schema 12/image adoption holds remain; do not upgrade or deploy a candidate to test recovery.

[Prepared independent AI review handoff](../evaluation/AI_REVIEW_HANDOFF_2026_12_16.md) supplies reference-only and recorded-answer worksheets for all six existing actual traces,18 pinned file bindings and blank judgment forms. No new model/runtime calls, reviewer appointment, reference labels or quality scores; independent review remains pending by user decision. The derivative aid is separate from measured evidence.

## Close with evidence and unresolved gates

[Current procurement acceptance gates](../PRODUCTION_ACCEPTANCE.md) reconcile production,local-pilot and UI entry points with this source. Fourteen gates remain unaccepted,including both image holds and independent bilingual review by user decision. Generated18-workstream/216-function delivery metadata remains separate from acceptance;historical pages are pinned rather than relabeled. No new runtime/model/browser/CI/build/scan run or signoff.

Record source/tree/schema/image receipt, UTC timeline, original operation/request identity, policy/approval/claim versions, receiver request/effect counts, exact receipt/arguments, audit continuity, expected/observed result, failures/skips and residual uncertainty. Preserve customer-sensitive evidence privately. Local acceptance is synthetic; real customer impact, IdP/MFA, managed secrets, external monitoring, key custody, off-host recovery and production acceptance remain pending. No unsigned checksum bundle supplies independent trust or risk acceptance.

The current review entry binds 495 per-packet file entries with eight original manifests, including separately frozen workspace-admission, negative TLS lookup, unmatched UI and signed metadata supplements; these are overlapping file inventories, not tests. This runbook/source review executes no new application, receiver, model, browser, CI, image build/scan or incident drill. Independent bilingual/semantic review remains pending by user decision; human accessibility and security/native remediation gates remain open. Maintainer preservation/scope review of draft PR #120/security PR #2 is next; none merged/closed/retargeted.

[Earlier chronological runbook at 92fdae6](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/92fdae642cc95493c791268fb5108392c421b2d4/docs/operations/governed-execution-incident-runbook.md) preserves its original revisions/dates/measurements, including its formerly-current 6a9e50b heading. [Current acceptance](../acceptance/RUNTIME_FOCUS_PROCUREMENT_2026_12_16.md) keeps all original protocol limits and failures; later AI and pixel packets remain separately scoped in the pinned inventory. Testing stays archived with the NEXUS-only proposal in app docs; Cloud/MLOps and System Design drafts stay local. No merge, primary upgrade, paid resource or deployment. Synthetic local/hosted evidence is not production acceptance.
