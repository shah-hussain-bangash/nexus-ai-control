# NEXUS AI Control

**New patch under assessment:** reconciliation now checks the stored request fingerprint before receiver lookup, rejecting changed or malformed evidence while preserving an unknown purchase outcome. Fresh source-bound CI and image assessment are pending. All `7309990` reports, scans, setup measurements and screenshots below retain their historical revision; they are not proof for this changed backend. Both images remain HOLD and all release gates remain unaccepted.

**One governed procurement workflow with current-authority dispatch and conservative recovery.** Authenticated requester → policy → independent exact-request approval → durable queue → receiver acknowledgement → audit evidence. Uncertain purchases wait for original-operation lookup.

Assessed product **7309990cb39bea01586ea3fa5651871504814d56**, tree **fadf8fcc7ac5d3411619328f1faee2bf5fbbb0b9**, schema **12** / console **0.16.2**. [Current source-bound packet](https://github.com/shah-hussain-bangash/ai-security-governance/blob/c459de06b157a643bfe34fbfb2856dee0285f9cb/projects/nexus-ai-control/evidence/forced-surface-7309990-2026-12-17/README.md) · [Fresh CI/images](https://github.com/shah-hussain-bangash/ai-security-governance/blob/c459de06b157a643bfe34fbfb2856dee0285f9cb/projects/nexus-ai-control/evidence/forced-surface-7309990-2026-12-17/ci-completion.json) · [Source/dependency/component bindings](https://github.com/shah-hussain-bangash/ai-security-governance/blob/c459de06b157a643bfe34fbfb2856dee0285f9cb/projects/nexus-ai-control/evidence/forced-surface-7309990-2026-12-17/source/binding.json). Later documentation revisions preserve the eight product subtrees and 14 selected inputs; they are not another build or scan.

**Final-image vendor status:** [17 December source-bound vendor review and retained responses](https://github.com/shah-hussain-bangash/ai-security-governance/blob/6d1a63b7cd799b8c4dfeb564d88a1d7f0b639935/projects/nexus-ai-control/evidence/vendor-review-7309990-2026-12-17/README.md) covers all 59 default High matches across 18 Debian advisories and the experimental image’s two scanner-fixed findings. Selected Trixie rows list matching version strings as vulnerable; none reports a fixed version at this observation. Ubuntu’s coreutils fix does not resolve the installed coreutils-from mapping or prove an installed/native executable fix. One initial timeout and one extraction failure are retained; final 20 pages parsed. No new build/scan/DB/installed-package or applicability verdict. Both image holds and all findings OPEN remain.

Current local operational evidence at this product revision:

- [Fresh local setup](https://github.com/shah-hussain-bangash/ai-security-governance/blob/621de83978ef57051ec38cdc80fd72793358930c/projects/nexus-ai-control/evidence/fresh-local-setup-7309990-2026-12-17/README.md): 8 stages passed, dependency consistency passed, npm snapshot reported zero findings, and 14 rebuilt assets matched. Disposable local clone, not a GitHub network clone.
- [Approved batches](https://github.com/shah-hussain-bangash/ai-security-governance/blob/9d65f03e8233fef863c66f63260ff143f98d8a4d/projects/nexus-ai-control/evidence/approved-burst-7309990-2026-12-17/README.md): 2 cases, 24 independently approved purchases, receiver/audit assertions and lookup-only lost-response recovery. In-process MockTransport; not network or sustained-load capacity.
- [Controlled native restart](https://github.com/shah-hussain-bangash/ai-security-governance/blob/91db73b2e9e1ce1aa00dfa2f840ae26f94ddd812/projects/nexus-ai-control/evidence/service-restart-7309990-2026-12-17/README.md): 2 cases preserved completed purchases and pending approvals; 4 owned console lifetimes exited with no survivors. Loopback HTTP, stub UI and mock store.
- [Abrupt worker loss after receiver commit](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bb83f6e99f9e277ee500c99fd7944242442e9ccf/projects/nexus-ai-control/evidence/inflight-crash-7309990-2026-12-17/README.md): 1 case, one verified synthetic purchase, exactly one HTTPS POST and one authoritative GET. The unmodified replacement waited for the original 60-second lease naturally; no uncertain purchase replay. Separate synthetic receiver store, in-process control API.

- [Live policy-engine HTTP](https://github.com/shah-hussain-bangash/ai-security-governance/blob/b73eaadcb16cf057c98ad59659fb179812e31f12/projects/nexus-ai-control/evidence/live-opa-http-7309990-2026-12-17/README.md): 3 current-source cases persisted allow/queued, require-approval/pending and deny/denied with matching audit, zero execution attempts/effects and owned-process teardown. Legacy OPA 1.0.1 compatibility fixture, not supported-version or production adoption approval. Original hosted skips remain unchanged.

The four pytest groups retain one existing TestClient warning each and zero failures/errors/skips. These are separate bounded local protocols; their timings do not establish representative capacity, network/full-workflow throughput or accepted SLO/RPO/RTO. All new owned state was removed. Older model/load/native/setup records retain their original sources. Both image holds and all 14 unaccepted release gates remain; synthetic local evidence is not production acceptance.

[Portfolio walkthrough](docs/PORTFOLIO_DEMO.md) · [Documentation index](docs/README.md) · [Release](docs/RELEASE_CANDIDATE_2026_12_16.md) · [Case study](docs/case-study/NEXUS_AI_CONTROL_CASE_STUDY.md) · [Review scope](docs/PROCUREMENT_REVIEW_7309990_2026_12_17.md) · [Unaccepted gates](docs/PRODUCTION_ACCEPTANCE.md) · [Incident runbook](docs/operations/governed-execution-incident-runbook.md).

![Independent review of an exact synthetic purchase](docs/evidence/forced-surface-7309990-captures-2026-12-17/keyboard-route-1440-light-business-review.png)

## Latest fix and observed checks

Dark runtime dialogs used a gradient without a solid background. Under Chromium forced-colour emulation the gradient disappeared and the page showed through behind dialog text. The initial four keyboard/motion checks passed their narrow assertions; inspected screenshots exposed the missing surface. A frozen explicit opacity regression then retained 2 dark failures/2 light passes. A one-line solid fallback now keeps the dialog opaque while allowing browser system-colour adjustment. Four final local cases and all four hosted permanent regressions pass. The first permanent regression assumed a local Chrome path and caused 4 CI setup failures before browser launch at superseded c8f6421; the report is retained. The corrected optional override supports CI’s bundled browser without weakening any opacity/focus/motion assertion. [Regression and limits](docs/acceptance/FORCED_COLOUR_DIALOG_2026_12_17.md).

| Scope | Observed | Boundary |
| --- | --- | --- |
| Python 3.14 | 2771 passed / 22 skipped; 0 failures / 0 errors | Fresh exact-source job/report; overlapping suites are not summed |
| PostgreSQL | 2752 passed / 17 skipped; 0 failures / 0 errors | Fresh exact-source job/report; overlapping suites are not summed |
| PostgreSQL recovery | 24 passed / 0 skipped; 0 failures / 0 errors | Fresh exact-source job/report; overlapping suites are not summed |
| Python 3.12 | 2771 passed / 22 skipped; 0 failures / 0 errors | Fresh exact-source job/report; overlapping suites are not summed |
| Windows process checks | 22 passed / 1 skipped; 0 failures / 0 errors | Fresh exact-source job/report; overlapping suites are not summed |
| Hosted browser | 92 passed / 0 skipped; 0 failures / 0 errors | Fresh exact-source job/report; overlapping suites are not summed |
| Node 22/24 | 219 passes each; 0 failures/skips/cancel/todo | Actual successful npm install/test/build job logs |
| Guarded local UI | 4 forced-colour +14 keyboard passes, 0 failures/errors/skips | Different bounded protocols; not 18 independently accepted workflows |
| Local receiver/recovery | 9 passes, 0 failures/errors/skips | 2 TLS +4 negative-lookup +3 encrypted-copy cases; existing TestClient warning |
| [Python advisory queries](https://github.com/shah-hussain-bangash/ai-security-governance/blob/4ba6fa66da4e467e2d8022071a2dc1f8de2f7b50/projects/nexus-ai-control/evidence/python-advisories-7309990-2026-12-17/README.md) | 30 recorded Windows package versions; 0 OSV IDs returned; positive-control query detected | OSV service snapshot only; no native/image clearance or vulnerability-free claim |
| [Wheel publication check](https://github.com/shah-hussain-bangash/ai-security-governance/blob/79bfdb3c0ee2e148bc874cebf2ee863bb1431e5d/projects/nexus-ai-control/evidence/wheel-publication-7309990-2026-12-17/README.md) | 3 final criteria met, including 2 expected rejections; initial 3 harness import failures retained | Publication attestation only; bundled offline roots and verifier assumptions; no installed NEXUS wheel/native-build acceptance |
| Final screenshots | 20 inspected raw synthetic captures | 12 normal and 8 forced-colour frames at 320/1440; bounded viewport/scroll |

CI 49985034481 has 11 successful jobs, 11 agreeing source guards and 7 verified artifact-ZIP digests. Baseline failures, earlier CI setup failures, original skips and warnings remain recorded.

## Architecture and trade-offs

FastAPI enforces workspace/environment/document authority. React/TypeScript serves requester, reviewer and operator views. A SQL outbox stores exact intent, policy/approval identity, claims and audit; the separate worker fences stale completion. Current requester/reviewer eligibility, environment, agent/grant/tool version, policy, destination, fingerprint and expiry are checked through dispatch authorization commit. Later revocation cannot undo a sent purchase. Dispatch connector invocation is outside SQL; reconciliation can hold authenticated workspace admission while awaiting lookup. SQLite is the local default; fresh hosted PostgreSQL checks retain their separate scope.

Receiver stable operation identity, idempotency/conflict handling and authoritative scoped lookup are adapter obligations. A missing or uncertain lookup does not authorize automatic purchase replay. Actual stored effects/audit are asserted in the synthetic receiver tests; SQL durability alone does not establish universal exactly-once effects. Optional fixture signatures authenticate bounded audit metadata, not arguments, fingerprints, audit detail or receipt contents, and do not establish organizational trust or pre-export immutability.

The 216-function catalogue remains **design scope**. The proposed reviewed-evidence contract has no implemented integration. Generated source-readiness metadata is not release acceptance.

## Document-backed AI

The last six actual local-model calls/36 controls and separate canned fixtures were measured at **389e63ae15800f92ec19ced5c36a725ebc5514cb**. [Original answers, usage/latency and pending forms](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bcfe2ef0d89e34b3ef0b9f251c221181abf0a782/projects/nexus-ai-control/evidence/dispatch-envelope-389e63a-2026-12-16/model/measurement-summary.json). Backend runtime/dependency identity is preserved in the new source bindings; this is not another model run, current-source quality/latency score or independent review. Reference/answer labels, reviewer and semantic scores stay null. No further model sampling was performed. Authorized retrieval/source-withholding remain implemented; model text cannot approve a purchase or automatically bind citations into its fingerprint.

## Isolated local setup

Use the [guarded disposable setup guide](docs/LOCAL_PILOT_ACCEPTANCE.md#guarded-disposable-rehearsal) for the pinned product revision. It uses a new directory, child-process settings, private local caches and an available loopback port. Keep generated credentials private and use a dedicated demo browser profile. [Five-minute evidence tour and optional manual rehearsal](docs/PORTFOLIO_DEMO.md) cover request, independent review, execution and uncertainty recovery.

The [exact guarded recipe](https://github.com/shah-hussain-bangash/ai-security-governance/blob/adfd1fb02990257d96e74999a74627d309296ae9/projects/nexus-ai-control/evidence/github-recipe-7309990-2026-12-17/README.md) completed a fresh GitHub clone, setup/build, schema-12 launch, independently approved API purchase and owned shutdown in 132.579s. It recorded one stored synthetic result/call, six exited process handles, pip consistency and 14 matching rebuilt assets. The prior eight-stage local-clone record and separate browser rehearsal retain their own scopes; this is not one manual fresh-setup-plus-UI acceptance run. No paid model key or customer adapter is required for the synthetic walkthrough.

## Release decision

- **default** build receipt **sha256:93e1f2cfb9389244341a4957f06f6c4454fc05a6390b09b661f8bcb6b9da8d20**; 59 High, 14 Low, 68 Medium, 55 Negligible, 6 Unknown. Scan 2026-12-17T05:38:28.360913321Z. **HOLD; all findings OPEN.**
- **experimental** build receipt **sha256:54dfa4e2c83c483858e3a372ef60d41c6daccec7d2c0cf96134dcedf6242436f**; 6 Low, 190 Medium. Scan 2026-12-17T05:40:25.87557425Z. **HOLD; all findings OPEN.**

Full image identities, scanner/database versions/dates and native-build limitations are in the current packet. Earlier scans are not carried forward as new-source proof.

All 14 release gates remain unaccepted with no reviewers/signoffs. Both image adoption decisions remain HOLD and all findings OPEN. Independent English–Arabic/reference/answer review remains PENDING BY USER DECISION; no reviewer is appointed or contacted. Human/AT accessibility, independent security/native provenance, representative capacity/fairness/recovery objectives, key custody/off-host recovery and separately authorized customer/real-IdP/managed-secret/cloud/production acceptance remain pending. No merge, primary upgrade, paid resource or deployment. Testing stays archived with its NEXUS-only proposal in app docs; Cloud/MLOps and System Design drafts stay local. Synthetic local/hosted evidence is not production acceptance.

Next: maintainer preservation/scope review of [draft app PR #120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120) with [security PR #2](https://github.com/shah-hussain-bangash/ai-security-governance/pull/2),then conditional supersession of #115/#116/#118/#119. No closure, retarget, assignment, approval or merge is performed here.
