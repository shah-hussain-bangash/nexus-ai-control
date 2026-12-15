# Current procurement release review handoff

Assessed product **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, full tree **64aa045abbedf0624efa37441db7382c0135002f**, schema **12** / console **0.16.2**. Current-source CI actual checkout **16869acc6e3b329f461dc1aab02c24a7fb3d3795** has that same tree. Audit documentation snapshot **edca02373e90dbba6e52a2a36a17c52b626bb244** and security snapshot **5ef478acb4c624f7747272bdf9f829e1fdf5c301** are pinned; later handoff publication changes documentation only and preserves all five product/build subtrees. App main remains **1497dbc58aa9e571400b753679ba149e14e9ec54**; security/testing main identities are retained in remote-review.json.

## The next decision

**Maintainer preservation/scope review of draft PR120 as the single coherent procurement candidate.** Then decide whether PR115/116/118/119 should be marked superseded, retaining their historical links. Do not merge the older stack first merely to resolve fragmentation. This is a recommendation and review package, no PR approval/closure/merge, primary upgrade, deployment or reviewer assignment. Default/experimental adoption remains a separate **HOLD/HOLD** decision.

| PR | Exact head | Declared base | Changed paths | Fresh observed state | Preservation |
| --- | --- | --- | ---: | --- | --- |
| [#115](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/115) | `c0dd93040204119af3904840230f1e43068b8dd3` | main | 24 | Open/ready for review | Ancestor preserved |
| [#116](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/116) | `4e42cadb8219655db92ef929a462491f11832a0f` | #115 | 24 | Open/draft | Ancestor preserved |
| [#118](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/118) | `624c4108751a5996d9b862e213bf625ebe1294a1` | #116 | 14 | Open/draft | Ancestor preserved |
| [#119](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/119) | `d721c21f68a4d148bdca31da25226b69a7311c3b` | main | 2 | Open/draft | Guard/test ported; original not ancestor |

PR115 supplies recovered-execution fencing and operational/image work; PR116 adds authentication/XML/runtime hardening; PR118 adds governed procurement/effect/recovery/browser evidence on that stack. PR119 independently starts from main and adds current-reviewer eligibility at dispatch. Fresh metadata matches the original declared heads/bases; all remain open/unmerged. Three stack heads are ancestors of 6a9e50b. Original PR119 is not an ancestor, but its reviewer guard and canonical test are preserved.

## Compatibility and regression evidence actually checked

Changed-path overlaps are recomputed against each declared base: 115/116 share the CI workflow; 115/118 share README and incident runbook; 115/119 share worker.py. PR118 and 119 have no direct changed-path intersection, but 118 inherits the PR115 worker change. Path intersections alone do not establish compatibility.

The original main/PR118-stack/PR119 worker-file comparison returns 0 conflict-free using git merge-file -p --diff3 on task-owned source snapshots and stdout only. No branch, index, Git reference or repository source file is merged. PR119's added regression path is absent from the original PR118 stack. Original PR119 file bytes are reused from the earlier immutable packet after verifying the fresh head is unchanged; their Git blob SHA values are recomputed, not newly downloaded. This is worker-file text compatibility, not a full-stack semantic merge or instruction to replace the integrated worker.

At current 6a9e50b, the canonical AST of reviewer lookup/eligibility assignments equals original PR119 and the original regression file is byte-identical after line-ending normalization. The **existing current-source Python 3.14 report** binds **two original eligibility cases plus 11 extended revalidation cases**, all passed. They cover the recorded expiry/payload/policy/grant/tool/reviewer variants. These are existing report bindings, not 13 new tests or unique operations. Authority is rechecked at the persisted dispatch cutoff; later revocation cannot undo an already-sent effect.

Only two product/build paths changed since e2835ac:frontend/src/main.tsx and backend/browser_tests/test_purchase_controls.py, for expired-approval guidance/terminal notes and regressions. Backend runtime, requirements/package-lock, workflows, build scripts and infrastructure are unchanged. That byte identity does not rerun earlier local operational/model campaigns or prove arbitrary semantic equivalence.

## CI and roadmap boundaries

Fresh API metadata confirms current **CI 49277467252** at 6a9e50b has **11 successful jobs**, matching the 11 retained job IDs/source guards. Actual checkout/tree and seven archive hashes were verified at original collection. No logs/archives are redownloaded or jobs rerun in this handoff audit. Python 3.12/3.14 each 2765 passed /22 skipped; PostgreSQL 2746/17, recovery 24/0; Windows 22/1; browser 86/0; frontend Node 22/24 each 219/0. Zero failures/errors in those recorded reports; raw skip reasons remain in the pinned packet. Overlapping suites are not summed into unique-operation totals.

PR118's separate historical **CI 47774681432**, source 624c410, also has 11 successful jobs. Its description already records success and actual checkout 1935cc4…; no stale pending-CI wording edit is needed. Its old source/tree/results are not reassigned to 6a9e50b. Current handoff uses the current source's own report, guard and image records.

The roadmap --check passes using the existing prepared test environment. Initial bare-host Python lacked SQLAlchemy; that check did not run there and is recorded, not counted as a product-test failure. An initial Windows Git long revision/path lookup hit a filename-length limit; per-command core.longpaths=true allowed the retained-file audit, without changing workspace/global Git settings. No dependencies were installed or upgraded. Audit checks are read-only and are not runtime acceptance tests.

Roadmap source definitions still say **1 implemented awaiting acceptance, 17 partial, 0 not implemented**, with **production_ready=false** and **accepted_by_default=0**. The 216-function catalogue is design scope, not 216 deployed services. Generated roadmap/source hashes are pinned; no new capability or deployment acceptance is invented.

## One pinned evidence inventory

The unsigned release-manifest.json pins source/tree/schema/console, five subtrees, dependency/lock inputs, CI identity and both image receipt/config/manifest/scan/SBOM/scanner/database/date records. evidence-catalog.json binds **169 retained file hashes** across four current-source packets plus the historical e2835ac handoff. Counts/scopes remain separate; hash consistency is not independent attestation.

| Evidence | Pinned scope |
| --- | --- |
| Current CI/images and expiry guidance | 52-file-hash packet at 6a9e50b; 11 hosted jobs, raw reports/skips, both rebuilt image identities, final local expiry 4 plus overlapping capture 1; not a new run here |
| Current keyboard workflow | 46-file-hash packet at 6a9e50b; 14 workflow cases plus 4 separate guard controls, zero final failures/errors/skips/warnings; initial 1 pass/1 failure and 2 unexecuted combinations retained; human/AT acceptance pending |
| Corrected visual interpretation | 50-file-hash packet; stored panels match accepted counterparts exactly, unsupported blank-panel gate withdrawn; 12-case/36-heading probe retains 60 Pillow warnings; no product-rendering/wait fix claimed |
| Current-image vendor review | 8-file-hash packet, 15 December vendor observations over current image's frozen 14 December scan; 17 pages/58 High matches, all OPEN, no selected Trixie fixed row; APT/native checks NOT_RUN/PENDING |
| Historical original stack handoff | 13-file-hash e2835ac packet; original compatibility snapshots/history retained, not current-source CI/image proof |

Current default receipt **sha256:7ee1d627749876813ab71bee07cfa3f093acf120b460e706785037712c06ef4b**, findings **58 High /68 Medium /14 Low /55 Negligible**. Experimental receipt **sha256:e28d85bcdb587bc15147fdd7f472dde6a07acf2a9f32de857f60db72c079ab94**,**187 Medium /6 Low**, is a separate experimental candidate. Both **HOLD**, all findings **OPEN**, risk acceptance **null**. Syft 1.57.2/Grype 0.122.1/DB v6.1.10 built 14 December 06:33:18Z and each scan's exact time/checksum are retained. A Critical-only policy pass does not grant adoption. Vendor rows from other suites are not verified supported installed Trixie fixes; configured APT, new exact-image execution and independent native provenance remain unperformed/pending. Experimental vendor findings were not reviewed by the current default-High refresh.

## Current-source local recovery addendum — 15 December

Fresh unchanged-protocol replay at **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**: [eight cases passed](acceptance/LOOPBACK_HTTPS_RECOVERY_2026_12_15.md), zero failures/errors/skips, one existing TestClient warning. Governed authenticated real loopback HTTPS purchase commits then loses its response; reconciliation uses POST1/GET1 and preserves one stored receiver effect, original receipt, fingerprint and audit IDs. Separate receiver-key protocol intentionally sends POST3/GET1; six separate in-process stale-worker cases force a disposable lease expiry and fence late success/timeout/rejection. Suite **5.744s** / runner **7.802s** includes fixtures/teardown, not wire latency, capacity/SLO or a performance comparison. Ephemeral keys/state removed. No product/dependency change, new CI/image/scan/model/OS restart or customer/production acceptance; both image holds and independent gates remain.

The original unsigned release manifest/catalog remains frozen at its stated audit snapshots and 169 retained hashes. This addendum links a separate nine-hash packet, not an amended scan/catalog or independent attestation. Older source-specific campaigns remain historical; the statement below about no new runtime run describes the original handoff audit, not this fresh replay.

## Current-source encrypted-copy recovery addendum — 15 December

[Three fresh encrypted-copy procurement cases](acceptance/ENCRYPTED_PROCUREMENT_RECOVERY_2026_12_15.md) passed at **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, zero failures/errors/skips and one existing TestClient warning. Approved queue resumes to one stored purchase; restored reviewer revocation blocks with zero adapter calls/effects; committed unknown uses GET only with original receiver rows unchanged. Wrong-key/no-destination, no-overwrite, exact receipt/arguments, original audit IDs and source/archive preservation are asserted. Suite **3.929s** / runner **5.484s** includes fixture overhead; per-phase timings are component observations, not downtime/capacity/SLO/RPO/RTO. Disposable encrypted archives, plaintext copies/databases and key state removed. Separate in-process API/MockTransport/synchronous-worker scope, not OS restart, real TLS, arbitrary older-snapshot safety, key custody or customer/production acceptance. No product/dependency/new CI/image/model change; both image holds and independent gates remain.

This separate eight-hash packet supplements the frozen 169-hash handoff catalog; it does not amend that inventory or any image/scan record. The original handoff audit and earlier campaigns retain their dates/source scopes.

## Current-source local restart addendum — 15 December

[Two fresh same-state local launcher restart cases](acceptance/SAME_STATE_SERVICE_RESTART_2026_12_15.md) passed at **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, zero failures/errors/skips and one existing TestClient warning. A completed purchase retains its exact MockBusiness result and full action audit without redispatch; pending approval retains ID/version/hash/audit and still denies self-approval before independent review yields one purchase. Four hidden owned console lifetimes each hold four process identities, observe zero held survivors/closed ports and launcher exit 130. Suite **21.100s** / runner **21.830s** includes fixtures/polling/teardown, not downtime/capacity/SLO/RPO/RTO. Same disposable SQLite/settings, stub frontend and real loopback HTTP; no backup/restore, abrupt/in-flight crash, independent external receiver, production-built UI or production acceptance. Fixtures removed; no product/dependency/new CI/image/model change. Both image holds and independent gates remain.

This separate eight-hash packet supplements the frozen 169-hash handoff catalog without amending that inventory or image/scan records. Older campaigns and the original handoff audit retain their scopes.

## Current-source bounded burst addendum — 15 December

[Two fresh frozen bounded burst cases](acceptance/APPROVED_PURCHASE_BURST_2026_12_15.md) passed at **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, zero failures/errors/skips and one existing TestClient warning. 8 approved requests/2 worker threads and 16/4 yield 24 exact stored synthetic purchases/receipts with one attempt/POST per action and audit assertions. Each batch commits one lost-response purchase and recovers by one GET, without another write. Worker phases **0.170272s / 0.405022s** end with one outcome unknown, not final-verified throughput; separate reconciliation **18.491ms / 34.270ms**. Suite **2.865s** / runner **3.620s** includes fixtures. Serial API admission/review then in-process worker threads/MockTransport, not real network/OS workers, arrival-rate/soak/resource-ceiling, representative capacity/SLO/RPO/RTO or production acceptance. Fixtures removed; no product/dependency/new CI/image/model change. Both image holds and independent gates remain.

This separate eight-hash packet supplements the frozen 169-hash handoff catalog without amending that inventory or image/scan records. Older campaigns and the original handoff audit retain their scopes.

## Current-source fresh local setup addendum — 15 December

[Fresh current-source local setup](acceptance/FRESH_LOCAL_SETUP_2026_12_15.md) passes eight command stages (zero failed stages, not eight pytest cases; skip count not applicable, warnings not measured) at **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**. New local tracked-source clone, new venv/dependency tree, documented npm setup/build/schema-12 init and independent-approval in-process purchase smoke; one attempt/MockBusiness call plus policy/approval/execution audit. Setup **38.861s**, smoke **1.855s**, host observations not SLO. Pip check passes; dated frontend/dev/build npm audit reports zero findings, database version not exposed. Fourteen asset hashes match current receipt. Three new checkout/cache roots including generated credentials/databases removed. Not a GitHub network clone,independent receiver table,full UI/OS-worker rerun,native/security or production acceptance. No source/dependency declaration, CI/image/scan/model,primary upgrade or deployment change; both image holds and independent gates remain.

This separate eleven-hash packet supplements the frozen 169-hash handoff catalog without amending that inventory or image/scan records. Earlier campaigns and the original handoff audit retain their scopes.

## Remaining gates and historical campaigns

| Gate | Status / required next work |
| --- | --- |
| Coherent candidate | PENDING:maintainer preservation/scope review, then conditional older-PR disposition |
| Default/experimental images | HOLD/HOLD:qualified supported-remediation, security/applicability and source/compiler/header/native provenance review; no suppression or accepted VEX/risk |
| Independent English–Arabic reference/answer review | PENDING BY USER DECISION; actual six outputs remain at 1d45433, no qualified labels/judgments/scores invented |
| Full accessibility | PENDING:human keyboard/focus/native picker, actual screen-reader speech/announcements, full contrast/zoom/device/RTL and qualified disposition; automated keyboard/AX prerequisites do not substitute |
| Representative operations | PENDING:authorized representative workload/secret custody/backup cutover/SLO/RPO/RTO; old e15a012 setup/backup/restart/burst measurements retain source/protocols |
| Customer/real IdP/MFA/managed-secret/cloud/production | NOT_PERFORMED/PENDING:separate access and authorization required |

Earlier actual-model, fixture-only AI, loopback TLS/stale-worker and operational campaigns remain historical at their executed 1d45433/e2835ac/e15a012 sources. No new model/runtime/CI/image/scan run occurred here; existing report/hash/source/roadmap metadata were reviewed. No universal exactly-once, representative capacity or production acceptance claim.

Both app/security PRs remain drafts. Testing stays archived with NEXUS-only proposal in app docs; Cloud/MLOps/System Design drafts remain local. Primary installation/schema/state/settings/credentials/services and main branches are preserved. No merge, primary schema upgrade, paid resource or deployment. Synthetic local/hosted evidence is not production acceptance.

[Immutable manifest, PR snapshots and offline verifier](https://github.com/shah-hussain-bangash/ai-security-governance/tree/6ccd9d252a83108722f1ae2d2c86e0c8a008d0e5/projects/nexus-ai-control/evidence/release-review-6a9e50b-2026-12-15) · [Source/CI/images](RELEASE_EVIDENCE_MAP_2026_12_14_APPROVAL_EXPIRY.md) · [Current gate ledger](RELEASE_REVIEW_STATUS_2026_12_14_APPROVAL_EXPIRY.md) · [Historical e2835ac handoff](RELEASE_REVIEW_HANDOFF_2026_12_14.md).

[Direct release manifest](https://github.com/shah-hussain-bangash/ai-security-governance/tree/6ccd9d252a83108722f1ae2d2c86e0c8a008d0e5/projects/nexus-ai-control/evidence/release-review-6a9e50b-2026-12-15/release-manifest.json) · [Evidence catalog](https://github.com/shah-hussain-bangash/ai-security-governance/tree/6ccd9d252a83108722f1ae2d2c86e0c8a008d0e5/projects/nexus-ai-control/evidence/release-review-6a9e50b-2026-12-15/evidence-catalog.json) · [Offline reviewer audit](https://github.com/shah-hussain-bangash/ai-security-governance/tree/6ccd9d252a83108722f1ae2d2c86e0c8a008d0e5/projects/nexus-ai-control/evidence/release-review-6a9e50b-2026-12-15/verify.py).
