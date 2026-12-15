# Execution ledger freshness — reviewed operator contract

Assessed product **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, schema **12** / console **0.16.2**. This is a read-only TypeScript AST/source inspection and binding of **five existing successful browser report cases**, not five new test executions. No product change, new polling implementation or UI bug fix was made.

[Inspection, source hashes and existing report binding](https://github.com/shah-hussain-bangash/ai-security-governance/blob/8dcafe3b6f13d06e52ed415b5e991d5a3b9eb420/projects/nexus-ai-control/evidence/history-snapshot-review-6a9e50b-2026-12-15/review.json) · [read-only AST inspection](https://github.com/shah-hussain-bangash/ai-security-governance/blob/8dcafe3b6f13d06e52ed415b5e991d5a3b9eb420/projects/nexus-ai-control/evidence/history-snapshot-review-6a9e50b-2026-12-15/source-review.cjs) · [offline verifier](https://github.com/shah-hussain-bangash/ai-security-governance/blob/8dcafe3b6f13d06e52ed415b5e991d5a3b9eb420/projects/nexus-ai-control/evidence/history-snapshot-review-6a9e50b-2026-12-15/verify.py). The verifier requires existing application/security Git checkouts and the application's already installed frontend TypeScript package; pass --packet, --application and --security. It installs nothing and performs no HTTP/UI or purchase execution.

## Current behaviour

| Surface | Source-observed behaviour | Operator implication |
| --- | --- | --- |
| Execution ledger | Action history does not use the approval-only timer. Existing UI hint says to refresh for new/changed requests | Treat saved rows as a fetched view, not continuous execution telemetry |
| Latest requests | Clears the cursor/previous-page stack and reloads; applied text/status/reference criteria stay intact | Return to page one of the applied query, not all unfiltered requests |
| Action row detail | Opening a row fetches GET /v1/actions/{id} and saves its response in modal state | Even a stale row opens a freshly fetched detail snapshot; do not assume an already-open modal stays live |
| Approval history | The shared component gates its 10-second reload timer to approvals | Do not infer action-ledger polling from approval-history behaviour |

The API helper defaults these reads to GET and includes its normal workspace/session context handling. This source review does not itself prove authorization, server freshness, cache behaviour or the completion of an external effect. Server permission/expiry/fingerprint/policy checks remain the execution and reconciliation authority.

## Operator steps

1. Confirm the workspace/environment and retain the action reference. Inspect queued, executing and unknown states separately; an old displayed status is not proof of current worker state.
2. If details are already open after another actor changes a request, close the view. Choose **Latest requests** when you need current ledger rows. Refresh returns to the first page and keeps the applied filters.
3. Open the action row to fetch its current detail snapshot. Opening a known stale row also performs that GET; ledger refresh is useful for finding/filtering the row, not a prerequisite for the detail fetch itself.
4. If a recovered request leaves the **Outcome unknown** filter, change to **All outcomes** and search its reference. Absence from the filtered list does not prove the request or purchase disappeared.
5. For an unknown purchase, use authorized **Reconcile** on the original action. Never resubmit a purchase to discover its outcome. A retained approval or visible button is not a new execution permission; server checks apply at the request boundary.

## Evidence and limits

The reviewed files are frontend/src/ActionHistory.tsx, frontend/src/main.tsx, frontend/src/api.ts and the existing action-history/operator browser probes. Five source hashes and all five product/build subtree identities are pinned. The AST inspection used the existing TypeScript 5.9.3 package. Current-source CI 49277467252's retained browser report binds one full-history search/paging/error-recovery case and four operator reconciliation width/theme cases, all successful. Their original runtime assertions and measurement scopes remain in that immutable packet; the reports are not rerun or newly downloaded here.

No new dynamic timer/no-poll/stale-modal test, browser/focus/keyboard/screen-reader acceptance, screenshot, latency measurement or receiver effect assertion was executed in this review. The source contract and old report binding do not substitute for such temporal testing or full accessibility. No new runtime/model/CI/build/image/scan was run. The selected 213-hash consolidated inventory remains unchanged; this additional five-hash review packet is separate, not 213 tests or an amended scan.

Both images **HOLD**, all findings **OPEN**, no suppression/accepted VEX/risk. Independent English–Arabic review remains pending by user decision; qualified security/native, full human accessibility, representative operations/key custody and authorized external/production acceptance remain pending. Testing stays archived with its NEXUS-only proposal in app docs; Cloud/MLOps/System Design drafts remain local. No merge, primary upgrade, paid resource or deployment. Existing primary schema/state/settings/credentials/services are unchanged. Static/source and synthetic local evidence is not production acceptance.

[Current handoff](../RELEASE_REVIEW_HANDOFF_2026_12_15.md) · [Existing keyboard campaign](KEYBOARD_WORKFLOW_2026_12_14.md) · [Existing operator protocol](OPERATOR_RECONCILIATION_2026_12_14.md).
