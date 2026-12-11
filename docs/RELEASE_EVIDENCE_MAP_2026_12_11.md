# Release evidence map — 11 December 2026

**Assessed application b676f65654c2c2e881230622f9043b797e005767, schema 12, console 0.16.2.** Actual hosted checkout `a8da6a055f326c37ed4b08dc1afd38f82c9c6ac9` shares tree `0a660dc4e77a9dc2e84ca050074146264d369ca6` with the application commit. Subsequent documentation/evidence commits are not a new runtime/image assessment. [All 11 CI jobs passed](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48721936306) · [Raw completion, exact skips and image identities](https://github.com/shah-hussain-bangash/ai-security-governance/blob/2cedc31693a5eec79373b82572e087b105db063c/projects/nexus-ai-control/evidence/receipt-json-b676f65-2026-12-11/ci-completion.json).

The Business v1 adapter now rejects ambiguous acknowledgement/lookup JSON using the existing strict UTF-8, unique-key, finite-number and depth decoder. A committed synthetic purchase with an invalid receipt stays unknown until a valid authoritative GET; no automatic write replay. [Fix, 13 pre-fix failures and 62 targeted post-fix passes](https://github.com/shah-hussain-bangash/ai-security-governance/blob/2cedc31693a5eec79373b82572e087b105db063c/projects/nexus-ai-control/evidence/receipt-json-b676f65-2026-12-11/README.md) · [18-group current workflow assertion map](https://github.com/shah-hussain-bangash/ai-security-governance/blob/2cedc31693a5eec79373b82572e087b105db063c/projects/nexus-ai-control/evidence/receipt-json-b676f65-2026-12-11/procurement-workflow-ci-map.json).

| Hosted report | Passed | Skipped | Failures/errors |
| --- | ---: | ---: | --- |
| backend-tests-3.14/test-results.xml | 2750 | 22 | 0/0 |
| postgresql-tests/postgresql-ci-results.xml | 2731 | 17 | 0/0 |
| postgresql-tests/postgresql-recovery-ci-results.xml | 24 | 0 | 0/0 |
| browser-tests/browser-results.xml | 27 | 0 | 0/0 |
| windows-local-tests/windows-local-results.xml | 22 | 1 | 0/0 |
| backend-tests-3.12/test-results.xml | 2750 | 22 | 0/0 |

Suites overlap. All 15 new receipt cases passed in both Python suites and the main PostgreSQL suite. Other platform checks retain their own scope; skips are not acceptance.

| Image | Recorded build identifier | Fresh findings |
| --- | --- | --- |
| default | `sha256:aabaf923431eac1d3f4fd7417be0d4ef4d25ab899730aafb94a204adb2abac82` | `{"High": 57, "Low": 12, "Medium": 68, "Negligible": 55}` |
| experimental | `sha256:b19ba298aea256e395436a5a63499b505331468d5a2c4bebcb18c3b5af4ddfd4` | `{"Low": 6, "Medium": 180}` |

Both images were rebuilt/scanned for this source; exact raw SBOM/scan/archive hashes, distinct config/manifest/repository fields, Syft/Grype versions and database build date are retained in the linked completion receipt. Grype 0.122.1 used the recorded v6.1.10 database built 10 December; a fresh scan is not a freshly rebuilt database claim. Passing fail-on-Critical is not risk acceptance. Default High findings remain open; experimental adoption remains HOLD.

The experimental image has 66 freshly collected selected native files with installed RECORD comparisons and 39 encrypted synthetic recovery steps. No new independent publisher verification or exact compiler/header provenance was completed. The [409cf90 publisher/vendor/file review](RELEASE_EVIDENCE_MAP_2026_12_10.md) remains historical and is not current-image proof.

**Fresh production-built UI:** [receipt, build/browser logs and 24 sanitized captures](evidence/receipt-json-b676f65-captures-2026-12-11/receipt.json) bind this exact committed source. All 11 selected capture checks passed, zero failures/errors/skips; hosted browser also passed 27 cases. Checks overlap. Requester/reviewer/operator, keyboard/focus, light/dark contrast, narrow layout and controlled owned-worker replacement were exercised. Actual screen-reader/device/RTL acceptance remains pending. Two captures were visually inspected during this follow-up; this is not manual inspection of every screen/state.

**Current bounded local workload:** [two single-run points and raw receipts](https://github.com/shah-hussain-bangash/ai-security-governance/blob/2cedc31693a5eec79373b82572e087b105db063c/projects/nexus-ai-control/evidence/receipt-json-b676f65-2026-12-11/bounded-workload-summary.json) measured 32 actions/four workers in 1.248 s (end-to-end p95 750.950 ms) and 64/eight in 2.846 s (p95 1634.244 ms), with zero timed errors and disposable cleanup. Timed purchases are below the approval threshold and use the mock connector, not the HTTP decoder or independent-review latency. API admission precedes a deliberate queue hold and worker drain. The script bounds are not a measured safe capacity limit; no scaling/causal claim from two single runs. Separate fault probes preserved 33/33 and 65/65 effects across reconciliation.

Historical actual model calls and the four-case English/Arabic review packet retain their earlier source/measurement scope. No new model run, quality label, representative capacity test, real IdP/customer sandbox, managed-secret/cloud or production acceptance. [Bilingual review packet](evidence/bilingual-review-packet-2026-12-11/README.md) remains unfilled and unauthenticated. [Staging record](acceptance/STAGING_ACCEPTANCE_RECORD.md) remains pending.

**Adoption HOLD.** Next gates are independent applicability/native review and supported image remediation, qualified bilingual/accessibility review, then explicitly authorized external acceptance. [Case study](case-study/NEXUS_AI_CONTROL_CASE_STUDY.md) · [Application draft PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120) · [Security draft PR2](https://github.com/shah-hussain-bangash/ai-security-governance/pull/2). No merge, primary upgrade, deployment or paid resource. Testing remains archived; its NEXUS-only update stays a labeled draft here. Cloud/MLOps and System Design drafts remain local.
