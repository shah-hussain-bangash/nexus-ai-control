# NEXUS staging acceptance record

> Current assessed source: `b676f65654c2c2e881230622f9043b797e005767`, schema 12, console 0.16.2. [Current release evidence map](../RELEASE_EVIDENCE_MAP_2026_12_11.md) records the exact-source CI, separate image findings and UI evidence. Later documentation heads are not newly assessed images. Both image paths remain HOLD.

**Current-source operational evidence — 11 December:** [Report audit and exact recovery/restart boundaries](https://github.com/shah-hussain-bangash/ai-security-governance/blob/2ed4f0dee69c83ae768414aeadac1370c83d0685/projects/nexus-ai-control/evidence/operations-b676f65-2026-12-11/README.md) bind assessed application `b676f65654c2c2e881230622f9043b797e005767`, schema 12, to retained CI 48721936306. One actual disposable PostgreSQL restore/SQL-conflict rollback rehearsal and 23 safety cases passed; three controlled browser worker-replacement cases and two native Windows shutdown cases passed. Ordinary Python suites skip the actual PostgreSQL operation; Linux skips native Windows shutdown. Suites overlap. This is report/source reanalysis, not a new restore, clean checkout, application run, measured RTO/RPO or production acceptance. Live staging remains pending.

**Status: Open — all live checks below remain Pending.** No approved deployed integrated image, customer sandbox or production acceptance is recorded here. [Current assessed CI](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48721936306) supports bounded synthetic/hosted evidence only. Qualified English–Arabic review remains pending per user instruction.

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
