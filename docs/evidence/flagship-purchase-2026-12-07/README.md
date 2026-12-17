# Bounded purchase evidence — 7 December 2026

Baseline `4e42cadb8219655db92ef929a462491f11832a0f` (unmerged PR116, dependent on115). [Workflow and reproduction commands](../../FLAGSHIP_PURCHASE_WORKFLOW.md). [Local sanitized receipt](local-receipt.json) pins the exact changed checkout file hashes, original failures, final results, test properties, scopes and screenshots. Local runs preceded the integration commit; compare those hashes with that commit instead of implying its Git SHA was checked out during the earlier run.

Local final targeted regression: **134 passed,0 skipped,0 failures/errors** including six new workflow cases plus existing contract/TLS/fencing/document/durable tests. Browser: **1 passed,0 skipped**, separate authenticated sessions, one synthetic purchase, different OS worker PID, stopped owned API/worker at teardown. Frontend Node24.21.0: **206 tests passed** and production build succeeded; the existing Vite chunk-size advisory remains. Python patch version and measured times are in the receipt/JUnit. No existing user workspace was started or changed.

The UI regression reproduced heading/explanation contrast of1.204/2.200, below the4.5 test threshold. A first style attempt was overridden by the light-theme layer; final theme-aware selectors pass the same assertion. This is a specific review-text fix, not a complete WCAG audit. Initial incorrect Audit attribute and mixed-cookie test-harness failures are preserved and explained separately; neither is claimed as an application defect.

The new workflow checks an engineer requester with operate-only authority, permission-filtered document retrieval, independent reviewer, wrong request hash, changed payload under the same intent key, expired/stale-policy/revoked-grant dispatch, unknown outcomes, matching authoritative reconciliation, audit history and one downstream effect. Foreign workspace/environment access is denied. Reopened API/reference components are distinct from the browser OS worker replacement and the real loopback TLS response-loss test. Tests overlap; their counts are not an acceptance score.

![Independent review; synthetic local records only](independent-review.png)

![Verified result and audit after OS worker replacement; synthetic ledger](verified-action.png)

These screenshots do not show an external sandbox or the reference adapter's uncertain-outcome reconciliation. No customer endpoint, live model, institutional identity, actual-data restore, deployment cutover or sustained-load acceptance was exercised.

## Exact review revision and hosted checks

The focused purchase PR targets the existing unmerged PR116 branch; merges remain outside this milestone. Its description links the exact head, test-merge tree, CI run and final sanitized companion receipt. [NEXUS review PRs](https://github.com/shah-hussain-bangash/nexus-ai-control/pulls) · [Security acceptance record](https://github.com/shah-hussain-bangash/ai-security-governance/blob/main/projects/nexus-ai-control/README.md). The final receipt is `projects/nexus-ai-control/evidence/flagship-purchase-2026-12-07.json` there. Hosted outcome fields are populated only after observing the jobs; baseline4e42 results are historical. The absence of a final companion receipt means hosted closeout is pending, not passed.

## Release decision

Adoption HOLD. Recheck the exact final-image scanner/database output; the4e42 baseline candidate189 Medium/6 Low and default55 High counts do not transfer automatically. Supported Expat fixes/native build inputs, approved external sandbox/resource authorization, institutional identity/MFA, secrets/egress, representative model quality, sustained operations, deployment recovery and accessibility acceptance remain open. Functional CI is not security acceptance. No repository was unarchived and no actual-account upgrade, merge, cloud deployment or paid resource was authorized.
