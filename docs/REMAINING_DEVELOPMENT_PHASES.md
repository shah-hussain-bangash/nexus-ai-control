# Remaining development and acceptance work

Selected scope on 21 December 2026: synthetic reference integration. The
[eight-phase validation run](EIGHT_PHASE_SYNTHETIC_VALIDATION.md) supplies
repeatable, measured regression evidence for the existing source foundations.
Its pass result does not close missing software or production acceptance.

| Phase | Available foundation and selected verification | Still required |
| --- | --- | --- |
| 1. Procurement integration | Business v1 reference gateway, typed HTTPS adapter, scoped operation receipts and reconciliation tests | Choose and implement the customer ERP/resource mapping; accept the contract against its approved sandbox. |
| 2. Governed execution | Independent approval, current tool/reviewer checks, durable state, persisted timed checkpoints, claim recovery and late-result protection | Customer workflow acceptance; general graph/parallel/planning and compensation behavior where needed by the chosen workflow. |
| 3. Document AI | Reviewed ingestion, opt-in Linux parser container, independent required ClamAV gate with rescan/publication checks, reviewed three-snapshot synthetic source synchronization, bilingual retrieval controls, current-source permissions and synthetic evaluation | Representative documents and quality targets; general/customer source adapters, deltas and scheduling; production signature-feed/scanner and parser runtime/image acceptance. |
| 4. Identity/infrastructure | Scoped accounts/environments, session revocation, SSO-binding controls and secret-input checks | Deployed MFA/IdP acceptance, automated identity lifecycle, managed secret custody/rotation and deployment-enforced network policy. |
| 5. Model/cost | Provider deadline/failure handling, admission/spending controls and usage records | Live provider and invoice reconciliation acceptance, representative answer evaluation, required provider-specific fallback/streaming. |
| 6. Audit/retention | Audit history, optional signed metadata, holds/removal receipts and offline verifier tests | Trusted signing-key custody/rotation, immutable off-host archive and approved general retention rules. |
| 7. Operations/recovery | Monitoring/alert routing foundations, encrypted snapshots, opt-in declared-writer backup scheduling and isolated synthetic recovery | Target maintenance-schedule/service acceptance, deployed supervision/alert delivery, off-host custody and measured restore/data-loss targets. |
| 8. Release | Staging preflight, deployment tooling, launcher tests and existing frontend/browser/image CI | Real target staging, security/load/accessibility review, rollout/rollback rehearsal and dated release decision. |

## Evidence to use

1. Read the exact-source GitHub Actions run and its phase report/JUnit artifacts.
2. Review skipped/failed cases and open implementation requirements.
3. Supply target-specific evidence in the existing
   [sandbox](acceptance/EXTERNAL_SANDBOX_VERIFICATION.md) and
   [staging](acceptance/STAGING_ACCEPTANCE_RECORD.md) records.
4. Keep the [generated roadmap](PRODUCTION_ROADMAP.md) as the source of workstream
   states. Do not mark a workstream complete from test counts or this document.

Current source increments include phase orchestration, timed-workflow controls,
due-poll monitoring and an opt-in isolated parser container. They do not remove
runtime timeouts or provide production sign-off. General enterprise features listed
above remain development work even with a fully passing synthetic run.
