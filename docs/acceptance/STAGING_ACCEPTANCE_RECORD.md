# NEXUS staging acceptance record

> Current assessed source: `45cd82fb84bc89be106fe7d50cce985b7876d763`, schema 12, console 0.16.2. [Current release map](../RELEASE_EVIDENCE_MAP_2026_12_11_DISPATCH_EXPLANATION.md) binds the exact-source CI, fresh images and UI. Both images HOLD.

Current-source hosted reports include a passing disposable PostgreSQL fixture recovery/expected rollback, safety cases, controlled browser worker replacements including the new narrow journey and two native Windows shutdown cases. These are distinct synthetic scopes, not a live deployment, abrupt-crash proof or measured RPO/RTO. [Raw reports/skips](https://github.com/shah-hussain-bangash/ai-security-governance/blob/9d3e23c0bba86b81507851ab028b461a3389b082/projects/nexus-ai-control/evidence/dispatch-explanation-45cd82f-2026-12-11/ci-completion.json).

**Status: Open — all live checks below remain Pending.** No approved deployed integrated image, customer sandbox or production acceptance is recorded here. [Current assessed CI](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48766001321) supports bounded synthetic/hosted evidence only. Qualified English–Arabic review remains pending per user instruction.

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
