# Governed purchase: one bounded portfolio workflow

**Current assessed candidate:** `cf1ff882b316232a6066233a75f8246ba6114fcc`, schema 12 / console 0.16.2. [Source-bound 11-job CI, 80 browser passes, 16 local cases, 20 captures and image identities](RELEASE_EVIDENCE_MAP_2026_12_12_NATIVE_AGENT_FIX.md). Native agent default reset is fixed with targeted regressions; full manual/native acceptance and both image adoption paths remain pending. Earlier dated sections retain their original source/scopes and meaning of current; follow the linked map for the newest assessment. No primary upgrade, merge, deployment or production acceptance.

---

**Current assessed reflow candidate:** `7d9b010ccf1f366c03af475cf9291d08a00dfe60`, schema 12/console 0.16.2. [Source-bound CI/images, 76 browser cases, 14 final local UI cases, 58 captures and explicit gates](RELEASE_EVIDENCE_MAP_2026_12_12_PROCUREMENT_REFLOW.md). Narrow checkbox/reviewer overflow fixed; both images HOLD (default 58 High, experimental 187 Medium/6 Low). New scanner DB 12 December changes matching, not binary remediation by this UI patch. Earlier dated sections below retain original sources, dates, results and meaning of current; they are historical, not proof for this new whole candidate.

---

**Current assessed candidate — exact-image fact collection:** `1d4543386d4da6818c2dd55799a99fab01c95cd4`, schema 12, console 0.16.2. [Source-bound release evidence](RELEASE_EVIDENCE_MAP_2026_12_12_IMAGE_APPLICABILITY.md). CI collects bounded package/file/startup-library/SQLite/context facts before deleting the exact default image. Facts support independent review; both images remain HOLD. Earlier dated records below retain their own revisions, dates and meaning of current; they are not relabelled as this source.

---

**Vendor observations refreshed — 12 December 2026:** [17 official pages and all 58 assessed default High matches](https://github.com/shah-hussain-bangash/ai-security-governance/blob/45d441ad7a73f141186a35f37aae63159ec387bd/projects/nexus-ai-control/evidence/vendor-refresh-ce64528-2026-12-12/README.md) remain bound to unchanged runtime `ce645280d3252b027fe0e067264292825175ac88` and its 11 December image/scan/SBOM. Matching version strings remain listed vulnerable; no fixed target-Trixie row is reported. Relevant rows/policy are unchanged; 3 raw page hashes changed. This is not a new scan/database/runtime test, configured APT query or independent applicability/risk acceptance. Six current exact-image lookups returned No such image; local filesystem/native reachability checks remain unverified. Both image paths HOLD.

**Current candidate — rejection explanation:** `ce645280d3252b027fe0e067264292825175ac88`, schema 12, console 0.16.2. [Source-bound CI/images, full default-UI completion/rejection and gates](RELEASE_EVIDENCE_MAP_2026_12_11_REJECTION_EXPLANATION.md). All eleven hosted jobs pass; 68 hosted browser cases include 8 new rejection cases. Local 8 rejection and 4 completion cases pass with actual stored mock effects/audit, 56 current captures and explicit scopes. Both image paths HOLD; independent security/native/bilingual/accessibility and external acceptance remain pending.

The records below are historical and retain their original revisions, dates, measured limits and meaning of “current.” They are not new-source acceptance.

---

**Additional local UI evidence — unchanged runtime 7649459:** [Default creation, independent reviews and cancellation: 8 cases](https://github.com/shah-hussain-bangash/ai-security-governance/blob/9d6eb92a7f0eaa5f23c401cf3e83e1e4e6a4cb59/projects/nexus-ai-control/evidence/default-supervised-7649459-ui-2026-12-11/README.md); [worker replacement before dispatch: 4 cases](https://github.com/shah-hussain-bangash/ai-security-governance/blob/139ee44b86b705680faa6397ded147267813aee0/projects/nexus-ai-control/evidence/default-worker-replacement-7649459-2026-12-11/README.md); [bounded dialog keyboard checks: 4 final cases](https://github.com/shah-hussain-bangash/ai-security-governance/blob/79513ff7c7faa782e1daa2fd41bd6b923967d711/projects/nexus-ai-control/evidence/default-dialog-keyboard-7649459-2026-12-11/README.md). Keyboard checks record 384 tab events, Escape/focus return and keyboard submissions; three earlier probe failures remain documented. These separate local reports supplement the existing 60 hosted browser cases. No runtime change, new CI or image assessment. Native date-field visual focus, full keyboard/contrast, actual screen-reader/device/RTL and external acceptance remain pending; both image holds and independent bilingual/native/security gates remain open.

**Assessed application `76494590b6fcb68de83003d1f895b21a9e9e1c8a`, schema 12, console 0.16.2.** [All eleven hosted jobs passed](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48773652230). [Current assertion map](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5d12c0a9a7cdd538f514919053a0359c89f62710/projects/nexus-ai-control/evidence/durable-cancellation-7649459-2026-12-11/procurement-workflow-ci-map.json) binds the current source/reports; [release map](RELEASE_EVIDENCE_MAP_2026_12_11_DURABLE_CANCELLATION.md) records distinct image/UI/AI scopes. Both image paths HOLD; external/production acceptance remains pending.

Use the [fresh Windows checkout and exact revision commands](../README.md#run-in-a-fresh-local-workspace) before this walkthrough. The [10 December evidence](RELEASE_EVIDENCE_MAP_2026_12_10.md), [7 December milestone](evidence/flagship-purchase-2026-12-07/README.md) and [UI follow-up](WORKSPACE_CLARITY_2026_12_07.md) remain historical. Their measurements are not relabelled as current-source results.

## Business outcome and limits

A requester proposes one USD 12,500 purchase from synthetic supplier SUP-DEMO-104. A separate approver reviews the immutable action. A worker must revalidate authority before calling Business v1. Success requires one matching downstream purchase and an authoritative receipt, with the original operation ID, amount, supplier, currency and purpose. Unknown execution is not success. No second write is sent merely because a response was lost.

The API journey uses an engineer requester with only `operate`, an approver, and an auditor. The owner provisions the synthetic policy document; engineer/approver can retrieve it, auditor cannot. The engineer cannot change that document's ACL; approver/auditor cannot submit the purchase. Requester self-approval and a wrong fingerprint are rejected. Auth uses actual local login/session/CSRF APIs. No local test credential is a deployment credential.

The requester manually enters the action. Retrieval is permission-filtered supporting evidence, not autonomous planning, generated-answer evaluation or automatic source-document binding to the approval hash. The actual approved payload/policy/expiry/destination are rechecked independently. Source ACL federation and institutional identity remain separate acceptance gates.

## Connector contract

Use [Business v1 OpenAPI](../contracts/nexus-business-v1.openapi.json), the [adapter guide](BUSINESS_CONNECTOR_0_12_0.md) and [reference implementation](PHASE1_BUSINESS_REFERENCE.md); do not invent an ERP-specific integration.

| Contract obligation | Implementation and expected evidence |
| --- | --- |
| Authentication/scope | Server-side bearer secret; fixed HTTPS destination/tenant. Gateway authenticates before accepting organization/tenant headers; credentials must not expand scope. |
| Permitted write | `POST /api/v1/purchase-requests`: only registered purchase:create, authorized grant, validated USD amount/supplier/purpose. One persisted action ID becomes the operation/idempotency key. |
| Review | Independent authorized reviewer; exact canonical payload hash, policy version and expiry. Changed/expired/stale-policy/revoked authority blocks dispatch. |
| Deduplication | Remote tenant+organization+operation key bound atomically to immutable arguments and one effect. Same key/body returns original receipt; changed body conflicts. |
| Outcome verification | Returned operation, tenant, organization and result must match the original envelope. Response code alone is insufficient. |
| Uncertainty/retries | No automatic HTTP write retries. Timeout/connection loss is conservatively unknown. Repeated admission returns the original intent; changed intent conflicts. |
| Reconciliation | Authorized `GET /api/v1/operations/{operation_id}` is read-only. Matching receipt can verify original action.404/missing, mismatched or unavailable lookup remains inconclusive; no new purchase is authorized by absence. |
| Recovery | Persist NEXUS actions/approvals/audit and the downstream effect/receipt separately. Reopening components and polling do not redispatch an unknown operation. Do not claim general exactly-once semantics. |

The contract uses remote organization/tenant scope; its reference gateway does not accept an environment header. NEXUS enforces environment access locally. A future external gateway needs a reviewed environment-to-destination/tenant binding to prevent test/live crossover. Reuse the original reviewed destination through reconciliation.

## Reproducible tests

After the fresh Windows setup linked above, use the dedicated environment with Python 3.14 (hosted CI also covers 3.12) and Node 22/24. Do not copy operator `.env`, credentials or databases. From the repository root:

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt
Set-Location backend
..\.venv\Scripts\python.exe -m pytest tests/test_flagship_purchase_workflow.py tests/test_business_reference.py tests/test_business_connector.py tests/test_business_sandbox.py tests/test_execution_completion_fence.py tests/test_execution_operational_evidence.py tests/test_control_plane.py tests/test_documents.py tests/test_document_environment_context.py -q
```

`test_flagship_purchase_workflow.py` has one complete API journey, eleven dispatch revalidation variants (expiry, payload, policy, grant, tool status/version, reviewer inactive/permission/membership/missing and self-review) and one connection-loss case. It uses the actual HTTPBusiness protocol adapter with an in-process synthetic reference transport; outbound real HTTP is forbidden. The full journey reopens both persisted stores and recreates API/adapter components, reconciles the original authoritative receipt and checks one purchase, one dispatch attempt, and correlated audit events. Component recreation is not an OS-crash claim. Separate lease/late-worker tests verify competing workers cannot erase reconciliation or replay the effect.

`test_business_sandbox.py` exercises real loopback TLS and a connection closed after commit, with certificate validation enabled. It is not an externally approved sandbox. `test_control_plane.py` and environment/document tests cover scope, approval and dispatch rules; exact case names/skips appear in JUnit. New failure evidence is preserved separately from corrected tests.

For browser/process evidence, from the root:

```powershell
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-browser.txt
.\.venv\Scripts\python.exe -m playwright install chromium
$env:NEXUS_BROWSER_EVIDENCE_DIR = Join-Path $env:TEMP ('nexus-browser-' + [guid]::NewGuid().ToString('N'))
Set-Location backend
..\.venv\Scripts\python.exe -m pytest browser_tests/test_governed_purchase.py browser_tests/test_purchase_supplier_value.py browser_tests/test_purchase_controls.py browser_tests/test_durable_cancellation.py -q
```

Alternatively set `NEXUS_TEST_CHROMIUM` to a trusted installed Chromium executable. Browser fixtures create ephemeral loopback API/databases/random credentials, stop the owned worker before submission, approve in a separate browser session, then start a different OS worker process and verify exactly one purchase and no browser exceptions. Screenshots contain synthetic records only. API and owned workers are stopped at teardown. The browser uses the built-in synthetic connector; its timeout/reconciliation evidence is distinct from the separate Business v1 reference/TLS tests. The twelve negative cases use fixture-only expiry/user-active changes and verify zero mock calls, not real IdP or naturally elapsed-deadline acceptance.

## Walkthrough for an interviewer or integration client

1. Explain the boundary: a proposal is not authority to buy. Show the request path in README and the contract's scope/idempotency requirements.
2. Run the focused tests. Inspect the engineer/approver/auditor access assertions, exact-request rejection and downstream ledger counts.
3. Show independent browser review: amount, supplier, immutable hash, policy and expiry. Explain the local-password identity scope.
4. Show verified ledger/audit after worker replacement. Then explain the separate after-commit timeout test: unknown, no replay, authoritative lookup, one effect.
5. Show the exact CI/artifact/source record and open security/sandbox gates. Do not attribute unsupported customer savings, model quality or production adoption.

## External acceptance handoff

No approved external sandbox is recorded. To close this gap, obtain an approved HTTPS endpoint, scoped test tenant/credential, named authorization from its owner (not invented here), resource mapping and a safe after-commit response-loss control. Follow [external sandbox verification](acceptance/EXTERNAL_SANDBOX_VERIFICATION.md), preserve authoritative downstream effect counts, scope/expiry/grant-denial evidence and test only synthetic records. Do not disable TLS, allow arbitrary destinations or expose the developer reference gateway publicly.

## Operations and release decision

Use the [incident runbook](operations/governed-execution-incident-runbook.md) for queue/lease/unknown signals. Preserve original operation and audit history; a restart is not authorization to repeat a possible effect. Cancellation of a queued durable workflow prevents future dispatch, while cancellation after uncertain execution does not reverse a purchase; existing durable-run tests retain that boundary. No automatic HTTP write retry is added.

Functional CI, bounded concurrency and synthetic recovery do not close image findings, institutional MFA, live-provider quality, sustained load, immutable evidence/key custody, real-data backup or deployment RPO/RTO. The dated record distinguishes current scans from historical82-High/55-High baselines, exact database dates, unsupported vendor/native build claims, and any blocked local check. Adoption remains HOLD until the relevant gates are resolved by authorized reviewers.

## Durable cancellation UI evidence

API-admitted three-step synthetic fixtures use independent business approval and UI cancellation/reconciliation, existing in-process worker functions and fixture-only next_poll changes. They inspect MockBusiness calls/results rows, not an external purchase table; full UI creation, the default supplier/workflow-review sequence, OS restart and console-purchase cancellation are outside these cases. [Twelve cases, stored results/audit and contrast measurements](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5d12c0a9a7cdd538f514919053a0359c89f62710/projects/nexus-ai-control/evidence/durable-cancellation-7649459-2026-12-11/cancellation-facts.json). A cancelled run can retain a verified purchase; cancellation is not reversal.

## Additional current-source keyboard and browser-semantics checks

Four additional local cases at unchanged assessed source `1d4543386d4da6818c2dd55799a99fab01c95cd4` now cover creation, workflow-review and exact-purchase business-review dialogs: 576 Tab/Shift+Tab observations, Escape/focus return and 56 selected Chromium AX role/name matches (16 required-state observations). Zero failures/errors/skips; read-only stored mock effects/audit pass. Existing production assets/dependencies reused; no new runtime, build, hosted CI or image scan. Actual screen-reader/full accessibility and native date/time visual-focus acceptance remain pending. [Acceptance scope and pending manual checks](acceptance/PROCUREMENT_ACCESSIBILITY_ACCEPTANCE.md) · [Source/report binding](https://github.com/shah-hussain-bangash/ai-security-governance/blob/3950fb0183d96a454f85ef9c4d5ad8bfebd2d73c/projects/nexus-ai-control/evidence/procurement-keyboard-semantics-1d45433-2026-12-12/validation.json) · [20 additional capture hashes](evidence/procurement-keyboard-semantics-1d45433-2026-12-12/receipt.json). These captures supplement the earlier 29 at the same source; suites and captures retain separate receipts. Both images remain HOLD.

## Additional local purchase-specific encrypted recovery

Three additional local purchase-specific encrypted recovery cases pass at unchanged assessed source `1d4543386d4da6818c2dd55799a99fab01c95cd4`: approved queue continuation, restored-reviewer revocation blocking before dispatch, and GET-only reconciliation of a previously committed unknown outcome. Actual receiver arguments/receipt/rows and original audit continuity are asserted; wrong-key/no-overwrite checks pass. [Measured component times and explicit acceptance limits](acceptance/PROCUREMENT_RECOVERY_ACCEPTANCE.md) · [Source-bound probe and reports](https://github.com/shah-hussain-bangash/ai-security-governance/blob/46c3017a495a35886a4b4c538b97b648c37f5758/projects/nexus-ai-control/evidence/procurement-encrypted-recovery-1d45433-2026-12-12/README.md). No new runtime/CI/image assessment or production RPO/RTO claim; both images remain HOLD.

## Current-source document-backed AI replay

**Current-source actual AI replay — 12 December 2026:** [Six frozen English–Arabic local-model outputs and review limits](acceptance/AI_REPLAY_ACCEPTANCE_2026_12_12.md) at `1d4543386d4da6818c2dd55799a99fab01c95cd4` follow pushed protocol freeze `f1f250bad2ab4235f30a425df6721c5f1d924222`. Separate fixture 35 and actual 36 pipeline controls pass; original prompt/source/citation/provider/API traces are retained. Actual usage 1063/142 prompt/generated tokens; provider mean 1.061853s/max 5.336891s, API mean 1.166220s/max 5.520210s with distinct scopes. Two unsupported-source answers remain ungraded; one Arabic-requested answer contains the Latin word excerpts. All independent grounding/citation/refusal/language judgments remain pending. No new runtime/CI/image assessment; both images HOLD. Earlier dated records below retain original sources and scopes.

## Bounded independently approved purchase bursts

Two final local cases pass at unchanged assessed source `1d4543386d4da6818c2dd55799a99fab01c95cd4`: 8 USD 12,500 purchases with 2 worker threads and 16/4, all independently approved. Exact receiver arguments/rows/receipts and audit pass; each batch reconciles one unknown outcome via one GET without another purchase. Zero failure-event signals can coexist with an uncertain action. [Measured limits, failed preparation and operator guidance](acceptance/APPROVED_PURCHASE_BURST_2026_12_12.md) · [Source-bound raw evidence](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5aebba556df2b8dc936f41a5112f18aeae4c4ac0/projects/nexus-ai-control/evidence/approved-purchase-burst-1d45433-2026-12-12/README.md). No new runtime/CI/image/native/model assessment or production capacity/SLO acceptance; both images HOLD.
