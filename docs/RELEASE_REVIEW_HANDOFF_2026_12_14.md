# Procurement release review handoff

Assessed product **e2835acc22cedd68d0dd5addcfc11785fc08da57**, full tree **cb643b5871c9ed2a53bc13d821db45776c39bace**, schema **12**, console **0.16.2**. Main at review is **1497dbc58aa9e571400b753679ba149e14e9ec54**. This is a reviewer handoff, not merge authorization, image adoption, a signed release or production acceptance. The pinned documentation snapshot is **425e98e9aa98b50e7da739e7b00ebe6f4bbb5b43** and security-evidence snapshot **61ab5a8be262bb96290cf7e308deb9ec05e601bf**; later handoff documentation preserves product inputs.

## Next required decision

**Maintainer review of draft PR120 as the single coherent integration candidate.** Confirm preservation and scope before deciding the older PR dispositions below. This handoff makes that decision reviewable; it does not approve/merge/close a PR or appoint an independent reviewer. Default and experimental image adoption remain separate **HOLD** decisions.

## Dependency and disposition matrix

| PR | Exact head | Declared base | Changed paths against that base | Observed state | Preservation in product |
| --- | --- | --- | ---: | --- | --- |
| [#115](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/115) | `c0dd93040204119af3904840230f1e43068b8dd3` | main | 24 | Open / ready for review | Ancestor preserved in product |
| [#116](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/116) | `4e42cadb8219655db92ef929a462491f11832a0f` | #115 | 24 | Open / draft | Ancestor preserved in product |
| [#118](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/118) | `624c4108751a5996d9b862e213bf625ebe1294a1` | #116 | 14 | Open / draft | Ancestor preserved in product |
| [#119](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/119) | `d721c21f68a4d148bdca31da25226b69a7311c3b` | main | 2 | Open / draft | Guard/test ported; original commit is not an ancestor |

Counts refer to each PR's declared base, not unique changes, delivered functions or business operations. [Full path/status and overlap matrix](https://github.com/shah-hussain-bangash/ai-security-governance/blob/8b7e043af400188ae332f35eeabd85c902e5f6a0/projects/nexus-ai-control/evidence/release-review-e2835ac-2026-12-14/analysis.json) · [observed GitHub metadata](https://github.com/shah-hussain-bangash/ai-security-governance/blob/8b7e043af400188ae332f35eeabd85c902e5f6a0/projects/nexus-ai-control/evidence/release-review-e2835ac-2026-12-14/pr-snapshot.json). All four remain open/unmerged; PR115 is ready for review, while PR116/118/119 and the candidate remain drafts. No state changed here.

PR115 supplies recovered-execution fencing and operational/image evidence; PR116 adds authentication/XML/runtime hardening on that stack; PR118 adds governed procurement/effect/recovery/browser evidence on PR116. PR119 was separately based on main and adds current-reviewer eligibility at dispatch. Current candidate preserves all three stack heads by ancestry and ports PR119's guard/test. Ancestry is not proof that every later edit is semantically unchanged; review the current source-bound regression results and subsequent changes.

Recommended disposition after coherent preservation/CI review: mark **PR115, PR116, PR118 and PR119 superseded by PR120**, retaining their historical source/CI/evidence links. This is a recommendation only, conditional on maintainer review. It is not a reason to merge the older stack first or to treat an old scan as current proof. Keep both current app/security reviews as drafts until the owner makes their review decision; no merge/closure/adoption is authorized by this document.

## Compatibility actually checked

- PR115/116 overlap in .github/workflows/ci.yml. PR115/118 overlap in README.md and the incident runbook. PR115/119 overlap in backend/nexus/worker.py. There is no direct changed-path overlap between PR118 and PR119, but PR118 inherits the PR115 worker change; direct file intersections alone do not establish stack compatibility.
- A read-only three-way **worker-file** check uses main as base, original PR118 stack as one input and original main-based PR119 as the other. git merge-file -p --diff3 returns **0**, no conflict regions. PR119's added regression path does not exist in the PR118 stack. Input/output hashes and exact source snapshots are retained. These are task-owned text files/stdout; no Git branch, index, reference or repository file is merged or changed.
- At current product e2835ac, the two reviewer lookup/eligibility assignments inside the require_approval dispatch block have the same canonical AST as original PR119. The canonical regression file is byte-identical after line-ending normalization. Original remote file content is bound to its Git blob SHA and exact PR119 revision. [Original files](https://github.com/shah-hussain-bangash/ai-security-governance/blob/8b7e043af400188ae332f35eeabd85c902e5f6a0/projects/nexus-ai-control/evidence/release-review-e2835ac-2026-12-14/pr119-original-files.json).
- Existing source-bound Python 3.14 JUnit has both original reviewer-deactivation/permission cases passed and all **11** extended dispatch-revalidation variants passed: expiry, payload, policy, grant, tool status/version, reviewer inactive/permission/membership/missing and self-review. These are bindings to the existing report, not new runs or 13 unique business operations. They do not prove arbitrary race-free revocation: a later revocation cannot undo an already-sent effect after the persisted dispatch cutoff.

The worker-file text check is not a full-stack semantic merge, new runtime test or independent security verdict. Current integration is already represented by PR120 and its exact-source CI; do not replace its worker with the older text-comparison output. [Read-only verifier](https://github.com/shah-hussain-bangash/ai-security-governance/blob/8b7e043af400188ae332f35eeabd85c902e5f6a0/projects/nexus-ai-control/evidence/release-review-e2835ac-2026-12-14/verify.py) recomputes graph/path/guard/blob/text/result bindings from pinned local inputs without network access, test execution or repository mutation.

## CI wording and source boundaries

Fresh metadata confirms **CI 47774681432**, source **624c4108751a5996d9b862e213bf625ebe1294a1**, completed successfully with all **11** jobs. PR118's description already states that historical success and records actual checkout **1935cc4c96b16114d6fc264a7c1752558860744e**, tree **be3d21310e5e4f5ceac9f9eede16bac04881c849**, equal to its head. Its earlier pending-CI wording has already been corrected; no further edit or transfer of those results is needed. This audit rechecks status/head/jobs, not every historical log/archive.

The current product has a different exact record: **CI 49247258094**, source **e2835acc22cedd68d0dd5addcfc11785fc08da57**, all **11** jobs successful. Retained actual checkout **7fba6638e82ddb794257f024bade684b63bbb1bb** has tree **cb643b5871c9ed2a53bc13d821db45776c39bace**. Job IDs match all 11 retained source guards; seven archive hashes were verified in the original collection. [Fresh metadata for both runs](https://github.com/shah-hussain-bangash/ai-security-governance/blob/8b7e043af400188ae332f35eeabd85c902e5f6a0/projects/nexus-ai-control/evidence/release-review-e2835ac-2026-12-14/live-ci.json) · [retained current source guards/reports/image identities](https://github.com/shah-hussain-bangash/ai-security-governance/blob/8b7e043af400188ae332f35eeabd85c902e5f6a0/projects/nexus-ai-control/evidence/release-review-e2835ac-2026-12-14/source-ci.json). No job rerun, log/archive redownload, image build/scan or model call occurred in this handoff audit. Historical source-specific successes are not current-product tests or production acceptance.

## Pinned release bill of materials and gates

[Release manifest](https://github.com/shah-hussain-bangash/ai-security-governance/blob/8b7e043af400188ae332f35eeabd85c902e5f6a0/projects/nexus-ai-control/evidence/release-review-e2835ac-2026-12-14/release-manifest.json) records source/tree/schema/console, five product/build subtree identities, dependency/lock input hashes, current CI identity and distinct image receipt/config/manifest/scan/SBOM/scanner/database/date records. It points to three immutable current-source packets: UI/CI/fresh images, fixture-only document-answer controls, and local HTTPS/separate stale-claim protocols. Their counts overlap; actual six English–Arabic model outputs remain historical at 1d45433 with independent references/answer review pending, not new model results. This manifest is not a substitute for the retained SBOMs, native provenance or institutional approval.

| Gate | Status | Required evidence/decision |
| --- | --- | --- |
| Coherent candidate review | PENDING | Maintainer preservation/scope review of PR120 and evidence PR2, then older-PR disposition decision |
| Default image | HOLD | 58 High / 68 Medium / 14 Low / 55 Negligible; qualified supported-remediation/applicability/native provenance review |
| Experimental image | HOLD | 187 Medium / 6 Low; separate experimental candidate, not an accepted replacement |
| Independent English–Arabic reference/answer review | PENDING by user decision | No qualified reviewer/labels or semantic grounding/citation/refusal/language scores supplied |
| Full accessibility | PENDING | Actual screen-reader/reading/announcements, full focus/native fields/contrast/device/zoom/RTL and qualified review |
| Representative operations and external acceptance | PENDING / NOT PERFORMED | Authorized representative workload/backup/secret/cutover/SLO/RPO/RTO, customer sandbox, real IdP/MFA, managed secret, cloud and production acceptance |

All findings remain OPEN; no suppression, accepted VEX/risk or gate closure is proposed. A passing scan policy or synthetic protocol does not grant image or production adoption. The 216-function catalogue is design scope. The generated roadmap is unchanged and does not appoint an approver. Testing stays archived with its NEXUS-only proposal in app docs; Cloud/MLOps/System Design drafts stay local. Primary installation/schema/state/settings/credentials/services and both main branches are preserved. No merge, primary upgrade, paid resource or deployment. Synthetic local/hosted acceptance is not production acceptance.

[Current detailed release map](RELEASE_EVIDENCE_MAP_2026_12_14_OPERATOR_WARNING.md) · [Current acceptance ledger](RELEASE_REVIEW_STATUS_2026_12_14_OPERATOR_WARNING.md) · [Workflow](FLAGSHIP_PURCHASE_WORKFLOW.md).
