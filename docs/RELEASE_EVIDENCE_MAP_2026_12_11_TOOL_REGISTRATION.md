> **Historical release snapshot.** For the active candidate, use the [current release entry](RELEASE_CANDIDATE_2026_12_16.md) and [review map](PROCUREMENT_REVIEW_MAP_2026_12_17.md). Older uses of “current” below belong to their recorded revision/date. This annotation does not rerun, relabel or replace any earlier result or acceptance decision.

---

# Current release evidence — tool registration dispatch fix

**Current release role superseded:** [76255f28b16475fdd494cb01539d8ca243ada7ce supplier-layout evidence](RELEASE_EVIDENCE_MAP_2026_12_11_SUPPLIER_LAYOUT.md) is current. This page retains the earlier b9570b0 source/image scope.

**Assessed application `b9570b05651f92b33231c5969d42b7cf3a996cdc`, schema 12, console 0.16.2.** Hosted checkout `af22dbf72f41d182135a34038a8f70ee99ad5d1f` shares tree `168ba6a95d0bfc7d3a67c06daeef0420033ce1aa` with the assessed source. [All eleven CI jobs passed](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48744642538); later documentation/evidence commits are not newly assessed runtime images. [Immutable complete receipt](https://github.com/shah-hussain-bangash/ai-security-governance/blob/6fee8891eea5047d9e6515a00310440cc01536a9/projects/nexus-ai-control/evidence/tool-registration-b9570b0-2026-12-11/ci-completion.json).

The worker now checks current scoped validated tool status and reviewed version before dispatch. Two new fixture cases reproduced one synthetic purchase with the old worker; both now preserve zero receiver effects. [Local reproducer, source hashes and 128 focused passes](https://github.com/shah-hussain-bangash/ai-security-governance/blob/6fee8891eea5047d9e6515a00310440cc01536a9/projects/nexus-ai-control/evidence/tool-registration-b9570b0-2026-12-11/local-validation.json). Eleven dispatch-revalidation variants cover payload/policy/grant/expiry/tool/current-reviewer changes. [Current 18-group workflow map](https://github.com/shah-hussain-bangash/ai-security-governance/blob/6fee8891eea5047d9e6515a00310440cc01536a9/projects/nexus-ai-control/evidence/tool-registration-b9570b0-2026-12-11/procurement-workflow-ci-map.json).

| Hosted report | Passed | Skipped | Failure/error |
| --- | ---: | ---: | --- |
| backend-tests-3.12/test-results.xml | 2752 | 22 | 0/0 |
| backend-tests-3.14/test-results.xml | 2752 | 22 | 0/0 |
| postgresql-tests/postgresql-ci-results.xml | 2733 | 17 | 0/0 |
| postgresql-tests/postgresql-recovery-ci-results.xml | 24 | 0 | 0/0 |
| windows-local-tests/windows-local-results.xml | 22 | 1 | 0/0 |
| browser-tests/browser-results.xml | 27 | 0 | 0/0 |

Suites overlap. Both new tool-registration cases and all fifteen retained receipt cases pass in each Python suite and PostgreSQL main. Seven ZIP hashes and all eleven source-log identities were independently checked. Raw reports retain exact skips; no skipped external check is called accepted.

| Image | Recorded build identifier | Findings |
| --- | --- | --- |
| default | `sha256:c2c95918e8746e892a32f3b89827b66f3efee2b06af7c9df8aaeea168842167e` | `{"High": 58, "Low": 12, "Medium": 68, "Negligible": 55}` |
| experimental | `sha256:cb021c41f945f336afe24cad37937378f51d6fc7a240eb263c4fee6925e01b20` | `{"Low": 6, "Medium": 188}` |

Raw receipts keep build/config/manifest/repository fields separate. Scans ran at `2026-12-11T08:27:23.958374212Z` and `2026-12-11T08:28:22.632236791Z` with Syft 1.57.2, Grype 0.122.1 and database v6.1.10 built `2026-12-11T06:24:32Z`. No registry deployment is claimed. [Fresh scan differences](https://github.com/shah-hussain-bangash/ai-security-governance/blob/6fee8891eea5047d9e6515a00310440cc01536a9/projects/nexus-ai-control/evidence/tool-registration-b9570b0-2026-12-11/scan-delta.json) and [five official vendor-page receipts](https://github.com/shah-hussain-bangash/ai-security-governance/blob/6fee8891eea5047d9e6515a00310440cc01536a9/projects/nexus-ai-control/evidence/tool-registration-b9570b0-2026-12-11/new-row-vendor-status.json) retain source dates/hashes. Debian's selected Perl source remains vulnerable; Ubuntu's three glibc advisories need evaluation. Rust 35371 is no longer in this scan and has a vendor not-affected status; this is not a project suppression or independent security acceptance. No supported drop-in upgrade or configured APT candidate is verified.

Experimental native scope: 66 selected files matching installed RECORD and 39 encrypted synthetic recovery checks. [Fresh explicit identity/path/size/hash correlations](https://github.com/shah-hussain-bangash/ai-security-governance/blob/6fee8891eea5047d9e6515a00310440cc01536a9/projects/nexus-ai-control/evidence/tool-registration-b9570b0-2026-12-11/immutable-artifact-rebinding.json) link 66 files to prior wheel bytes, 50 to the earlier expected-publisher verification and eight catalog payloads to four earlier signed archives. Original verification dates and trust limits remain; no new online cryptographic/revocation check or old scan transfer. Compiler/header/native-build inputs, full OS/CPython provenance and independent applicability remain open. Both images HOLD; Critical-only pass is not risk acceptance.

[Fresh production-built UI receipt and 24 sanitized captures](evidence/tool-registration-b9570b0-captures-2026-12-11/receipt.json): eleven selected checks passed, overlapping hosted browser. Dependencies reused, not freshly installed. Four selected images visually inspected. The collapsed supplier-select value clips at 390px in the inspected capture; narrow-layout review remains open alongside screen-reader/device/RTL acceptance. [Fresh workload scope and receipts](https://github.com/shah-hussain-bangash/ai-security-governance/blob/6fee8891eea5047d9e6515a00310440cc01536a9/projects/nexus-ai-control/evidence/tool-registration-b9570b0-2026-12-11/bounded-workload-summary.json): 32/four workers in 1.467 s, e2e p95 977.061 ms; 64/eight in 3.051 s, p95 1924.726 ms. Zero timed/sampling errors and cleanup passed. Mock purchases below approval threshold, deliberate admission/queue/drain, in-process SQLite, no host isolation; no causal scaling or safe capacity claim.

Exact-source PostgreSQL recovery, native Windows graceful shutdown and browser controlled worker replacement retain their distinct test scopes. Neither arbitrary customer backup nor abrupt-crash/cutover acceptance follows. No measured production RPO/RTO. Historical actual-model six-case traces/protocol/review worksheets remain bound to b676f65 and were not rerun; no independent quality score. Qualified English–Arabic review stays pending per user instruction. [Historical evidence map](RELEASE_EVIDENCE_MAP_2026_12_11.md) preserves earlier raw facts and proposals.

**Unresolved release gates:** independent security/applicability/native review and supported remediation, qualified bilingual/accessibility review, and explicitly authorized customer sandbox, real IdP, managed-secret, cloud, representative operations/load and production acceptance. Both review PRs remain drafts. Testing remains archived with a labeled NEXUS-only update here; Cloud/MLOps and System Design drafts remain local. No main merge, primary schema/environment/credential/data/service change, deployment or paid resource. Synthetic local/hosted evidence is not production acceptance.
