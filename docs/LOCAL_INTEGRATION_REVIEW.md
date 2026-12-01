# Local pilot integration review — 1 December 2026

This candidate combines preserved local development source `f7b90590df8b4f3a9f07a9c33dc3539d7f5542b4` with published main `573a059b0f2d5390cf6b7659c9306c0c9a7fb948`. The common ancestor is `c89707b7812c9d92ee3de93d2c2863921b1955bd`. It is a proposed integration, not a merged release or production acceptance.

The tested checkout remains at f7b9059 with its ignored synthetic runtime state. Its Git history was backed up locally. The original Cursor checkout's two existing dashboard modifications are preserved. All conflict resolution and CI changes live in a separate integration checkout/branch.

## Source differences and resolution

- PR #103 head is `2ef0aaacf7cc37b77dde8eafd09086f24d80bc5c`. The tested source contains 25 later commits affecting 149 files (13,266 additions / 104 deletions), decomposed below without rewriting their history.
- Main has 10 additional commits absent from f7b9059, including the Chromium approval journey, real HTTPS synthetic business sandbox tests, staging preflight, Compose validation, container smoke/SBOM/scan evidence and the injected-runtime-secret CLI-init fix. These are preserved; the tested branch is not used to replace main's tree.
- The only merge conflict was README content. Both the published demo/case-study links and current development/acceptance guides were retained. The current schema label was corrected from 11 to 12; older screenshots remain explicitly historical.
- CI retains the published checks and adds Python 3.12/3.14 backend and Node 22/24 frontend matrices. Test artifacts have distinct names; jobs record their checked-out commit and tree. No test was removed to make integration green.
- No credentials, private environment files, database contents or local operations/design drafts are part of the Git diff. Cloud deployment and live access changes remain deferred.

## Review sequence after PR #103

The first seven draft PRs are contiguous review slices of the 25 local commits. Each base is the previous slice's exact head; the seventh slice is exactly f7b9059. Two focused integration repairs follow. Intermediate heads are not interchangeable with the previously tested final tree.

| Order | PR | Commits | Exact head | Scope |
| --- | --- | ---: | --- | --- |
| 1 | [#104](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/104) | 1 | `a73030db222a491582883ac9d82c41ace58bcae0` | Owner-defined model cost groups |
| 2 | [#105](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/105) | 1 | `86d0d114ace750ca02e80ae8e190230f9aac4cdf` | Bounded XLSX intake |
| 3 | [#106](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/106) | 7 | `bc3f34e94c79240db384d8d537597be0e412effe` | Monitoring, retention, notification intents/reviews, objectives and lifecycle guards |
| 4 | [#107](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/107) | 3 | `b0b5788b95676be9a4d815c65bc544ec9b59d83b` | Human model proposals, literal text intake and answer reviews |
| 5 | [#108](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/108) | 3 | `cc250381e68eca4c904bdd2c1e328cdb0d389644` | Reviewed policy promotion and fixed-scope metrics |
| 6 | [#109](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/109) | 7 | `06e35bbfa8fae7854a5d1424f6fa169b1263a29a` | Provider contracts, response validation and admission guards |
| 7 | [#110](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/110) | 3 | `f7b90590df8b4f3a9f07a9c33dc3539d7f5542b4` | Proposal origin, evidence binding and stale-review lifecycle |
| 8 | [#112](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/112) | 1 | `68d755f910ec2ad02e80f93239516c27abb6cf09` | Repair synthetic inference drill isolation after secret-loader refactor |
| 9 | [#113](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/113) | 1 | `b66197eebc7fbc5ed3b30901acd3e7ffd354090a` | Upgrade pinned PyJWT to maintainer-patched 2.14.0 |

Earlier dependency chain: #83 is the local-pilot foundation, #84–#103 extend that foundation in their existing order. Those PR branches are preserved. In particular, #83's branch is the base of #84; moving it to the complete candidate would collapse #84's review diff. A separate `codex/local-pilot-integration-20261201` branch therefore targets main for combined acceptance. The separate integration PR is the proposed merge gate; review slices are decomposition, not instructions to merge a large dependency chain blindly.

Review the existing foundation and #84–#103, then #104–#110, #112 and #113, then the combined integration diff against current main. Approval is required before merging the combined candidate. Any base/head change requires rechecking the exact proposed source and its CI; a green intermediate run does not establish final integration acceptance.

## Evidence and acceptance boundaries

The initial combined candidate `d90567c569d056ce609b8df2bdd09105b837e5ff` reproduced failures in the synthetic inference drill: it patched the removed `inference.os` attribute instead of the current credential loader. PR #112 repairs the disposable drill and its restoration assertions, verifies that mock traffic uses only the disposable credential, and adds a mounted-credential sentinel to the operator-preservation regression. Production inference/permission code is unchanged by this repair. Ten drill checks passed; the strengthened preservation check plus secret-input suite passed 20 checks with one Windows symlink-permission skip. The full initial run is retained separately; those results must not be attributed to this repaired candidate.

The rebuilt intermediate candidate `1a2c5d5711b89ee99645a807fd3c92485ab65ab5` exposed the previously open PyJWT remediation through its report-only image scan: one Critical and 88 High scanner matches, with PyJWT 2.13.0 affected by maintainer advisories. PR #113 upgrades the pin to 2.14.0. A separate fresh Python 3.14.8 environment passed dependency validation and 118 OIDC, workload-token, identity, session and membership checks (48.991 seconds; no skips/failures). The original tested environment was preserved. Rebuilt-image inventory and absence of the known PyJWT advisories must be verified against this final candidate; other operating-system findings are not silently accepted or declared fixed. See [image triage](acceptance/IMAGE_VULNERABILITY_TRIAGE.md).

Historical local acceptance at f7b9059 used Windows, Python 3.14.8, Node 24.21.0 and Chrome 158.0.8127.37. It recorded 252 scoped backend checks passed / 2 skipped, 16 durable checks passed, 5 supplemental checks passed, 206 frontend checks passed and 26 native recovery checks passed. This is historical evidence for that exact source, not the combined candidate's test result.

Candidate CI must separately cover full SQLite backend suites on Python 3.12 and 3.14, Windows native shutdown, Node 22 and 24 frontend tests/build, independent Chromium approval, synthetic HTTPS/business boundaries through backend tests, OPA, PostgreSQL/recovery, Compose structure and container smoke/SBOM/scan artifacts. A successful scan step does not mean every vulnerability is resolved; examine the actual report and preserve its risk/triage boundary. Optional-service skips must be recorded from artifacts, not counted as passes.

Workflow runs record exact tested checkout identity; PR merge-ref SHA may differ from head SHA, so compare trees when mapping evidence. Matching acceptance/security/testing receipts must record final head, tested checkout tree and workflow links. Final merged-main verification is a separate step after explicit approval, not a claim made by this pending integration document.

No production customer, live identity provider/model, cloud deployment, paid infrastructure or original app database participates. Cloud/MLOps and System Design drafts remain local. The milestone remains open until review, exact-revision CI, merge approval and final merged-revision checks are complete.
