> **Historical release snapshot.** For the active candidate, use the [current release entry](RELEASE_CANDIDATE_2026_12_16.md) and [review map](PROCUREMENT_REVIEW_MAP_2026_12_17.md). Older uses of “current” below belong to their recorded revision/date. This annotation does not rerun, relabel or replace any earlier result or acceptance decision.

---

# Current local review package — 10 December 2026

> Publication update: [GitHub review record](GITHUB_PUBLICATION_2026_12_10.md). PR120 and security PR2 are published; earlier local-only statements retain their historical preparation scope. No merge or deployment.

> Latest local UI and combined package: [Procurement form readability](PROCUREMENT_FORM_READABILITY.md), source 41d8cc0 with 23 browser passes. This report retains its original source/result scope.

> Superseding local review: [Submission recovery](PROCUREMENT_SUBMISSION_RECOVERY.md) records the later UI source and 19 browser scenarios. This record retains its historical revision and package scope.

Use this handoff for the current local changes. Snapshot `0cfb4a52fe6f22b6094a9f48ae72748d9327d508` (tree `25aab8b234ebd162062b0e3fec7731a63b32bbb9`) was clean before this documentation-only packaging. The package compares the recorded PR118 checkout base `624c4108751a5996d9b862e213bf625ebe1294a1` with the final packaging commit identified in the external package manifest. This base is **not freshly fetched main**; reconcile stacked ancestry and the intended integration tree before opening/merging a proposed change. No remote state was refreshed and no PR was created.

[Receipt](evidence/current-review-2026-12-10/receipt.json) · [Source identity inventory](evidence/current-review-2026-12-10/source-manifest.json) · [Historical evidence audit](evidence/current-review-2026-12-10/historical-evidence-audit.json)

## What a reviewer receives

The local output `nexus-current-review.zip` contains a binary Git patch, package manifest, this guide, a prepared PR description and a companion-draft archive. The patch includes source, tests, documentation and retained evidence from the recorded base through the current packaging commit. A temporary Git index applies the patch to that base and verifies that the assembled tree equals the packaging tree. The actual checkout remains clean. The JSON manifest records full revisions, file sizes and SHA-256 hashes. Older combined and incremental patches remain historical; do not stack those on top of this combined patch.

The source inventory binds 633 tracked paths outside docs/ and root README.md to raw checkout hashes and canonical committed blob hashes. This inventory proves identity, not new test execution. Companion pages are local NEXUS-specific drafts; testing remains archived and unrelated project ordering is preserved. The archive does not publish them.

## Result scope

| Check | Observed result | Revision and limitation |
| --- | --- | --- |
| Latest frontend | 219 passed, 0 failed/skipped; build passed | UI source `b6b4663f12249a5c94ae77315d6173a55057b92e`; current frontend paths identical. Existing bundle-size warning remains. |
| Latest browser | 12 unique scenarios passed, 0 failures/errors/skips | Same final UI; the new configuration case later passed a focused screenshot-only recheck. That is not a thirteenth scenario. Current browser test paths match the final UI source. |
| Full backend | Historical 2,715 passed / 31 skipped / 0 failed/errors | Source `9cecca64a4619d7e176dcd23df4d63d9ac533e90`. Backend runtime, backend/tests, requirements and workflows remain unchanged, but the full current tree was not rerun. |
| Native process cases | Both Ctrl+C modes and real venv identity passed in that historical integrated run | Original earlier intermittent failure cause remains unconfirmed; native/provenance/hosted acceptance stays open. |
| Evidence audit | 18 receipts inspected; 78 declared historical source hash checks and 258 artifact hash checks match | Original Git revisions are used for source hashes; saved artifact bytes match working files and current Git blobs. No new functional/security acceptance. |
| Unsupported receipt | `docs/evidence/focused-2026-12-04/receipt.json` | Its hash schema is unsupported by this audit and remains unvalidated here. It is retained, not silently counted as verified. |

No application test suite was rerun for this packaging task. The audit is a new identity/integrity check over saved results. [Latest UI evidence](CONFIGURATION_SUMMARY_STATUS.md) and [full integrated evidence](INTEGRATED_RETEST_2026_12_07.md) retain their exact commands, artifacts, source bindings, skips and limitations. The original full-run failure and follow-up investigations remain in [the earlier handoff](LOCAL_REVIEW_HANDOFF.md).

## Changes covered by the combined review

The synthetic purchase workflow retains original request identity through independent review, dispatch revalidation, recorded execution and authoritative reconciliation. Action and approval history now use scoped server search/keyset pagination; reference lookup supports complete IDs and collision disambiguation. Overview attention counts include full history, with shortcuts to unknown outcomes and pending review. Polling preserves focused review inputs.

Windows local worker supervision uses the direct venv interpreter, creation-time process identity and strict owned-process checks. It is supported by the recorded local results and does not establish the cause of the earlier intermittent shutdown failure.

Recent console work derives the release footer from the package and scopes its timestamp to the overview. Independent summary read failures keep healthy/cached data; the latest generation and captured context guard response ordering. Each of the ten summary reads has an eight-second deadline and best-effort cancellation. Unread settings and counts no longer invent values, while retained configuration/operations data carry refresh-failed notices. Configuration availability is not live enforcement health. These are the implemented boundaries, not a deployment claim.

## Review and demonstration

1. Verify the package manifest hashes and obtain the recorded base commit. Use an isolated checkout at that exact base; the patch is not promised to apply to an arbitrary main revision. Preserve existing credentials, databases and running services.
2. Inspect `git apply --check` before applying the included patch in that disposable checkout. Applying with `git apply --index` prepares review changes without a merge or publication. Compare the resulting tree with the manifest's packaging tree.
3. Use the existing [startup guide](../README.md) and [purchase walkthrough](FLAGSHIP_PURCHASE_WORKFLOW.md). Fixtures create disposable local accounts/databases; do not copy an operator environment or run primary-workspace migrations.
4. Inspect the three [browser purchase outcomes](WORKSPACE_CLARITY_2026_12_07.md): verified success, failed-before-commit, and outcome unknown followed by reconciliation. Follow the original ACT/APR identifiers and authoritative effect count; do not replay a possible effect just because a response was lost.
5. Review [history/reference evidence](HISTORY_REFERENCE_LOOKUP.md), [read deadlines](WORKSPACE_READ_DEADLINES.md) and [configuration recovery](CONFIGURATION_SUMMARY_STATUS.md). Read the raw report and source scope as well as screenshots.
6. If performing new acceptance, run the relevant frontend/build/browser/backend checks on the exact intended integration tree and retain its new results. Historical local passes and a hash audit are not a substitute for that step.

## Acceptance and remaining dependencies

| Priority | Action | Dependency / completion evidence |
| --- | --- | --- |
| P1 | Reconcile recorded PR115/116/118 ancestry and current delta | Authorized review, fresh remote comparison and exact proposed integration tree; no merge performed |
| P1 | Run intended-tree hosted/platform checks | CI authorization/services and retained exact-source results; no hosted CI triggered here |
| P1 | Resolve applicable image/native findings and independent review | Supported vendor inputs/fixes, authenticated provenance and independent assessment; functional checks do not close these |
| P1 | Diagnose/accept native behavior on representative systems | Original failure cause remains unconfirmed; preserve original failure and strict process assertions |
| P1 | Complete PostgreSQL row-lock/service evidence | Approved disposable endpoint; prior Docker engine access denial not retried with broader access |
| P1 | Validate external Business v1 connector | Approved HTTPS endpoint, scoped test tenant/credential and owner authorization; authoritative effect/lookup evidence |
| P2 | Finish bilingual/device/accessibility acceptance | Agreed Arabic/RTL scope and representative keyboard, zoom, screen-reader and device review; existing checks are partial |
| P2 | Accept identity/provider/deployment and recovery | Approved services, MFA/offboarding, secrets/egress, representative load and isolated RPO/RTO evidence; no primary upgrade |
| P2 | Publish companion and portfolio evidence | Explicit publication instruction and repository state review; testing stays archived unless separately authorized |

The earlier “This content can’t be shown” handover does not name affected checks. Those checks remain **pending/unverified**; this package neither repeats them through expanded access nor invents clearance. Earlier unavailable directory/listener discovery and the primary running revision remain unverified. External sandbox/security/deployment acceptance are separate unperformed dependencies, not automatically platform blocks.

The existing-account c89707b/schema 11 workspace remains separate and unchanged. Current candidate source remains schema 12; no schema/index migration was added by the recent UI work. No primary data/credentials/settings changes, push, PR, merge, cloud write or deployment occurred.

## Evidence-backed portfolio wording

NEXUS AI Control demonstrates a synthetic procurement workflow with independent exact-request review, durable execution state and reconciliation of uncertain outcomes. My work improves scoped history discovery, clear pending/unknown attention, Windows worker supervision and recoverable console reads. The latest local UI checks passed 219 frontend tests/build and 12 browser scenarios; a separate historical full backend run passed 2,715 tests with 31 skips. These are revision-scoped local results. Customer integration, independent security and deployment acceptance remain open; no adoption or savings are claimed.
