# NEXUS staging acceptance record

**Current assessed candidate:** `cf1ff882b316232a6066233a75f8246ba6114fcc`, schema 12 / console 0.16.2. [Source-bound 11-job CI, 80 browser passes, 16 local cases, 20 captures and image identities](../RELEASE_EVIDENCE_MAP_2026_12_12_NATIVE_AGENT_FIX.md). Native agent default reset is fixed with targeted regressions; full manual/native acceptance and both image adoption paths remain pending. Earlier dated sections retain their original source/scopes and meaning of current; follow the linked map for the newest assessment. No primary upgrade, merge, deployment or production acceptance.

---

**Current assessed reflow candidate:** `7d9b010ccf1f366c03af475cf9291d08a00dfe60`, schema 12/console 0.16.2. [Source-bound CI/images, 76 browser cases, 14 final local UI cases, 58 captures and explicit gates](../RELEASE_EVIDENCE_MAP_2026_12_12_PROCUREMENT_REFLOW.md). Narrow checkbox/reviewer overflow fixed; both images HOLD (default 58 High, experimental 187 Medium/6 Low). New scanner DB 12 December changes matching, not binary remediation by this UI patch. Earlier dated sections below retain original sources, dates, results and meaning of current; they are historical, not proof for this new whole candidate.

---

**Current assessed candidate — exact-image fact collection:** `1d4543386d4da6818c2dd55799a99fab01c95cd4`, schema 12, console 0.16.2. [Source-bound release evidence](../RELEASE_EVIDENCE_MAP_2026_12_12_IMAGE_APPLICABILITY.md). CI collects bounded package/file/startup-library/SQLite/context facts before deleting the exact default image. Facts support independent review; both images remain HOLD. Earlier dated records below retain their own revisions, dates and meaning of current; they are not relabelled as this source.

---

**Vendor observations refreshed — 12 December 2026:** [17 official pages and all 58 assessed default High matches](https://github.com/shah-hussain-bangash/ai-security-governance/blob/45d441ad7a73f141186a35f37aae63159ec387bd/projects/nexus-ai-control/evidence/vendor-refresh-ce64528-2026-12-12/README.md) remain bound to unchanged runtime `ce645280d3252b027fe0e067264292825175ac88` and its 11 December image/scan/SBOM. Matching version strings remain listed vulnerable; no fixed target-Trixie row is reported. Relevant rows/policy are unchanged; 3 raw page hashes changed. This is not a new scan/database/runtime test, configured APT query or independent applicability/risk acceptance. Six current exact-image lookups returned No such image; local filesystem/native reachability checks remain unverified. Both image paths HOLD.

**Current candidate — rejection explanation:** `ce645280d3252b027fe0e067264292825175ac88`, schema 12, console 0.16.2. [Source-bound CI/images, full default-UI completion/rejection and gates](../RELEASE_EVIDENCE_MAP_2026_12_11_REJECTION_EXPLANATION.md). All eleven hosted jobs pass; 68 hosted browser cases include 8 new rejection cases. Local 8 rejection and 4 completion cases pass with actual stored mock effects/audit, 56 current captures and explicit scopes. Both image paths HOLD; independent security/native/bilingual/accessibility and external acceptance remain pending.

The records below are historical and retain their original revisions, dates, measured limits and meaning of “current.” They are not new-source acceptance.

---

**Additional local UI evidence — unchanged runtime 7649459:** [Default creation, independent reviews and cancellation: 8 cases](https://github.com/shah-hussain-bangash/ai-security-governance/blob/9d6eb92a7f0eaa5f23c401cf3e83e1e4e6a4cb59/projects/nexus-ai-control/evidence/default-supervised-7649459-ui-2026-12-11/README.md); [worker replacement before dispatch: 4 cases](https://github.com/shah-hussain-bangash/ai-security-governance/blob/139ee44b86b705680faa6397ded147267813aee0/projects/nexus-ai-control/evidence/default-worker-replacement-7649459-2026-12-11/README.md); [bounded dialog keyboard checks: 4 final cases](https://github.com/shah-hussain-bangash/ai-security-governance/blob/79513ff7c7faa782e1daa2fd41bd6b923967d711/projects/nexus-ai-control/evidence/default-dialog-keyboard-7649459-2026-12-11/README.md). Keyboard checks record 384 tab events, Escape/focus return and keyboard submissions; three earlier probe failures remain documented. These separate local reports supplement the existing 60 hosted browser cases. No runtime change, new CI or image assessment. Native date-field visual focus, full keyboard/contrast, actual screen-reader/device/RTL and external acceptance remain pending; both image holds and independent bilingual/native/security gates remain open.

> Current assessed source: `76494590b6fcb68de83003d1f895b21a9e9e1c8a`, schema 12, console 0.16.2. [Current release map](../RELEASE_EVIDENCE_MAP_2026_12_11_DURABLE_CANCELLATION.md) binds the exact-source CI, fresh images and UI. Both images HOLD.

Current-source hosted reports include a passing disposable PostgreSQL fixture recovery/expected rollback, safety cases, controlled browser worker replacements including the new narrow journey and two native Windows shutdown cases. These are distinct synthetic scopes, not a live deployment, abrupt-crash proof or measured RPO/RTO. [Raw reports/skips](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5d12c0a9a7cdd538f514919053a0359c89f62710/projects/nexus-ai-control/evidence/durable-cancellation-7649459-2026-12-11/ci-completion.json).

**Status: Open — all live checks below remain Pending.** No approved deployed integrated image, customer sandbox or production acceptance is recorded here. [Current assessed CI](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48773652230) supports bounded synthetic/hosted evidence only. Qualified English–Arabic review remains pending per user instruction.

The [10 December candidate](../PROCUREMENT_RELEASE_CANDIDATE_2026_12_10.md), its source `409cf909b45505c3028e57ade63c28e815c6a32c`, and [earlier CI run 45921147780](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/45921147780) retain their historical scopes. They are not current image or live staging proof. [Pilot runbook](../../infra/pilot/README.md#staging-verification) · [CI recovery procedure](../CI_POSTGRESQL_RECOVERY.md).

## Record before testing

| Item | Record privately |
| --- | --- |
| Release under test | Source commit, immutable registry digest, expected schema, and deployment time |
| Environment | Approved HTTPS origin, identity-provider tenant, database target, and test window |
| Owners | Deployment operator, identity/security reviewer, operations owner, and release approver |
| Success thresholds | Restore-time target, maximum data-loss window, alert delivery target, and log retention |

Keep secrets, private origins, tenant identifiers, and account details in the approved private release record. Link redacted receipts from this document or an internal copy as appropriate.

## Acceptance checks

| Check | Procedure and pass condition | Required evidence | Status |
| --- | --- | --- | --- |
| HTTPS and runtime readiness | Run `python scripts/check_staging.py APPROVED_HTTPS_ORIGIN --expected-schema 12` for this 0.16.2 source candidate. Use the schema expected for the actual release. Require HTTPS, pilot mode, HSTS, OPA readiness, disabled local login, and anonymous access denial. | Preflight JSON and deployed image digest | Pending |
| SSO and MFA | Confirm a provisioned account signs in with the required MFA context. Password-only and unprovisioned sessions are denied. Verify access revocation for a disposable account. | Redacted IdP and NEXUS event references | Pending |
| Network and secret rotation | Confirm private database access and the approved service egress policy. Rotate a scoped staging credential under the approved procedure. Verify the replacement works and the previous credential is rejected. | Redacted secret version references, access policy and rotation result | Pending |
| Metrics and alert delivery | Verify the authenticated scrape using the approved metrics credential. Simulate a controlled readiness or scrape failure within the test window. Confirm delivery to the designated operator and recovery notification within the agreed target. | Scrape receipt with firing, delivery, and resolution timestamps | Pending |
| PostgreSQL recovery | Restore a representative encrypted snapshot into a new isolated target. Verify readiness, permissions, and a known test record. Measure restore time and the age of the latest recoverable record against the stated targets. | Backup/restore run ID, record checks, RTO/RPO measurements | Pending |
| Rollback and decision | Rehearse the approved rollback for the tested change. Record open findings, their dispositions, and the approver's decision on staging acceptance. | Rollback outcome and dated sign-off | Pending |

The preflight performs read-only endpoint checks. Use the documented `--check-metrics` option when an approved scrape credential is available. The remaining checks require separate live evidence. [Preflight script](../../scripts/check_staging.py) · [Image vulnerability triage](IMAGE_VULNERABILITY_TRIAGE.md) · [External sandbox verification](EXTERNAL_SANDBOX_VERIFICATION.md)

## Additional current-source keyboard and browser-semantics checks

Four additional local cases at unchanged assessed source `1d4543386d4da6818c2dd55799a99fab01c95cd4` now cover creation, workflow-review and exact-purchase business-review dialogs: 576 Tab/Shift+Tab observations, Escape/focus return and 56 selected Chromium AX role/name matches (16 required-state observations). Zero failures/errors/skips; read-only stored mock effects/audit pass. Existing production assets/dependencies reused; no new runtime, build, hosted CI or image scan. Actual screen-reader/full accessibility and native date/time visual-focus acceptance remain pending. [Acceptance scope and pending manual checks](PROCUREMENT_ACCESSIBILITY_ACCEPTANCE.md) · [Source/report binding](https://github.com/shah-hussain-bangash/ai-security-governance/blob/3950fb0183d96a454f85ef9c4d5ad8bfebd2d73c/projects/nexus-ai-control/evidence/procurement-keyboard-semantics-1d45433-2026-12-12/validation.json) · [20 additional capture hashes](../evidence/procurement-keyboard-semantics-1d45433-2026-12-12/receipt.json). These captures supplement the earlier 29 at the same source; suites and captures retain separate receipts. Both images remain HOLD.

## Additional local purchase-specific encrypted recovery

Three additional local purchase-specific encrypted recovery cases pass at unchanged assessed source `1d4543386d4da6818c2dd55799a99fab01c95cd4`: approved queue continuation, restored-reviewer revocation blocking before dispatch, and GET-only reconciliation of a previously committed unknown outcome. Actual receiver arguments/receipt/rows and original audit continuity are asserted; wrong-key/no-overwrite checks pass. [Measured component times and explicit acceptance limits](PROCUREMENT_RECOVERY_ACCEPTANCE.md) · [Source-bound probe and reports](https://github.com/shah-hussain-bangash/ai-security-governance/blob/46c3017a495a35886a4b4c538b97b648c37f5758/projects/nexus-ai-control/evidence/procurement-encrypted-recovery-1d45433-2026-12-12/README.md). No new runtime/CI/image assessment or production RPO/RTO claim; both images remain HOLD.

## Current-source document-backed AI replay

**Current-source actual AI replay — 12 December 2026:** [Six frozen English–Arabic local-model outputs and review limits](AI_REPLAY_ACCEPTANCE_2026_12_12.md) at `1d4543386d4da6818c2dd55799a99fab01c95cd4` follow pushed protocol freeze `f1f250bad2ab4235f30a425df6721c5f1d924222`. Separate fixture 35 and actual 36 pipeline controls pass; original prompt/source/citation/provider/API traces are retained. Actual usage 1063/142 prompt/generated tokens; provider mean 1.061853s/max 5.336891s, API mean 1.166220s/max 5.520210s with distinct scopes. Two unsupported-source answers remain ungraded; one Arabic-requested answer contains the Latin word excerpts. All independent grounding/citation/refusal/language judgments remain pending. No new runtime/CI/image assessment; both images HOLD. Earlier dated records below retain original sources and scopes.

## Bounded independently approved purchase bursts

Two final local cases pass at unchanged assessed source `1d4543386d4da6818c2dd55799a99fab01c95cd4`: 8 USD 12,500 purchases with 2 worker threads and 16/4, all independently approved. Exact receiver arguments/rows/receipts and audit pass; each batch reconciles one unknown outcome via one GET without another purchase. Zero failure-event signals can coexist with an uncertain action. [Measured limits, failed preparation and operator guidance](APPROVED_PURCHASE_BURST_2026_12_12.md) · [Source-bound raw evidence](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5aebba556df2b8dc936f41a5112f18aeae4c4ac0/projects/nexus-ai-control/evidence/approved-purchase-burst-1d45433-2026-12-12/README.md). No new runtime/CI/image/native/model assessment or production capacity/SLO acceptance; both images HOLD.
