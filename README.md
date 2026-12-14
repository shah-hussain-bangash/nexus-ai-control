# NEXUS AI Control

**A governed execution control plane for one inspectable procurement workflow.** Authenticated requester → policy evaluation → independent approval → durable queue → current-authority checks → receiver acknowledgement and audit. Uncertain effects wait for authoritative original-operation reconciliation.

Assessed product **e2835acc22cedd68d0dd5addcfc11785fc08da57**, schema 12 / console 0.16.2. [All 11 successful CI jobs](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/49247258094) · [Exact source, dependencies, images and skips](docs/RELEASE_EVIDENCE_MAP_2026_12_14_OPERATOR_WARNING.md) · [Review status and remaining gates](docs/RELEASE_REVIEW_STATUS_2026_12_14_OPERATOR_WARNING.md) · [Case study](docs/case-study/NEXUS_AI_CONTROL_CASE_STUDY.md).

![Current light-theme uncertain-purchase warning](docs/evidence/operator-warning-e2835ac-captures-2026-12-14/operator-1440-light-unknown.png)

## One complete workflow

Requester → supplier lookup → independent workflow review → purchase policy evaluation → independent exact-request approval → queued worker → verified acknowledgement and audit. Dispatch rechecks current requester/reviewer eligibility, request fingerprint, policy, permission/tool version, destination and expiry. Earlier completed steps remain recorded if later work is rejected or cancelled.

A small durable SQL outbox keeps intent, approval, execution claims and audit inspectable. A separate worker claims queued work and fences stale completion. Strict receipt parsing distinguishes a verified effect from an uncertain response. Receiver-side deduplication and authoritative original-operation lookup are obligations of the remote contract; SQL state cannot make arbitrary external purchases universally exactly once.

React/TypeScript exposes requester, reviewer and operator states; FastAPI enforces organization/environment/document access. SQLite is the local default. PostgreSQL, OPA and a fixed HTTPS Business v1 adapter have separate tested boundaries. The broker-free outbox reduces local operational complexity without proving multi-host capacity or independent process supervision. [Architecture](docs/ENTERPRISE_ARCHITECTURE.md) · [Incident runbook](docs/operations/governed-execution-incident-runbook.md).

```mermaid
flowchart LR
  U[Authenticated requester] --> S[Supplier lookup]
  S --> W[Independent workflow review]
  W --> P[Purchase policy]
  P --> A[Independent exact-request approval]
  A --> Q[(Durable queue and audit)]
  Q --> E[Worker claim and authority recheck]
  E --> R[Receiver acknowledgement]
  R --> Q
  E --> X[Uncertain effect: authoritative lookup]
  X --> R
```

## Verified evidence and limits

- **Current UI fix:** light unknown-purchase warning heading/body improve from 1.05/1.75 to 7.78:1 at 320/1440; dark checks remain passing. Four operator cases verify separate approver/auditor denial, owner reconciliation,409 after verification and byte-identical stored synthetic effect/audit continuity. Six retained native/close-icon controls also pass. [Measurements, failures and exact protocol](docs/acceptance/OPERATOR_RECONCILIATION_2026_12_14.md).
- **Hosted regression:** all 11 jobs succeed; browser 86, frontend Node 22/24 each 219, with exact Python/PostgreSQL/Windows counts/skips and source guards in the release map. Suites overlap; no unique-operation total is inferred.
- **Current captures:** [Eight individually inspected unknown/recovered views and 14-asset receipt](docs/evidence/operator-warning-e2835ac-captures-2026-12-14/receipt.json). Recovered views show verified/reference/one attempt; lower reconciliation events are off-frame and asserted in DOM/SQL. Screenshots are not complete audit proof or full accessibility acceptance.
- **Current loopback HTTPS recovery:** [Two TLS receiver cases and six separate stale-worker cases](docs/acceptance/LOOPBACK_HTTPS_RECOVERY_2026_12_14.md) pass. The governed purchase recovers by lookup with one stored effect; a separate duplicate/conflict experiment verifies only the owned receiver contract. Certificate verification stays enabled; this is not customer sandbox or production acceptance.
- **Earlier operations:** [e15a012 source-specific setup, encrypted recovery, worker/lifecycle/restart and approved bursts](docs/RELEASE_REVIEW_STATUS_2026_12_14.md) keep their executed dates/scopes. They were not rerun by this CSS patch and do not establish production capacity/SLO/RPO/RTO.
- **Current document-backed controls:** [Fixture-only replay](docs/acceptance/AI_FIXTURE_REPLAY_2026_12_14.md) passes 36 controls and six trace bindings using canned answers, with zero actual model/network calls. Independent answer quality remains pending; this adds no model quality or latency score.
- **Document-backed AI:** [Six actual English–Arabic outputs at 1d45433](docs/acceptance/AI_REPLAY_ACCEPTANCE_2026_12_12.md), separate from fixtures. Authorized retrieval/source-linked controls have recorded boundaries; independent semantic grounding/citation/refusal/language review remains pending, with no new model run or quality score.

## Both rebuilt images remain on hold

Default: **58 High /68 Medium /14 Low /55 Negligible**. Experimental: **187 Medium /6 Low**. Each new image has its own source/digest, scan/SBOM hashes, scanner/database/date and21 governed checks. Stable advisory rows/package identities are unchanged against the previous scan, despite the newer database; this is not remediation. No suppression, accepted VEX/risk or finding closure. Qualified supported-remediation, applicability and native provenance review remain pending. [Fresh image evidence](docs/RELEASE_EVIDENCE_MAP_2026_12_14_OPERATOR_WARNING.md#fresh-images--both-adoption-hold).

[Fresh vendor-table review](docs/acceptance/DEFAULT_HIGH_VENDOR_REVIEW_2026_12_14.md) keeps all 58 High matches open: no selected Trixie fixed row identified,configured APT/native checks remain unperformed/pending,and other-suite fixed labels are not verified updates for this image. No dependency/image change or risk acceptance.

## Run in a fresh local workspace

Use a separate directory with Git, Python 3.14 and Node 22 or 24 on Windows; hosted CI also covers Python 3.12. This unmerged draft initializes synthetic schema 12 state. Keep it separate from existing-account installations.

```powershell
git clone https://github.com/shah-hussain-bangash/nexus-ai-control.git nexus-procurement-demo
cd nexus-procurement-demo
git checkout --detach e2835acc22cedd68d0dd5addcfc11785fc08da57
py -3.14 -m venv .venv
npm.cmd run setup
npm.cmd start
```

Use the loopback URL and generated local password printed by setup. Demo requester/reviewer/auditor accounts are separate synthetic identities, not real organizational IdP/MFA acceptance. Setup writes only this new checkout's backend/.env and local data. Keep the launcher open; Ctrl+C stops its owned API/worker. No paid model key/customer adapter is needed. Follow [the current five-checkpoint walkthrough](docs/FLAGSHIP_PURCHASE_WORKFLOW.md). The earlier e15a012 fresh-install record remains historical; these instructions were not freshly installed by this CSS fix.

[Coherent candidate review handoff](docs/RELEASE_REVIEW_HANDOFF_2026_12_14.md) records exact PR dependencies/overlaps, conditional older-PR dispositions, canonical PR119 guard/test preservation, clean original worker-file text compatibility, correctly scoped PR118/current CI and a pinned release manifest. This is a read-only review audit,not new product tests or merge/adoption authorization. Maintainer review is the next decision; both image holds and independent/external gates remain.

## Release decisions

Both app/security PRs remain drafts. Qualified security/native/supported remediation, independent English–Arabic reference/answer review, full manual accessibility and authorized customer sandbox/realIdP/managed-secret/cloud/production acceptance remain pending. The 216-function catalogue is design scope, not 216 delivered services; the [generated roadmap](docs/PRODUCTION_ROADMAP.md) separates source implementation from acceptance. Recommend older overlapping PR supersession only after coherent candidate review. Testing stays archived with its NEXUS-only proposal in app docs; Cloud/MLOps/System Design drafts remain local. No merge, primary schema upgrade, paid resource or deployment. Synthetic local/hosted evidence is not production acceptance.
