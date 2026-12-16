# Governed execution incident runbook

**Current assessed product:** `6a9e50b14fcffe078f38d75bd3813ed90d6a4b44`, schema 12 / console 0.16.2. [Current handoff](../RELEASE_REVIEW_HANDOFF_2026_12_15.md) · [Current source/CI/images](../RELEASE_EVIDENCE_MAP_2026_12_14_APPROVAL_EXPIRY.md). The handoff separates real loopback TLS, encrypted-copy, same-state launcher and bounded-burst protocols. Both images HOLD; findings OPEN. Current local prerequisites are not incident authority, arbitrary older-snapshot safety, qualified security/key custody or production acceptance.

**Execution-ledger freshness:** saved action rows require **Latest requests** to include new/changed outcomes; refresh returns to page one while retaining applied filters. Opening a row fetches current detail with GET; an already-open detail view is a captured response with no live-update guarantee. Close/reopen it after another actor changes the request. If a recovered request leaves Outcome unknown, use All outcomes and its reference. Never resubmit an uncertain purchase to discover its outcome. [Source review and limits](../acceptance/HISTORY_REFRESH_REVIEW_2026_12_15.md) binds five existing browser report cases, not new polling/UI tests or a product fix.

**Historical e2835ac operator observations:** [Warning contrast/operator protocol](../acceptance/OPERATOR_RECONCILIATION_2026_12_14.md) retains ten final local passes and its own CI/browser/source scope. These are not current-source reruns. Older evidence below keeps its executed source/date/protocol.

## Historical and separately scoped observations

[Current review status and evidence scopes](../RELEASE_REVIEW_STATUS_2026_12_14.md) separates current local restart/burst records, historical actual AI measurements and unresolved gates. No production or incident authority is granted.

**Earlier assessed product:** `e15a012bf47a52e615ccb10ca7828acea7be7f2e`, schema 12 / console 0.16.2. [Current source-bound CI/images and gates](../RELEASE_EVIDENCE_MAP_2026_12_14_RUNTIME_CLOSE.md) · [Fresh local setup and its limits](../acceptance/FRESH_LOCAL_SETUP_2026_12_14.md). Earlier operational measurements below retain their executed revisions/dates/environments; a fresh setup smoke is not an OS-worker restart or production recovery. Both image holds and independent/external acceptance remain pending.

**Historical e15a012 recovery observations:** [Three e15a012 encrypted-copy cases](../acceptance/PROCUREMENT_RECOVERY_ACCEPTANCE.md) verify stored receiver rows/receipt and original audit continuity. Recovered committed-unknown work performs GET only; revoked reviewer state blocks with no adapter call. This is not authority to activate an arbitrary older snapshot or restart the primary service. Establish matched-version receiver state, recovery authority and key custody first. A worker claim count is not a remote purchase count.

**Current independently started API/worker fixture observation:** [Four e15a012 UI cases](../acceptance/WORKER_REPLACEMENT_2026_12_14.md) show purchase approval can succeed while the owned worker is stopped: the UI serves review/queue state, but no purchase attempt occurs until a distinct replacement runs. Use worker/process and queue evidence together; a responsive review API is not proof of active consumption. These fixtures stop before dispatch and do not authorize primary service restart, in-flight replay or production failover.

**Current native shutdown observation:** [Two e15a012 Windows hidden-console cases](../acceptance/NATIVE_WINDOWS_SHUTDOWN_2026_12_14.md) verify normal/inherited-ignore Ctrl+C after a supplier read: no held owned process survives and its port closes. This supports the bounded local launcher shutdown path; it is not authority to signal an arbitrary PID, attach to an existing operator console, stop a port owner or perform a production restart. Whole-service restart/quiescence, unexpected worker failure, supervision and cutover acceptance remain separate.

**Current coupled-launcher supervision:** [Two e15a012 owned-worker exit cases](../acceptance/WORKER_EXIT_SUPERVISION_2026_12_14.md) verify the real nexus.local launcher stops its API, emits a diagnostic and returns exit 1 when its child exits with 0 or 23. No held survivors or repeated supplier call. The earlier browser fixture runs API/worker independently, so its continued review/queue availability is not the npm-start launcher contract. Preserve the diagnostic and investigate before restarting compatible owned processes. These observations do not prove immediate admission fencing, stalled-but-alive worker detection, distributed heartbeat/alerts or production supervision.

Scope: local synthetic rehearsal. Follow the access and recovery authority applicable to the affected workspace. This document does not appoint an incident commander, authorize a production restore or accept image risk. Never use a synthetic receipt as permission to change actual-account data.

## Historical approved-action observations — 12 December 2026

Assessed source `1d4543386d4da6818c2dd55799a99fab01c95cd4`, schema 12. [Bounded independently approved bursts](../acceptance/APPROVED_PURCHASE_BURST_2026_12_12.md) verify 8/2 and 16/4 actions/worker threads, exact receiver records/audit, one unknown outcome per batch and one authoritative GET without extra purchase. These are local in-process API/MockTransport/synchronous-thread fixtures; older loopback TLS, UI and OS-worker restart records below retain their own sources/scopes. No production capacity, supervision, customer integration or incident authority is granted.

An uncertain purchase can coexist with recent_execution_failures=0: after these bursts the actual receiver had 8/16 purchases, while the control plane reported 7/15 verified and one outcome_unknown. Do not close an incident from a zero failed-event counter, ready API or zero expired claims. Inspect unknown state and the original authoritative receipt. A worker claim attempt is not a remote-effect count; a request blocked during revalidation may have attempts=1 with no execution.started or adapter call, as separately checked in [restored reviewer revocation](../acceptance/PROCUREMENT_RECOVERY_ACCEPTANCE.md).

The approvals endpoint includes history. Select the exact pending approval/action and confirm its fingerprint/version/current authority in normal review controls; do not assume the first or only list row is eligible. The new probe's initial history-selection mistake is retained in its failed preparation report, corrected without product changes. Never mass-approve a list to clear a queue.

Timings and descriptive percentiles are observations from tiny non-isolated fixtures, not paging thresholds, safe capacity or a production tail-latency/RPO/RTO commitment. Four threads did not improve per-action consumption rate here. Representative workload and deployment/identity/receiver/backup/secret acceptance still require qualified review and separate authorization. Both image holds and independent AI/accessibility/security gates remain open.

## Historical bounded purchase rehearsal — 7 December 2026

Use the [current purchase walkthrough](../FLAGSHIP_PURCHASE_WORKFLOW.md) and [dated evidence](../evidence/flagship-purchase-2026-12-07/README.md). A USD12, 500 request uses independent exact-request approval. The reference-gateway API test simulates a lost response after commit, reopens durable components and reconciles without another write. The separate browser test replaces the OS worker process between approval and dispatch; the separate loopback HTTPS test closes a real connection after commit. These are different tests, not one external system acceptance run. Never restart the existing-account workspace to reproduce them; all fixtures own their API, worker and databases.

Expected incident signals: `outcome_unknown`, one `execution.started`, one unknown event, then one authorized reconciliation event and a matching original receipt. Confirm the reference downstream count remains one and attempts remain one. A connection failure with no receipt stays unknown rather than fabricating success. The safe retry bound for these HTTP writes is zero automatic retries. Preserve the original operation, destination and audit before any human follow-up.

## Detect and distinguish

Use the authenticated `/v1/runtime-operations` response for the selected workspace/environment. If separately configured, `/metrics` requires the server-side `X-Nexus-Metrics-Token` header; never place it in a URL. Global metrics deliberately omit workspace/record labels and require separate custody.

| Observation | Interpretation and first action |
| --- | --- |
| Growing `oldest_queued_action_age_seconds` with queued work | Consumption is absent or slower than arrival. Compare consecutive samples and authorized worker process/logs. API readiness does not establish worker health. |
| `expired_executing_claims` greater than zero | A dispatch claim is past its 60-second lease. The next worker poll moves it to unknown without replay; investigate the connector ledger before any retry. |
| `oldest_executing_action_age_seconds` grows | Measure total residence age, not exact connector service time. Check lease expiry, process status and bounded upstream timeouts. |
| `recent_execution_failures` rises | Counts `execution.failed` audit events in the last 900 seconds, not cumulative lifetime failures. Examine safe reason/state fields and correlated action traces. |
| Unknown action count or `recent_late_results_ignored` rises | An effect may already exist, or a stale worker returned after its claim changed. Preserve audit/connector evidence and reconcile the original operation ID. |
| Local launcher's worker-exit message and API shutdown | The owned child worker exited. Native lifecycle tests exercise this supervisor boundary. This is not distributed heartbeat monitoring or verified alert delivery. |

These are observations, not paging thresholds or accepted SLOs. No production threshold/owner is inferred. Clock changes, short sampling windows and an unavailable database can affect signals. There is no independent worker heartbeat in this milestone; an external supervisor/process check remains necessary to distinguish no demand from a dead worker.

## Investigate and preserve

1. Record UTC time, source/tree/image identity, schema, safe runtime signals and process state. Restrict all evidence to its workspace/environment. Keep raw logs, private configuration and records out of public issues.
2. Preserve the original action ID, request key, immutable payload/policy/destination binding, independent approval and correlated audit sequence. Do not edit database rows to manufacture success or to reset a claim.
3. Check `execution.started`, `execution.lease_expired`, `execution.late_result_ignored`, result and reconciliation events. A late response is recorded without replacing recovered/reconciled state. The lease is not a remote transaction abort.
4. Query the authorized connector's original operation lookup using the reviewed binding and organization. Missing, mismatched or unavailable lookup remains unknown; absence is not permission to repeat a possibly committed purchase.
5. If a process failed, preserve its safe error output before restarting only the owned local process. Do not stop unrelated host services to free a port or memory. A ready API alone is insufficient evidence of resumed dispatch.

## Recover conservatively

- For queued/awaiting-review workflow cancellation, use version-bound workflow controls. Confirm no connector effect and inspect cancellation audit. Cancellation after dispatch cannot reverse an external operation; cancelling/unknown work requires investigation and reconciliation.
- For an uncertain effect, use `/v1/actions/{id}/reconcile` with an authorized operator session and CSRF token. A matching authoritative result may verify the original action. This endpoint does not resubmit it. Preserve mismatches and repeat lookup only when justified.
- Revoked grants, requester/environment access, altered payload, expired approval or stale policy block dispatch. Restore authorization only through reviewed normal controls; do not bypass it for incident convenience.
- Restart from durable rows using the same compatible source/schema and reviewed connector. Confirm no extra connector ledger entry after restart/reconciliation. There is no general exactly-once guarantee across an arbitrary remote system.
- Restoration of actual records requires separate authorization, protected backup/key custody, an isolated destination and matched-version rollback planning. Current accepted recovery scope remains synthetic. Never overwrite an active database as an incident shortcut.

## Close with evidence

Record expected/observed outcomes, authoritative effect count, audit continuity, source/image/schema, timestamps, failures/skips and residual uncertainty. Link the incident-specific receipt and follow-up change. Leave unverified customer impact, actual backup custody, alert delivery and organizational risk acceptance explicitly open.

Reproducible development evidence: `scripts/measure_governed_workload.py`, `scripts/verify_governed_image.py`, `backend/tests/test_execution_completion_fence.py`, `test_execution_operational_evidence.py`, `test_durable.py`, `test_local_runtime.py` and `test_windows_local_shutdown.py`. See the [dated case study](../case-study/security-execution-2026-12-04.md).

## SQLite path follow-up — 12 December 2026

[SQLite path review](../acceptance/SQLITE_PATH_REVIEW_2026_12_12.md) binds three existing High matches to fresh official vendor rows and unchanged assessed source `cf1ff882b316232a6066233a75f8246ba6114fcc`. Two benign host observations pass on SQLite 3.50.4; the image uses 3.46.1 and Docker permission denial blocks exact-image tracing. Static source inventory/negative host indicators are not native unreachability, supported remediation or VEX/risk acceptance. All three matches remain OPEN; both image holds remain. Initial preflight/test failures and unexecuted/blocked scopes are retained.

Database snapshots remain native parser inputs. Checksums/authentication do not substitute for vendor fixes or trust review. This follow-up inspected only owned synthetic files; actual records and exact-image/native investigation require their separate authorized isolated scope.

## Same-state local service restart — 14 December

[Two same-state local service restart cases](../acceptance/SAME_STATE_SERVICE_RESTART_2026_12_14.md) pass at e15a012: a completed purchase keeps its result and audit IDs without redispatch; a pending approval retains its identity/hash/audit and still requires an independent reviewer. Both end verified with one attempt and one stored MockBusiness call. Four owned launcher lifetimes exit 130 with closed ports and no held survivors. Stub frontend and API purchase, existing test dependencies; no in-flight/uncertain external purchase, backup restore, production cutover or SLO acceptance. No new product/CI/image/model changes; both image holds and independent review gates remain.

## Current-source bounded approved-purchase bursts — 14 December

[Two current-source approved-purchase burst cases](../acceptance/APPROVED_PURCHASE_BURST_2026_12_14.md) pass at e15a012: frozen 8-action/2-thread and 16/4 batches verify 24 independent approvals and exact stored receiver arguments/receipts/audit. One committed lost response per batch reconciles with one GET and no additional purchase POST. Worker-phase observations 0.187449/0.610979s end with one unknown and are not final verified throughput or safe capacity; reconcile API 20.191/31.716ms is separately measured. Zero recent_execution_failures coexists with uncertainty. In-process API/MockTransport/threaded components, existing dependencies, no real network/UI/OS worker/representative load or production acceptance. Two passes, zero failures/errors/skips, one retained warning; disposable state removed. No product/CI/image/model change; image holds and independent gates remain.

## Current-source loopback HTTPS and stale-claim verification — 14 December

[Eight current-source local recovery cases](../acceptance/LOOPBACK_HTTPS_RECOVERY_2026_12_14.md) pass with zero failures/errors/skips and one existing TestClient warning. The governed real loopback HTTPS case requires independent approval, rejects an untrusted CA, preserves a committed purchase after connection loss and recovers via one POST/one GET with original stored receiver bytes and action audit. Separate raw receiver contract deliberately uses three POSTs/one GET to check duplicate 200/conflict 409; it is not the recovery algorithm. Six unchanged in-process stale-worker cases force disposable row lease expiry and fence late success/timeout/rejection before/after reconciliation; they are not real-TLS or OS-crash tests. Suite 134.300s/runner 136.550s includes fixture/TLS/thread/SQL overhead, not latency/SLO/RPO/RTO. Certificates/private keys/state removed. No product/CI/image/model change or customer/production acceptance; both image holds and independent gates remain.

## Current-source HTTPS recovery replay — 15 December

Fresh unchanged-protocol replay at **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**: [eight cases passed](../acceptance/LOOPBACK_HTTPS_RECOVERY_2026_12_15.md), zero failures/errors/skips, one existing TestClient warning. Governed authenticated real loopback HTTPS purchase commits then loses its response; reconciliation uses POST1/GET1 and preserves one stored receiver effect, original receipt, fingerprint and audit IDs. Separate receiver-key protocol intentionally sends POST3/GET1; six separate in-process stale-worker cases force a disposable lease expiry and fence late success/timeout/rejection. Suite **5.744s** / runner **7.802s** includes fixtures/teardown, not wire latency, capacity/SLO or a performance comparison. Ephemeral keys/state removed. No product/dependency change, new CI/image/scan/model/OS restart or customer/production acceptance; both image holds and independent gates remain.

## Current-source encrypted-copy recovery — 15 December

[Three fresh encrypted-copy procurement cases](../acceptance/ENCRYPTED_PROCUREMENT_RECOVERY_2026_12_15.md) passed at **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, zero failures/errors/skips and one existing TestClient warning. Approved queue resumes to one stored purchase; restored reviewer revocation blocks with zero adapter calls/effects; committed unknown uses GET only with original receiver rows unchanged. Wrong-key/no-destination, no-overwrite, exact receipt/arguments, original audit IDs and source/archive preservation are asserted. Suite **3.929s** / runner **5.484s** includes fixture overhead; per-phase timings are component observations, not downtime/capacity/SLO/RPO/RTO. Disposable encrypted archives, plaintext copies/databases and key state removed. Separate in-process API/MockTransport/synchronous-worker scope, not OS restart, real TLS, arbitrary older-snapshot safety, key custody or customer/production acceptance. No product/dependency/new CI/image/model change; both image holds and independent gates remain.

## Current-source same-state local restart — 15 December

[Two fresh same-state local launcher restart cases](../acceptance/SAME_STATE_SERVICE_RESTART_2026_12_15.md) passed at **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, zero failures/errors/skips and one existing TestClient warning. A completed purchase retains its exact MockBusiness result and full action audit without redispatch; pending approval retains ID/version/hash/audit and still denies self-approval before independent review yields one purchase. Four hidden owned console lifetimes each hold four process identities, observe zero held survivors/closed ports and launcher exit 130. Suite **21.100s** / runner **21.830s** includes fixtures/polling/teardown, not downtime/capacity/SLO/RPO/RTO. Same disposable SQLite/settings, stub frontend and real loopback HTTP; no backup/restore, abrupt/in-flight crash, independent external receiver, production-built UI or production acceptance. Fixtures removed; no product/dependency/new CI/image/model change. Both image holds and independent gates remain.

## Current-source bounded approved-purchase burst — 15 December

[Two fresh frozen bounded burst cases](../acceptance/APPROVED_PURCHASE_BURST_2026_12_15.md) passed at **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, zero failures/errors/skips and one existing TestClient warning. 8 approved requests/2 worker threads and 16/4 yield 24 exact stored synthetic purchases/receipts with one attempt/POST per action and audit assertions. Each batch commits one lost-response purchase and recovers by one GET, without another write. Worker phases **0.170272s / 0.405022s** end with one outcome unknown, not final-verified throughput; separate reconciliation **18.491ms / 34.270ms**. Suite **2.865s** / runner **3.620s** includes fixtures. Serial API admission/review then in-process worker threads/MockTransport, not real network/OS workers, arrival-rate/soak/resource-ceiling, representative capacity/SLO/RPO/RTO or production acceptance. Fixtures removed; no product/dependency/new CI/image/model change. Both image holds and independent gates remain.

## Current-source fresh local setup — 15 December

[Fresh current-source local setup](../acceptance/FRESH_LOCAL_SETUP_2026_12_15.md) passes eight command stages (zero failed stages, not eight pytest cases; skip count not applicable, warnings not measured) at **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**. New local tracked-source clone, new venv/dependency tree, documented npm setup/build/schema-12 init and independent-approval in-process purchase smoke; one attempt/MockBusiness call plus policy/approval/execution audit. Setup **38.861s**, smoke **1.855s**, host observations not SLO. Pip check passes; dated frontend/dev/build npm audit reports zero findings, database version not exposed. Fourteen asset hashes match current receipt. Three new checkout/cache roots including generated credentials/databases removed. Not a GitHub network clone, independent receiver table, full UI/OS-worker rerun, native/security or production acceptance. No source/dependency declaration, CI/image/scan/model, primary upgrade or deployment change; both image holds and independent gates remain.

## Exact-image handoff scope — 16 December

[Recorded-image availability review and concrete handoff proposal](IMAGE_HANDOFF_REVIEW_2026_12_16.md) verifies all seven returned/cached CI artifact ZIP digests: 18 JSON/XML files, no image-export/layer files. These reports cannot restore absent image layers; a new source build needs its own image/scan/runtime identities. The default image's recorded local identities were not found in the earlier 16 December active-context check; no global/permanent image-loss claim. Opt-in one-image archive, max 512 MiB/24 hours within confirmed existing quota is a documented proposal only. No image pull/import/rebuild, workflow/retention change, paid resource or acceptance. Five-hash review packet separate from selected 213-hash catalog; both images HOLD.

## Lookup/write-admission trade-off

[Source and two local SQLite ordering cases](../acceptance/RECONCILIATION_SERIALIZATION_2026_12_16.md) confirm that reconciliation holds shared workspace write admission through its lookup and commit. A slow lookup can delay writes using that fence. The probe did not measure blocking objectives or exercise revocation/cancellation during lookup, PostgreSQL runtime or cross-workspace contention; no SLO or independent security acceptance follows. The initial overlap hypothesis was withdrawn after two scheduler timeouts and two corrected passes. Do not weaken admission ordering to make a probe overlap.

## Dispatch admission cutoff — current candidate 803f7fd

[Real PostgreSQL regression and current acceptance](../acceptance/DISPATCH_CUTOFF_2026_12_16.md):worker and authenticated human mutations share organization admission through authorized dispatch commit. Revocation before claim blocks; revocation arriving while dispatch holds admission waits; after commit it cannot undo the invocation. The connector stays outside the transaction. Same-workspace contention is a trade-off, not a measured SLO. Preserve admission ordering; do not blindly repeat unknown purchases.

## A recorded unknown outcome after local restart

[One same-state Windows launcher case](../acceptance/UNKNOWN_OUTCOME_RESTART_2026_12_16.md) preserves the recorded unknown action, original approval/hash/version, attempt count and audit IDs across graceful stop/start. Inspect that saved state before reconciling through the authorized original-operation lookup; do not requeue the purchase to discover its outcome. The test observes one stored built-in MockBusiness effect and one claim, then one reconciliation audit. Its calls table is committed-effect telemetry, not every possible invocation. This does not prove the in-flight remote-commit/local-persistence crash window, power-loss, independent receiver, key-custody or RTO behaviour.

## Worker lost while an external outcome is still executing

[One controlled worker-loss protocol](../acceptance/INFLIGHT_WORKER_CRASH_2026_12_16.md) terminates the exact owned worker after a synthetic HTTPS receiver commits but before its response is released. A replacement preserves the original executing claim until its unmodified 60-second lease expires naturally, then records unknown and permits authorized original-operation lookup. The receiver observes one POST and one GET; one stored effect and original receipt/audit/approval survive. Do not reset the claim or resubmit the purchase to accelerate recovery. This single same-host controlled test is not power-loss, filesystem durability, multi-host/customer-adapter, representative RTO or universal exactly-once acceptance. The earlier graceful restart report retains its narrower original scope.
