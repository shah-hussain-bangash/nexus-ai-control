# Demonstrate one governed purchase

A purchase must pass policy and another account's exact-request approval. If the receiver commits but its reply is lost, the operator investigates the original operation instead of creating a replacement purchase.

Demonstration target **7309990cb39bea01586ea3fa5651871504814d56**, tree **fadf8fcc7ac5d3411619328f1faee2bf5fbbb0b9**, schema **12** / console **0.16.2**. This page combines a suggested presentation with already recorded synthetic evidence, source-checked setup instructions and a separately executed automated UI rehearsal. It is not a new recording, manual acceptance result or performance measurement. The 216-function catalogue remains design scope.

## Suggested five-minute evidence tour

| Presentation segment | Show and explain |
| --- | --- |
| 0:00–0:40 — business problem | One USD 12,500 synthetic purchase for supplier SUP-DEMO-104; a timeout must not silently create a second purchase. |
| 0:40–1:40 — requester and policy | Exact intent is fingerprinted with policy/tool/destination context. The request waits for independent approval; permission is rechecked at dispatch. |
| 1:40–2:40 — reviewer | The requester cannot approve their own request, even with the seeded owner account. Another principal reviews the exact payload, policy version and expiry. |
| 2:40–3:40 — operator | A lost post-commit response becomes Outcome Unknown. Reconcile looks up the original operation; a missing/uncertain lookup does not authorize blind replay. |
| 3:40–4:40 — stored evidence | Open the [approved-batch](https://github.com/shah-hussain-bangash/ai-security-governance/blob/9d65f03e8233fef863c66f63260ff143f98d8a4d/projects/nexus-ai-control/evidence/approved-burst-7309990-2026-12-17/README.md) or [native crash](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bb83f6e99f9e277ee500c99fd7944242442e9ccf/projects/nexus-ai-control/evidence/inflight-crash-7309990-2026-12-17/README.md) record: actual stored effects, receipts and audit were asserted. Timings have bounded local scope. |
| 4:40–5:00 — engineering judgement | Explain receiver-contract obligations, revocation after dispatch, image holds and the human/external acceptance still needed. |

These times are a suggested speaking agenda, not measured application latency. Setup is outside the presentation. For source/CI/images and every observation's limits, follow the [current evidence index](README.md) and [review guide](PROCUREMENT_REVIEW_7309990_2026_12_17.md).

## Recorded frames

These existing production-built UI frames are from previously executed synthetic fixtures, not one newly recorded manual session. They do not expose the full payload/timeline and do not independently prove stored effects or accessibility conformance. Their [receipt](evidence/forced-surface-7309990-captures-2026-12-17/receipt.json) binds hashes and the assessed source. No screenshot is edited or regenerated here.

![Independent business review: policy version, expiry, immutable fingerprint and review controls](evidence/forced-surface-7309990-captures-2026-12-17/keyboard-route-1440-light-business-review.png)

The review frame exposes policy/expiry/fingerprint and independent controls; the complete request and binding assertions are in the raw test evidence.

| Unknown outcome | Recovered state |
| --- | --- |
| ![Unknown-outcome warning and Reconcile control](evidence/forced-surface-7309990-captures-2026-12-17/keyboard-operator-1440-light-unknown.png) | ![Verified badge and one execution attempt after recorded reconciliation](evidence/forced-surface-7309990-captures-2026-12-17/keyboard-operator-1440-light-recovered.png) |

The recovered frame shows Verified and one execution attempt; part of its timeline lies below the captured viewport. Use the linked audit/receiver records for the reconciliation event and stored-effect count rather than inferring them from a badge.

## Optional local rehearsal

First use the [guarded fresh-copy setup](LOCAL_PILOT_ACCEPTANCE.md#guarded-disposable-rehearsal). The original guide was source-checked; the later [automated UI rehearsal](https://github.com/shah-hussain-bangash/ai-security-governance/blob/3118bafdcf0009baf1f2649c5158cda41a828f5e/projects/nexus-ai-control/evidence/portfolio-rehearsal-7309990-2026-12-17/README.md) used disposable fixture state and the existing production build. The full fresh-copy recipe was not executed in that browser rehearsal; a [separate later GitHub setup/launcher check](https://github.com/shah-hussain-bangash/ai-security-governance/blob/adfd1fb02990257d96e74999a74627d309296ae9/projects/nexus-ai-control/evidence/github-recipe-7309990-2026-12-17/README.md) completed the exact command and an independent API purchase smoke, then stopped its owned console and removed private state. Default local setup uses the built-in reference policy and synthetic business adapter; live OPA HTTP and external-style HTTPS receiver records are separate scoped cases. The source UI uses the following controls; later generated references/timing will vary. Use the new loopback URL in a dedicated temporary browser profile. Never record the password, session cookies or private setup terminal.

1. Sign in as **owner@nexus.local** with the generated demo password. This fixture account acts as requester and, later, operator; it is not a separate least-privilege production requester identity. The distinct **reviewer@nexus.local** account supplies independent approval. The third seeded account is an auditor, not an invented operator login.
2. Select **Run governed action**, agent **Procurement Atlas**, tool **Purchase requests**. Confirm supplier **SUP-DEMO-104**, set amount **12500.00 USD**, and enter a clearly synthetic purpose. Keep **Normal result** for the first run. Select **Submit for policy evaluation** and retain the displayed action reference.
3. The request should be **Awaiting Approval**. Open **Human approvals → Find by request reference**, enter the retained **ACT-…** reference, select **Search history**, then open the matching **Review request** as requester: **Approve action** is disabled for self-review. No purchase should be dispatched while independent approval is outstanding. Select **Close dialog** before switching accounts.
4. **Sign out** inside the dedicated demo profile and sign in as **reviewer@nexus.local**. Open **Human approvals → Find by request reference**, enter that same **ACT-…** reference and select **Search history**. Open the matching **Review request**, inspect its full request/fingerprint/policy/expiry, enter a synthetic decision note and select **Approve action**. Distinct accounts are required; two tabs alone do not create independent sessions.
5. Close any review dialog, sign out and return as owner for the operator view. Open **Execution ledger** and the action. The worker may drain the saved queue before a UI refresh; queued admission is asserted in recorded tests, not guaranteed to remain onscreen. A normal synthetic result should become **Verified** with action/audit evidence.
6. For a separate fault case in this disposable synthetic environment, create a new request with the same business values and a distinct synthetic purpose. Expand **Synthetic failure scenario**, choose **Connector behaviour → Timeout after commit (unknown outcome)**, submit and repeat independent review. This is a deliberately new synthetic operation; it is not a retry of the first purchase.
7. In the operator's **Execution ledger**, open the new **Outcome Unknown** action. Preserve its reference and select **Reconcile** once. The built-in synthetic adapter reads the original stored result; it is not an external HTTPS GET in this manual route. Reopen/refresh the same action to inspect the verified result and reconciliation history. Do not create another purchase to discover an uncertain outcome. A real customer adapter needs its own accepted status/idempotency contract.
8. Stop only the new launcher's terminal with **Ctrl+C**, then close the temporary browser profile. Preserve that new demo directory privately if investigating a result. This guide does not delete state, stop other services or restore a database.

The source-backed starting points are the [browser purchase fixture](../backend/browser_tests/test_governed_purchase.py), [seeded local identities](../backend/nexus/cli.py), [loopback launcher](../backend/nexus/local.py) and [current workflow](FLAGSHIP_PURCHASE_WORKFLOW.md). The later automated rehearsal exercised the account switches, exact-reference review and two outcomes with the worker continuously running. It did not execute the new-checkout setup/launcher sequence or provide independent human acceptance.

## Automated rehearsal result

The [new scoped rehearsal](https://github.com/shah-hussain-bangash/ai-security-governance/blob/3118bafdcf0009baf1f2649c5158cda41a828f5e/projects/nexus-ai-control/evidence/portfolio-rehearsal-7309990-2026-12-17/README.md) passed one automated test covering normal and timeout-after-commit purchases in the same browser context/workspace. Each saved operation had one attempt, one MockBusiness result row and one call row; the second was reconciled without adding another call. Saved approval bindings, distinct approver and audit events were checked. Four new unedited captures are in that packet, separate from the earlier frames above.

Two initial attempts failed on an ambiguous unfiltered Review request selector after the first purchase, when approved and pending cards coexisted. Exact button text alone was insufficient. Both failures are retained; the guide and final probe now use the exact request-reference filter for requester and reviewer. This is a documentation/automation correction, not a product-code fix or a new full UI/accessibility campaign. All previous guide-validation receipts remain historical and unchanged.

## Architecture questions to answer honestly

- The SQL outbox makes intent/approval/claims durable, but it cannot make an external purchase part of the same SQL transaction. Receiver stable identity, idempotency/conflict behavior and authoritative scoped status are adapter obligations; there is no universal exactly-once guarantee.
- Current requester/reviewer eligibility, permission, fingerprint, policy version, expiry and destination are rechecked through dispatch authorization commit. Later revocation/cancellation cannot undo a sent purchase. The admission/locking design trades same-workspace write concurrency for an explicit authority boundary; this is not an accepted capacity/fairness result.
- SQLite is the local default; PostgreSQL has separate hosted coverage. A local timing or fixture backup is not an organizational SLO/RPO/RTO or off-host custody decision.
- Document-backed AI is a separate [bounded evaluation](evaluation/AI_REVIEW_HANDOFF_2026_12_16.md). Six actual calls/36 controls retain historical 389e63a scope; references/reviewer/semantic scores remain null. This deterministic purchase tour needs no live model call and claims no new model quality score or automatic citation-to-purchase binding.

## State of the release

The [source-bound CI run](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/49985034481) had 11 successful jobs at the assessed product; its original warnings/skips remain. The [documentation validation receipt](evidence/portfolio-demo-guide-2026-12-17/validation.json) records historical syntax/guard/link/image/source checks for the original guide revision; the later rehearsal above is a separate observation. Both images remain **HOLD**, findings **OPEN**, all **14 gates unaccepted**, and independent English–Arabic review **PENDING BY USER DECISION**. Full human/screen-reader/contrast/security/native/representative operations and authorized customer/IdP/secrets/cloud/production acceptance remain pending. No merge, primary upgrade, paid resource or deployment. Next decision: maintainer preservation/scope review and conditional overlapping-PR disposition. Synthetic local evidence is not production acceptance.
