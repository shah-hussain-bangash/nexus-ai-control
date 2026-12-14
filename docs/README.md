# NEXUS procurement documentation

[Current-source approved-purchase bursts](acceptance/APPROVED_PURCHASE_BURST_2026_12_14.md): two frozen component cases with 24 receiver effects, GET-only reconciliation and scoped timings; not production capacity.

[Same-state local service restart](acceptance/SAME_STATE_SERVICE_RESTART_2026_12_14.md): two bounded owned-launcher cases preserve purchase/approval state; no production acceptance.

Assessed product source **e15a012bf47a52e615ccb10ca7828acea7be7f2e**, schema 12 / console 0.16.2. [Release evidence map](RELEASE_EVIDENCE_MAP_2026_12_14_RUNTIME_CLOSE.md) binds the case study, CI, screenshots, dependencies and both image identities to this source. Later documentation commits are not new product tests, images or scans.

**Adoption HOLD for both images.** Default: 58 High / 68 Medium / 14 Low / 55 Negligible. Experimental: 187 Medium / 6 Low. No suppression, accepted risk or production acceptance. Current source-specific CI has 11 successful jobs and 82 browser passes; its exact skips and measurement scopes remain in the release map.

## Start here

| Need | Record | Scope |
| --- | --- | --- |
| Run the demo | [Repository README](../README.md) · [Fresh setup evidence](acceptance/FRESH_LOCAL_SETUP_2026_12_14.md) | Fresh local clone/install/build/init and in-process approval smoke; separate from browser/OS-worker/customer acceptance |
| Understand the engineering | [Case study](case-study/NEXUS_AI_CONTROL_CASE_STUDY.md) · [Architecture](ENTERPRISE_ARCHITECTURE.md) | Authority, durable execution, remote reconciliation and trade-offs |
| Review the release | [Review status and remaining gates](RELEASE_REVIEW_STATUS_2026_12_14.md) · [Source, CI and image evidence](RELEASE_EVIDENCE_MAP_2026_12_14_RUNTIME_CLOSE.md) | Current versus historical evidence, exact protocol scopes and pending decisions; both image holds remain |
| Verify procurement behavior | [Workflow and reproduction](FLAGSHIP_PURCHASE_WORKFLOW.md) | Requester, independent approvals, queued execution, stored synthetic effects and audit |
| Operate or recover locally | [Incident runbook](operations/governed-execution-incident-runbook.md) · [Recovery acceptance](acceptance/PROCUREMENT_RECOVERY_ACCEPTANCE.md) · [Controlled worker replacement](acceptance/WORKER_REPLACEMENT_2026_12_14.md) · [Native Windows shutdown](acceptance/NATIVE_WINDOWS_SHUTDOWN_2026_12_14.md) · [Worker-exit supervisor](acceptance/WORKER_EXIT_SUPERVISION_2026_12_14.md) · [Same-state service restart](acceptance/SAME_STATE_SERVICE_RESTART_2026_12_14.md) | Separate encrypted-copy, independently started UI worker and coupled-launcher lifecycle protocols; none grants production cutover or RPO/RTO |
| Review image findings | [Image triage](acceptance/IMAGE_VULNERABILITY_TRIAGE.md) · [SQLite path review](acceptance/SQLITE_PATH_REVIEW_2026_12_12.md) | Findings remain open; host SQLite 3.50.4 is not image SQLite 3.46.1; exact-image follow-up blocked by Docker access |
| Review UI evidence | [Accessibility acceptance](acceptance/PROCUREMENT_ACCESSIBILITY_ACCEPTANCE.md) · [Current captures](evidence/runtime-close-e15a012-captures-2026-12-14/receipt.json) · [Static review supplement](acceptance/CAPTURE_REVIEW_2026_12_14.md) | Automated native-selection regression verified; qualified manual/native-picker, full contrast/focus and screen-reader acceptance pending |
| Review actual AI measurements | [AI replay acceptance](acceptance/AI_REPLAY_ACCEPTANCE_2026_12_12.md) | Six actual outputs measured at earlier 1d45433; independent English–Arabic reference/answer review pending; no new quality score |
| Review measured load limits | [Current approved-purchase bursts](acceptance/APPROVED_PURCHASE_BURST_2026_12_14.md) · [Historical run](acceptance/APPROVED_PURCHASE_BURST_2026_12_12.md) | Current e15a012 bounded 8/2 and 16/4 components; earlier 1d45433 measurements preserved separately, neither is production capacity |
| Understand remaining scope | [Production roadmap](PRODUCTION_ROADMAP.md) | Implemented behavior and pending acceptance; the 216-function catalogue is design scope |
| Review companion testing proposal | [NEXUS testing update](companion-updates/testing-procurement-409cf90-draft.md) | Proposal stays in this repository while testing remains archived |

## Release decisions

Supported image remediation and qualified security/native review, independent bilingual review, full accessibility and authorized customer sandbox/real identity-provider/managed-secret/cloud/production acceptance remain pending. Older PRs remain open and unmerged; supersession follows coherent candidate review. [Application draft PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120) · [Security draft PR2](https://github.com/shah-hussain-bangash/ai-security-governance/pull/2).

## Historical records

[Complete prior index through 12 December 2026](DOCUMENTATION_INDEX_HISTORY_2026_12_12.md) preserves all dated entries and links. Historical references to current/latest apply only to their original revision and date. Their tests, scans, model runs and receipts are not transferred to the current candidate. Primary installation/schema/state/settings/services and other-project drafts remain unchanged. No merge, deployment or paid resource is authorized.
