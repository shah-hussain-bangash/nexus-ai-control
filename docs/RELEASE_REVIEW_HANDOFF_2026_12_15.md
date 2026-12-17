> **Historical release snapshot.** For the active candidate, use the [current release entry](RELEASE_CANDIDATE_2026_12_16.md) and [review map](PROCUREMENT_REVIEW_MAP_2026_12_17.md). Older uses of “current” below belong to their recorded revision/date. This annotation does not rerun, relabel or replace any earlier result or acceptance decision.

---

# Current procurement release review handoff

**Current source is803f7fd:** [16 December source-bound release and acceptance](RELEASE_CANDIDATE_2026_12_16.md). This document below retains historical observations at their explicitly executed revisions; older current/assessed wording is not a current-source claim. New dispatch fix, CI/images, UI/operations and six actual model outputs have their own fresh evidence. Both images HOLD and independent review pending.

Assessed product **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, full tree **64aa045abbedf0624efa37441db7382c0135002f**, schema **12** / console **0.16.2**. Current-source CI actual checkout **16869acc6e3b329f461dc1aab02c24a7fb3d3795** has that same tree. Original compatibility audit documentation snapshot **edca02373e90dbba6e52a2a36a17c52b626bb244** and security snapshot **5ef478acb4c624f7747272bdf9f829e1fdf5c301** are pinned; later handoff publication changes documentation only and preserves all five product/build subtrees. App main remains **1497dbc58aa9e571400b753679ba149e14e9ec54**; security/testing main identities are retained in remote-review.json.

**Execution-ledger freshness:** saved action rows require **Latest requests** to include new/changed outcomes; refresh returns to page one while retaining applied filters. Opening a row fetches current detail with GET; an already-open detail view is a captured response with no live-update guarantee. Close/reopen it after another actor changes the request. If a recovered request leaves Outcome unknown, use All outcomes and its reference. Never resubmit an uncertain purchase to discover its outcome. [Source review and limits](acceptance/HISTORY_REFRESH_REVIEW_2026_12_15.md) binds five existing browser report cases, not new polling/UI tests or a product fix.

## The next decision

**Maintainer preservation/scope review of draft PR #120 as the single coherent procurement candidate.** Then decide whether PR #115/116/118/119 should be marked superseded, retaining their historical links. Do not merge the older stack first merely to resolve fragmentation. This is a recommendation and review package, no PR approval/closure/merge, primary upgrade, deployment or reviewer assignment. Default/experimental adoption remains a separate **HOLD/HOLD** decision.

| PR | Exact head | Declared base | Changed paths | Fresh observed state | Preservation |
| --- | --- | --- | ---: | --- | --- |
| [#115](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/115) | `c0dd93040204119af3904840230f1e43068b8dd3` | main | 24 | Open/ready for review | Ancestor preserved |
| [#116](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/116) | `4e42cadb8219655db92ef929a462491f11832a0f` | #115 | 24 | Open/draft | Ancestor preserved |
| [#118](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/118) | `624c4108751a5996d9b862e213bf625ebe1294a1` | #116 | 14 | Open/draft | Ancestor preserved |
| [#119](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/119) | `d721c21f68a4d148bdca31da25226b69a7311c3b` | main | 2 | Open/draft | Guard/test ported; original not ancestor |

PR #115 supplies recovered-execution fencing and operational/image work; PR #116 adds authentication/XML/runtime hardening; PR #118 adds governed procurement/effect/recovery/browser evidence on that stack. PR #119 independently starts from main and adds current-reviewer eligibility at dispatch. Fresh metadata matches the original declared heads/bases; all remain open/unmerged. Three stack heads are ancestors of 6a9e50b. Original PR #119 is not an ancestor, but its reviewer guard and canonical test are preserved.

## Compatibility and regression evidence actually checked

Changed-path overlaps are recomputed against each declared base: 115/116 share the CI workflow; 115/118 share README and incident runbook; 115/119 share worker.py. PR #118 and 119 have no direct changed-path intersection, but 118 inherits the PR #115 worker change. Path intersections alone do not establish compatibility.

The original main/PR #118-stack/PR #119 worker-file comparison returns 0 conflict-free using git merge-file -p --diff3 on task-owned source snapshots and stdout only. No branch, index, Git reference or repository source file is merged. PR #119's added regression path is absent from the original PR #118 stack. Original PR #119 file bytes are reused from the earlier immutable packet after verifying the fresh head is unchanged; their Git blob SHA values are recomputed, not newly downloaded. This is worker-file text compatibility, not a full-stack semantic merge or instruction to replace the integrated worker.

At current 6a9e50b, the canonical AST of reviewer lookup/eligibility assignments equals original PR #119 and the original regression file is byte-identical after line-ending normalization. The **existing current-source Python 3.14 report** binds **two original eligibility cases plus 11 extended revalidation cases**, all passed. They cover the recorded expiry/payload/policy/grant/tool/reviewer variants. These are existing report bindings, not 13 new tests or unique operations. Authority is rechecked at the persisted dispatch cutoff; later revocation cannot undo an already-sent effect.

Only two product/build paths changed since e2835ac:frontend/src/main.tsx and backend/browser_tests/test_purchase_controls.py, for expired-approval guidance/terminal notes and regressions. Backend runtime, requirements/package-lock, workflows, build scripts and infrastructure are unchanged. That byte identity does not rerun earlier local operational/model campaigns or prove arbitrary semantic equivalence.

## CI and roadmap boundaries

Fresh API metadata confirms current **CI 49277467252** at 6a9e50b has **11 successful jobs**, matching the 11 retained job IDs/source guards. Actual checkout/tree and seven archive hashes were verified at original collection. No logs/archives are redownloaded or jobs rerun in this handoff audit. Python 3.12/3.14 each 2765 passed /22 skipped; PostgreSQL 2746/17, recovery 24/0; Windows 22/1; browser 86/0; frontend Node 22/24 each 219/0. Zero failures/errors in those recorded reports; raw skip reasons remain in the pinned packet. Overlapping suites are not summed into unique-operation totals.

PR #118's separate historical **CI 47774681432**, source 624c410, also has 11 successful jobs. Its description already records success and actual checkout 1935cc4…; no stale pending-CI wording edit is needed. Its old source/tree/results are not reassigned to 6a9e50b. Current handoff uses the current source's own report, guard and image records.

The roadmap --check passes using the existing prepared test environment. Initial bare-host Python lacked SQLAlchemy; that check did not run there and is recorded, not counted as a product-test failure. An initial Windows Git long revision/path lookup hit a filename-length limit; per-command core.longpaths=true allowed the retained-file audit, without changing workspace/global Git settings. No dependencies were installed or upgraded. Audit checks are read-only and are not runtime acceptance tests.

Roadmap source definitions still say **1 implemented awaiting acceptance, 17 partial, 0 not implemented**, with **production_ready=false** and **accepted_by_default=0**. The 216-function catalogue is design scope, not 216 deployed services. Generated roadmap/source hashes are pinned; no new capability or deployment acceptance is invented.

## Consolidated evidence inventory

[Current binding/catalog/offline verifier](https://github.com/shah-hussain-bangash/ai-security-governance/tree/c26e36c39bea1a2261492db83cdd22b5a55fef12/projects/nexus-ai-control/evidence/review-entrypoints-6a9e50b-2026-12-15) audits **213 selected retained file hashes across ten pinned packets**: 200 current-source hashes and 13 historical e2835ac handoff hashes. These are file counts, not test or operation totals, and do not inventory every historical repository artifact. The original 169-hash inventory remains immutable; 44 later supplement hashes are catalogued only in this new packet. Source, dependency/build subtrees and CI/image/scan identities are unchanged. Original PR/CI snapshots remain dated; this step did not refresh their metadata or rerun their campaigns.

The source-bound local protocols were executed separately with their own reports, warnings, fixtures, transports and measurement scopes. Their tests are not combined into one production acceptance run. Final HTTPS/encrypted/restart/burst reports each have zero failures/errors/skips and one existing TestClient warning. Setup is command-stage evidence with no measured warning count. Original failures, unexecuted combinations and warning details stay in linked records.

| Evidence at 6a9e50b | Observed result | Boundary |
| --- | --- | --- |
| [Hosted CI](RELEASE_EVIDENCE_MAP_2026_12_14_APPROVAL_EXPIRY.md) | 11 successful jobs; exact suite counts/skips/source guards retained | Existing CI 49277467252; overlapping suites are not summed |
| [Production-built UI guidance](acceptance/EXPIRED_APPROVAL_GUIDANCE_2026_12_14.md) | Four final-source expiry cases plus one overlapping capture repeat; no execution on expiry | Selected CSS text contrast, not full accessibility |
| [Keyboard journeys](acceptance/KEYBOARD_WORKFLOW_2026_12_14.md) | 14 workflow cases plus four separate helper controls pass; rejection/cancellation/operator recovery covered | Synthetic accounts and browser automation; initial probe failure retained, not human/AT acceptance |
| [Saved-pixel correction](acceptance/REVIEW_PANEL_PIXEL_CORRECTION_2026_12_14.md) | Previously misread panels match accepted panels; 12-case probe, 36 heading observations | Unsupported blank-panel gate withdrawn; 60 probe-local Pillow warnings; no rendering/wait fix |
| [Real loopback HTTPS recovery](acceptance/LOOPBACK_HTTPS_RECOVERY_2026_12_15.md) | Eight cases pass; governed purchase POST1/GET1 preserves one effect/audit | Separate raw receiver POST3/GET1 contract and six forced-lease in-process cases; not OS crash |
| [Encrypted-copy recovery](acceptance/ENCRYPTED_PROCUREMENT_RECOVERY_2026_12_15.md) | Three pass: queue resumes, revoked reviewer blocks, committed unknown uses GET only | MockTransport receiver outside snapshot; not arbitrary older-snapshot safety/key custody/cutover |
| [Same-state launcher restart](acceptance/SAME_STATE_SERVICE_RESTART_2026_12_15.md) | Two pass; completed/pending work survives, no redispatch; four owned console lifetimes stop | Stub frontend/local HTTP/MockBusiness, not abrupt or in-flight crash |
| [Bounded approved bursts](acceptance/APPROVED_PURCHASE_BURST_2026_12_15.md) | Two pass at 8 requests/2 worker threads and 16/4; actual stored effects/audit and one recovery GET per batch | Worker phases 0.170272s/0.405022s end with one unknown; reconciliation 18.491ms/34.270ms separate, not capacity/SLO |
| [Fresh local setup](acceptance/FRESH_LOCAL_SETUP_2026_12_15.md) | Eight command stages pass; setup 38.861s, smoke 1.855s; pip check passes, dated npm audit zero findings; 14 asset hashes match | Local tracked-source clone, not GitHub download; not eight pytest cases, warnings not measured, no full browser rerun |
| [Current-image vendor review](acceptance/DEFAULT_HIGH_VENDOR_REVIEW_2026_12_15.md) | 17 official tables joined to 58 High matches in frozen current default scan; no selected Trixie fixed row | No new scan/APT/native applicability or experimental vendor review; no finding closed |

Current default receipt **sha256:7ee1d627749876813ab71bee07cfa3f093acf120b460e706785037712c06ef4b**, findings **58 High /68 Medium /14 Low /55 Negligible**. Experimental receipt **sha256:e28d85bcdb587bc15147fdd7f472dde6a07acf2a9f32de857f60db72c079ab94**,**187 Medium /6 Low**, is a separate experimental candidate. Both **HOLD**, all findings **OPEN**, risk acceptance **null**. Syft 1.57.2/Grype 0.122.1/DB v6.1.10 built 14 December 06:33:18Z and each scan's exact time/checksum are retained. A Critical-only policy pass does not grant adoption. Vendor rows from other suites are not verified supported installed Trixie fixes; configured APT, new exact-image execution and independent native provenance remain unperformed/pending. Experimental vendor findings were not reviewed by the current default-High refresh.

## Remaining gates and historical campaigns

| Gate | Status / required next work |
| --- | --- |
| Coherent candidate | PENDING:maintainer preservation/scope review, then conditional older-PR disposition |
| Default/experimental images | HOLD/HOLD:qualified supported-remediation, security/applicability and source/compiler/header/native provenance review; no suppression or accepted VEX/risk |
| Independent English–Arabic reference/answer review | PENDING BY USER DECISION; actual six outputs remain at 1d45433, no qualified labels/judgments/scores invented |
| Full accessibility | PENDING:human keyboard/focus/native picker, actual screen-reader speech/announcements, full contrast/zoom/device/RTL and qualified disposition; automated keyboard/AX prerequisites do not substitute |
| Representative operations | PENDING:authorized representative workload/secret custody/backup cutover/SLO/RPO/RTO; current local setup/backup/restart/burst prerequisites are documented above; representative objectives remain unaccepted |
| Customer/real IdP/MFA/managed-secret/cloud/production | NOT_PERFORMED/PENDING:separate access and authorization required |

Earlier actual-model and fixture-only AI records retain 1d45433/e2835ac sources; older operational protocols keep their dates even where separate current-source replays now exist. This consolidation ran offline source/hash/link audits only. No new runtime/model/CI/build/scan campaign was run, and no universal exactly-once, representative capacity or production acceptance is claimed.

Both app/security PRs remain drafts. Testing stays archived with NEXUS-only proposal in app docs; Cloud/MLOps/System Design drafts remain local. Primary installation/schema/state/settings/credentials/services and main branches are preserved. No merge, primary schema upgrade, paid resource or deployment. Synthetic local/hosted evidence is not production acceptance.

[Current consolidated catalog and verifier](https://github.com/shah-hussain-bangash/ai-security-governance/tree/c26e36c39bea1a2261492db83cdd22b5a55fef12/projects/nexus-ai-control/evidence/review-entrypoints-6a9e50b-2026-12-15) · [Original compatibility/169-hash packet](https://github.com/shah-hussain-bangash/ai-security-governance/tree/6ccd9d252a83108722f1ae2d2c86e0c8a008d0e5/projects/nexus-ai-control/evidence/release-review-6a9e50b-2026-12-15) · [Historical e2835ac handoff](RELEASE_REVIEW_HANDOFF_2026_12_14.md).

## Default High vendor and local image-access review — 16 December

[16 December official default-High review](acceptance/DEFAULT_HIGH_VENDOR_REVIEW_2026_12_16.md) joins 17 parsed HTTP 200 pages to 58 frozen-scan matches; all comparison versions remain listed vulnerable, with zero selected Trixie fixed rows and no target/policy changes versus 15 December. Four raw HTML hashes change. Docker server 29.8.2/linux/x86_64 is reachable through read-only calls outside the restricted shell. Recorded receipt/config/repository-digest lookups each return No such image in the active context; this is not universal image absence. No pull/container/APT/runtime/build/scan/DB refresh. Both images HOLD/all findings OPEN; native/applicability and supported installed-fix review pending. Source remains 6a9e50b; 14 December scan identities retained; no qualified/production acceptance.

## Exact-image handoff scope — 16 December

[Recorded-image availability review and concrete handoff proposal](operations/IMAGE_HANDOFF_REVIEW_2026_12_16.md) verifies all seven returned/cached CI artifact ZIP digests: 18 JSON/XML files, no image-export/layer files. These reports cannot restore absent image layers; a new source build needs its own image/scan/runtime identities. The default image's recorded local identities were not found in the earlier 16 December active-context check; no global/permanent image-loss claim. Opt-in one-image archive, max 512 MiB/24 hours within confirmed existing quota is a documented proposal only. No image pull/import/rebuild, workflow/retention change, paid resource or acceptance. Five-hash review packet separate from selected 213-hash catalog; both images HOLD.

## Reconciliation admission ordering — 16 December

[Two corrected reconciliation-ordering cases](acceptance/RECONCILIATION_SERIALIZATION_2026_12_16.md) pass at 6a9e50b, zero failures/errors/skips and one existing TestClient warning. A second authenticated write is observed at shared workspace admission while the first lookup is held; after release it either returns 409 without a second lookup, or recovers the original receipt after an injected first miss. One stored MockBusiness purchase/attempt and original audit/receipt proof remain. Two initial scheduling TimeoutError failures are retained: the overlap assumption was wrong, not a reproduced stale-overwrite product bug; no product fix made. Disposable SQLite/in-process API and controlled adapter/Event/SQL observer scope, not PostgreSQL/network/OS/load or qualified security acceptance. Fixture roots removed; CI/images/scans/model/source unchanged; both image holds and independent gates remain.
