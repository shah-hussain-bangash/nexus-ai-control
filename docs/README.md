# NEXUS procurement documentation

Assessed product **e2835acc22cedd68d0dd5addcfc11785fc08da57**, schema 12/console 0.16.2. [Detailed source/CI/image evidence](RELEASE_EVIDENCE_MAP_2026_12_14_OPERATOR_WARNING.md) · [Concise review ledger](RELEASE_REVIEW_STATUS_2026_12_14_OPERATOR_WARNING.md). All 11 source-bound CI jobs succeed; both rebuilt images remain HOLD. Later documentation commits are not new images or model runs.

| Need | Record and scope |
| --- | --- |
| Run the demo | [README](../README.md) · [Current workflow](FLAGSHIP_PURCHASE_WORKFLOW.md); use fresh synthetic state, no primary upgrade |
| Understand decisions | [Case study](case-study/NEXUS_AI_CONTROL_CASE_STUDY.md) · [Architecture](ENTERPRISE_ARCHITECTURE.md); durable intent, authority recheck, reconciliation and trade-offs |
| Review current UI/operator behavior | [Warning contrast and operator recovery](acceptance/OPERATOR_RECONCILIATION_2026_12_14.md) · [Capture receipt](evidence/operator-warning-e2835ac-captures-2026-12-14/receipt.json); local roles/MockBusiness,not external GET or full manual accessibility |
| Review hosted checks/images | [Current release map](RELEASE_EVIDENCE_MAP_2026_12_14_OPERATOR_WARNING.md); exact merge tree,11 job guards,seven archive hashes,86 browser passes and separate default/experimental digests/scans |
| Review unresolved gates | [Current review status](RELEASE_REVIEW_STATUS_2026_12_14_OPERATOR_WARNING.md); both image holds, independent/security/native/bilingual/accessibility and external/production acceptance pending |
| Review current local recovery | [Loopback HTTPS and separate stale-claim cases](acceptance/LOOPBACK_HTTPS_RECOVERY_2026_12_14.md); eight passes,certificate verification enabled,stored effects/audit asserted; not customer sandbox,OS restart or production acceptance |
| Operate conservatively | [Incident runbook](operations/governed-execution-incident-runbook.md); actual uncertain effects require original-operation lookup, not blind retry |
| Review prior operational measurements | [e15a012 ledger](RELEASE_REVIEW_STATUS_2026_12_14.md); setup,recovery,worker/lifecycle,same-state restart and 8/2,16/4 bursts keep their executed source/scopes and are not new-source RPO/RTO/SLO |
| Review document-backed AI | [Current fixture controls](acceptance/AI_FIXTURE_REPLAY_2026_12_14.md) use canned answers and zero model/network calls; [six historical actual outputs](acceptance/AI_REPLAY_ACCEPTANCE_2026_12_12.md) remain at 1d45433. Independent reference/answer judgments pending; no quality score |
| Review current default High vendor status | [Dated vendor review](acceptance/DEFAULT_HIGH_VENDOR_REVIEW_2026_12_14.md);17 pages/58 frozen matches,all OPEN,no selected Trixie fixed row;APT/new image/native checks NOT_RUN or PENDING |
| Review image/native limits | [Image triage](acceptance/IMAGE_VULNERABILITY_TRIAGE.md) · [Historical SQLite path review](acceptance/SQLITE_PATH_REVIEW_2026_12_12.md); findings OPEN,host observations do not establish image unreachability |
| Review accessibility | [Acceptance record](acceptance/PROCUREMENT_ACCESSIBILITY_ACCEPTANCE.md); targeted text/icon/native controls do not close full focus/screen-reader/device/contrast gates |
| Understand design scope | [Generated roadmap](PRODUCTION_ROADMAP.md) ; 216-function catalogue is design scope,not deployment acceptance |
| Review archived-testing proposal | [NEXUS-only prepared update](companion-updates/testing-procurement-409cf90-draft.md); testing remains archived |

[Coherent candidate review handoff](RELEASE_REVIEW_HANDOFF_2026_12_14.md) records exact PR dependencies/overlaps, conditional older-PR dispositions, canonical PR119 guard/test preservation, clean original worker-file text compatibility, correctly scoped PR118/current CI and a pinned release manifest. This is a read-only review audit,not new product tests or merge/adoption authorization. Maintainer review is the next decision; both image holds and independent/external gates remain.

## Historical records

[Prior e15a012 detailed map](RELEASE_EVIDENCE_MAP_2026_12_14_RUNTIME_CLOSE.md) · [Complete earlier index](DOCUMENTATION_INDEX_HISTORY_2026_12_12.md) · [Prior walkthrough](FLAGSHIP_PURCHASE_WORKFLOW_HISTORY_2026_12_14.md). Historical current/latest headings apply to their original date/revision; scans,AI outputs,receipts and operational results are not transferred to this source. Primary state/settings/credentials/services and other-project drafts are unchanged. No merge,paid resource or deployment is authorized.

## Expired approval UI verification — 14 December

[Four current-source forced-expiry cases and one overlapping screenshot confirmation](acceptance/EXPIRED_APPROVAL_UI_2026_12_14.md) passed with zero failures/errors/skips/warnings,zero attempts/business calls and one expiry audit each. Four initial cases are not added to existing hosted totals. One incomplete capture is retained; eight selected images have source/build receipts. Generic disabled controls lack requester next-step guidance: expired-outcome usability remains OPEN. No product/build/CI/image/model change or full accessibility/production acceptance.
