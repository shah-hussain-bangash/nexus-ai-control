# NEXUS documentation

Assessed product **7309990cb39bea01586ea3fa5651871504814d56**, tree **fadf8fcc7ac5d3411619328f1faee2bf5fbbb0b9**, schema **12** / console **0.16.2**. One procurement workflow: authenticated requester → policy → independent exact-request approval → durable queue → receiver acknowledgement → audit evidence. Publication commits preserve the eight product subtrees and 14 selected inputs; they are not another build, scan or model run.

## Start here

| Need | Current record |
| --- | --- |
| Present the verified prototype | [Five-minute evidence tour and optional rehearsal](PORTFOLIO_DEMO.md); existing frames, explicit account roles and source-bound limits |
| Run and understand the workflow | [Project README](../README.md) · [Procurement walkthrough](FLAGSHIP_PURCHASE_WORKFLOW.md) · [Disposable setup and boundaries](LOCAL_PILOT_ACCEPTANCE.md) |
| Review candidate preservation and scope | [Current 92-path review guide](PROCUREMENT_REVIEW_7309990_2026_12_17.md) · [Release record](RELEASE_CANDIDATE_2026_12_16.md) |
| Assess architecture and trade-offs | [Case study](case-study/NEXUS_AI_CONTROL_CASE_STUDY.md); [architecture design](ENTERPRISE_ARCHITECTURE.md) retains its design scope |
| Inspect human/production gates | [Acceptance boundaries](PRODUCTION_ACCEPTANCE.md) · [All 14 unaccepted gates](release/PROCUREMENT_RELEASE_GATES_2026_12_16.json) |
| Inspect actual UI observations | [Final forced-colour defect/regression](acceptance/FORCED_COLOUR_DIALOG_2026_12_17.md) · [20 inspected screenshots and receipt](evidence/forced-surface-7309990-captures-2026-12-17/README.md) · [Human accessibility checklist](UI_ACCEPTANCE_CHECKLIST.md) |
| Handle unknown purchases | [Incident runbook](operations/governed-execution-incident-runbook.md); investigate the original operation, do not blindly repeat a purchase |
| Review document-backed AI scope | [Independent review handoff](evaluation/AI_REVIEW_HANDOFF_2026_12_16.md); last six actual calls/36 controls are at historical 389e63a, with reference labels/reviewer/scores null |
| Review the archived-testing proposal | [NEXUS-only local proposal](companion-updates/testing-procurement-409cf90-draft.md); testing repository remains archived |
| Inspect design ambitions | [216-function design catalogue](PRODUCTION_ROADMAP.md); not implemented/deployed capability or acceptance |

## Source-bound evidence

| Record | Observed scope and limits |
| --- | --- |
| [Core CI, images and UI](https://github.com/shah-hussain-bangash/ai-security-governance/blob/c459de06b157a643bfe34fbfb2856dee0285f9cb/projects/nexus-ai-control/evidence/forced-surface-7309990-2026-12-17/README.md) | 11 successful jobs; 92 hosted browser passes; 4 local forced-colour, 14 keyboard and 9 receiver/recovery passes; 20 inspected captures. Original skips/warnings/failures retained. |
| [Offline export verification](https://github.com/shah-hussain-bangash/ai-security-governance/blob/7d48788ec41b6bab77b14089d65c60217e8202a0/projects/nexus-ai-control/evidence/offline-portability-7309990-2026-12-17/README.md) | 4 checks: clean export/source consistency and 2 expected corruption rejections. No application execution. |
| [Single-session UI rehearsal](https://github.com/shah-hussain-bangash/ai-security-governance/blob/3118bafdcf0009baf1f2649c5158cda41a828f5e/projects/nexus-ai-control/evidence/portfolio-rehearsal-7309990-2026-12-17/README.md) | 1 automated test / 2 scenarios; real account switching and continuously running worker; exact stored MockBusiness rows/audit. 2 earlier selector failures retained; guide corrected to use request-reference filters. Four new captures; no manual conformance or fresh setup claim. |
| [Fresh local setup](https://github.com/shah-hussain-bangash/ai-security-governance/blob/621de83978ef57051ec38cdc80fd72793358930c/projects/nexus-ai-control/evidence/fresh-local-setup-7309990-2026-12-17/README.md) | 8 stages passed; pip consistency; npm audit snapshot zero findings; 14 matching assets. Local clone, not GitHub network clone. |
| [Python advisory queries](https://github.com/shah-hussain-bangash/ai-security-governance/blob/4ba6fa66da4e467e2d8022071a2dc1f8de2f7b50/projects/nexus-ai-control/evidence/python-advisories-7309990-2026-12-17/README.md) | 30 recorded Windows packages: no OSV IDs returned; separately labelled positive control detected. No install/upgrade, native/image clearance or vulnerability-free certification. |
| [Wheel publication check](https://github.com/shah-hussain-bangash/ai-security-governance/blob/79bfdb3c0ee2e148bc874cebf2ee863bb1431e5d/projects/nexus-ai-control/evidence/wheel-publication-7309990-2026-12-17/README.md) | One downloaded Windows wheel accepted by the official CLI for expected publisher; wrong repository and changed bytes rejected. Three initial import failures retained. Offline bundled roots/toolchain assumptions explicit; no earlier NEXUS wheel or native-build binding. |
| [Independently approved batches](https://github.com/shah-hussain-bangash/ai-security-governance/blob/9d65f03e8233fef863c66f63260ff143f98d8a4d/projects/nexus-ai-control/evidence/approved-burst-7309990-2026-12-17/README.md) | 2 cases, 24 synthetic purchases, stored receiver/audit assertions and lookup-only recovery. MockTransport, not representative capacity. |
| [Controlled native restart](https://github.com/shah-hussain-bangash/ai-security-governance/blob/91db73b2e9e1ce1aa00dfa2f840ae26f94ddd812/projects/nexus-ai-control/evidence/service-restart-7309990-2026-12-17/README.md) | 2 cases; completed action and pending approval preserved; 4 owned console lifetimes exited. Stub UI/mock store. |
| [Abrupt worker loss after commit](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bb83f6e99f9e277ee500c99fd7944242442e9ccf/projects/nexus-ai-control/evidence/inflight-crash-7309990-2026-12-17/README.md) | 1 case; natural lease expiry; real HTTPS POST/GET; one stored effect; exact receipt/audit. In-process API, synthetic receiver, not multi-host durability. |
| [Final-image vendor review](https://github.com/shah-hussain-bangash/ai-security-governance/blob/6d1a63b7cd799b8c4dfeb564d88a1d7f0b639935/projects/nexus-ai-control/evidence/vendor-review-7309990-2026-12-17/README.md) | 20 official pages; 59 default High matches retained; experimental package mapping unresolved. No build/rescan/installed remediation; initial timeout/extraction failure retained. |
| [Live OPA HTTP and hosted skips](https://github.com/shah-hussain-bangash/ai-security-governance/blob/b73eaadcb16cf057c98ad59659fb179812e31f12/projects/nexus-ai-control/evidence/live-opa-http-7309990-2026-12-17/README.md) | 3 local policy/admission passes; zero attempts/effects. Legacy 1.0.1 compatibility fixture. All 62 hosted skip occurrences preserved. |

The original hosted reports retain 62 skipped occurrences across 26 qualified names. A pass in another job or a separate local OPA run does not rewrite a skipped fixture/platform result. All applicable warnings and prior failures remain in their pinned records. File-hash counts are not test counts. Unsigned reports/manifests are consistency evidence, not independent attestation. Synthetic receiver observations do not establish universal exactly-once execution, accepted SLO/RPO/RTO or production acceptance.

## Decisions still required

Maintainer preservation/scope review is pending for [application draft #120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120) and [security draft #2](https://github.com/shah-hussain-bangash/ai-security-governance/pull/2). PR #115 → #116 → #118 ancestry and original #119 membership regression are preserved; recommend supersession only after that review. No older PR is closed, retargeted, approved or merged. The proposed reviewed-evidence contract remains unimplemented/design-only.

Both image candidates remain **HOLD**, findings **OPEN**, all **14 gates unaccepted**, and independent English–Arabic review **PENDING BY USER DECISION**. Human accessibility/security/native provenance, representative operations/custody and separately authorized customer/real-IdP/managed-secret/cloud/production acceptance remain pending. No reviewer is appointed/contacted, no new model sampling, merge, primary installation/schema/settings/credentials/database/service upgrade, paid resource or deployment is authorized by these records. Cloud/MLOps and System Design drafts remain local.

## Historical navigation

The [previous documentation index](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/5a6c00aaa84f95c095c991ba7ccdc26781b98af0/docs/README.md) is retained at its exact revision. Its 6a9e50b “current” labels and earlier model/image/CI observations describe those historical records. They are not the current 7309990 release source or fresh execution. Earlier immutable packets remain linked from the [prior security index](https://github.com/shah-hussain-bangash/ai-security-governance/blob/1c00aa84b69820b8e5737db17cf49d514c31238d/projects/nexus-ai-control/README.md); no original source-strict verifier, raw report, scan, model output or screenshot was relabeled.
