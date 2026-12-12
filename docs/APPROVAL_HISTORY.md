# Bounded approval history and deadline-aware review

Follow-up: [history query measurements](HISTORY_QUERY_EVALUATION.md) record synthetic SQLite plans/timings and temporary indexes on unchanged runtime code. PostgreSQL remains unverified because local Docker access was denied. No application index migration was added; this report's functional/UI measurements retain their original source scope.

Local milestone, 7 December2026. Final application source `7117bf659c7fecefbe6b5f5b5894c3c081f00692`, tree `3fe78c8bf066bcc5e33353774d8ae151abdc21f8`, extends local review `7536e9e` through implementation `f22f416` and a focused refresh correction. No push, new PR, merge, deployment or primary-workspace upgrade. Earlier [action history](ACTION_HISTORY.md) and [workspace UI](WORKSPACE_CLARITY_2026_12_07.md) measurements retain their original source scopes.

## What changed

The console previously downloaded every approval on each workspace refresh and searched them in the browser. It now fetches25 review requests at a time from `/v1/approval-history`, with server search, review-status filtering, previous/next navigation and loading/error/recovery feedback. The existing `/v1/approvals` endpoint and its list shape remain available to existing callers; the console no longer downloads that legacy full list.

The navigation badge comes from the overview's count of unexpired pending reviews, independently of how many rows are loaded. That count now uses a SQL aggregate rather than materializing approval objects. A60-request browser scenario displays25 on page1, locates the oldest on page3 or by Arabic purpose text, independently approves that request and verifies that the badge falls to59. Approval records a decision; the stopped worker produces **zero downstream effects** in this scenario. Existing browser scenarios separately verify actual synthetic execution and uncertainty/reconciliation.

![Find an older approval by Arabic text](evidence/approval-history-2026-12-07/older-search.png)

[Page3](evidence/approval-history-2026-12-07/page-three.png) · [Recorded decision](evidence/approval-history-2026-12-07/recorded-decision.png) · [Mobile](evidence/approval-history-2026-12-07/mobile.png) · [Recovery](evidence/approval-history-2026-12-07/recovery.png) · [Source-bound receipt](evidence/approval-history-2026-12-07/receipt.json).

## Expiry behavior and concurrency boundary

The legacy approval GET already persisted expiry. The new page preserves that behavior for **returned overdue pending reviews only**, not the entire backlog or the one-row lookahead. Deadline-aware SQL filtering treats overdue pending reviews as expired even before they are visited, so Pending excludes them and Expired can find them. Pending counts also exclude them without requiring a visit.

For each returned overdue pending review, a conditional update requires the original pending state, version and elapsed deadline. Only a successful transition increments the version and appends `approval.expired`. Its paired action changes to expired only if it is still awaiting approval; a later action outcome is preserved. The legacy endpoint reuses this helper. A disposable two-thread legacy/paged GET check records one expiry event and one version increment. This is a bounded SQLite concurrency regression, not a claim of independent distributed-systems acceptance.

Unvisited overdue rows can remain physically pending until visited through the new page or the legacy list. They are **not valid approval authority**: the unchanged decision API rejects elapsed deadlines, and the worker rechecks approval/policy/access before dispatch. An Approved review status denotes a recorded decision, not a verified business effect or indefinitely valid dispatch authorization.

The new GET is therefore **not strictly read-only**: returned expiry transitions, paired waiting-action updates and audit events commit together in its transaction. There is no connector call, background expiry service or schema migration. Invalid cursors and invalid inputs are rejected before expiry work. The action-history endpoint remains read-only.

## Endpoint and UI contract

| Contract | Implemented behavior |
| --- | --- |
| Authentication and scope | Existing human-session and current environment-membership checks on each request. Explicit organization/environment predicates constrain both approval and joined action, and agent-name lookup. |
| Text search | `q`: at most120 characters and12 words; all words must match at least one searchable field. APR/ACT references, effective review status, business reference, supplier, amount, currency, purpose and current agent name. Literal `%` and `_` are escaped. Arabic text is covered. No comment/audit/credential bodies are searched. |
| Review status | `all`, `pending`, `approved`, `rejected`, `changes_requested`, `expired`. Existing action-history filtering also now accepts `changes_requested`. |
| Bounded response | `limit`: default25, allowed1–100; response includes `items`, `has_more`, `next_cursor`, `limit`. Each item preserves public review fields, nested public action, `self_review` and current action `agent_name`. No invented total count. |
| Continuation | `(created DESC, id DESC)` keyset pages. Signed15-minute cursor, distinct namespace from action history; binds actor, workspace, environment, normalized query, status and page size. Expired/invalid/mismatched cursors receive a generic recovery response. |
| Independent review | Existing decision route, CSRF, reviewer role, requester separation, exact payload hash, policy/expiry and expected version remain authoritative. The paged result contains the original review identity/version/hash used by that route. |
| Refresh | Manual refresh and successful operations restart paging. The approval view refreshes its current page every10seconds while mounted, retaining query/cursor navigation. Action history retains its existing manual refresh behavior. This is a live view, not a frozen snapshot. |
| Browser response ordering | Shared history component ignores responses from older requests or an unmounted context; existing session-context checks remain. Action history's delayed-response regression still passes after sharing the component. |
| Focus during refresh | Same-page refresh retains the current matching result instead of unmounting it. Results are bound to the request path, so a new search/page does not display another search's rows. A real automatic refresh preserves focus on an unchanged Review request button. |

Search input direction is automatic and saved-query text is isolated with `bdi`. Navigation remains English; full Arabic interface, RTL, assistive-technology and device acceptance are separate. The390px queue check passes without document-width overflow.

## Readability finding and fix

Rendered review cards exposed a faint purchase amount in the light theme. The new contrast assertion measured **1.731:1**, then failed. A targeted theme-aware amount-text rule raises the measured ratio to **9.017:1**, passing the same4.5 threshold. The original failure remains in the receipt; this is a specific text fix, not a whole-application WCAG assessment.

| Before amount-text fix | Final amount text |
| --- | --- |
| ![Faint amount in the intermediate paged layout](evidence/approval-history-2026-12-07/amount-before.png) | ![Readable amount in the final paged layout](evidence/approval-history-2026-12-07/older-search.png) |

The before image shows the intermediate paged implementation before the color correction, not an unmodified7536e9e UI. Its runtime source matches the initial implementationf22f416 except that `frontend/src/actionHistory.css` retains the7536e9e style bytes; the later focus correction is not in that intermediate image. Source scope and screenshot hashes are recorded separately.

A further keyboard check reproduced focus loss during the10-second automatic refresh because the loading state unmounted the card. The final shared component retains matching same-page content while refreshing and marks it busy; a real timer-driven response now leaves the unchanged review button focused. Query/page changes still fence unrelated rows, and earlier response ordering remains covered. This is a specific keyboard regression correction, not complete accessibility acceptance.

## Observed checks and reproduction

| Check | Result |
| --- | --- |
| New approval API cases | **23 passed**,0 skips/failures/errors; included in the larger selection. Paging across65 tied rows; older references/Unicode/literal fields; effective deadline filters; returned-page-only expiry; repeated/concurrent expiry; preservation of later action outcomes; self-review, version and changes-requested decisions; scoped cursors and membership denial. |
| Backend regression | **200 passed**,0 skips/failures/errors. Includes both history APIs, control plane, runtime/environment context and switching, existing completion/readiness history, flagship purchase, completion fences and operational evidence. Disposable SQLite only. Existing Starlette/httpx deprecation warning remains. |
| Frontend | **208 passed**,0 failures/skips; TypeScript/Vite build passed on Node24.21.0. Existing >500kB chunk advisory remains. |
| Browser | **5 passed**,0 skips/failures/errors on the final focus-corrected source. Existing three business-outcome scenarios and action-history traversal/recovery, plus60-request approval paging, independent decision, current pending count, zero legacy full-list downloads, stopped-worker zero effects,390px reflow, contrast, actual automatic-refresh focus and controlled-load recovery. |
| Earlier failed API test | Initial22-case run:21 passes/1 failure. A synthetic fixture changed the request purpose without recomputing its bound hashes, so the real exact-payload guard correctly refused review. Corrected fixture hashes; no guard was weakened. A concurrent-expiry case was then added. |
| Earlier contrast failure | One new browser assertion failed at1.731 before the amount-text rule. The prior five-scenario browser run had passed before adding that assertion; it is not counted as a contrast pass. Final same assertion passes at9.017. |
| Earlier focus failure | A new browser assertion waited for an actual automatic page refresh and failed because the unchanged review button was no longer focused. The final same assertion passes. The preceding five-pass browser receipt did not cover this focus check. |
| Broader acceptance | No new hosted CI, PostgreSQL run, representative query-load benchmark, independent security review, external sandbox or deployment acceptance. |

Local runs preceded their respective application commits. Backend bytes were unchanged betweenf22f416's200-test run and final7117bf6; final frontend/build/browser checks cover the focus correction. The receipt binds those source/test checkout bytes to normalized committed source; a later documentation commit does not establish another application test run. Python3.14.8 and trusted installed Chromium were used in a disposable local environment.

From `frontend`, with locked dependencies installed:

```powershell
npm.cmd test
npm.cmd run build
```

From `backend`, with development/browser requirements and a trusted Chromium available:

```powershell
python -m pytest tests/test_approval_history.py tests/test_action_history.py tests/test_control_plane.py tests/test_runtime_context.py tests/test_core_environment_context.py tests/test_local_switching.py tests/test_completion_history.py tests/test_readiness_history.py tests/test_flagship_purchase_workflow.py tests/test_execution_completion_fence.py tests/test_execution_operational_evidence.py -q --junitxml=approval-regression.xml
python -m pytest browser_tests -q --junitxml=browser-results.xml
```

`NEXUS_BROWSER_EVIDENCE_DIR` captures screenshots; `NEXUS_TEST_CHROMIUM` may select an existing trusted Chromium executable. Leave production database inputs unset. Do not run setup or migrations against an existing-account workspace for this demonstration.

## Implementation and acceptance status

| Item | Status / next dependency |
| --- | --- |
| Server-side action and approval history | Implemented locally with bounded pages and explicit live-view semantics. Approval and execution statuses remain separate. |
| Expiry transition | Existing deadline behavior preserved and guarded for returned records. Full backlog sweep, worker-driven expiry or retention are not introduced. |
| Readability | Specific light-theme purchase-amount defect fixed and measured; broader contrast/accessibility remains open. |
| PostgreSQL and scale | Exact-revision PostgreSQL checks and representative query plans/load remain pending. Search/join/sort may scan substantial data; no index/schema or latency/scale claim. The legacy full-list endpoint remains unbounded, and unrelated overview action aggregation is unchanged. |
| Integration | Local source extends stacked unmerged review work. Review the intended integration tree and run hosted CI before claiming that scope. No merge or publication. |
| Security and external acceptance | Existing vulnerability/native provenance, institutional identity, managed secrets/egress, external connector and deployment recovery gates remain open. Functional regressions do not close them. |
| Historical platform restriction | Earlier unnamed content-restriction checks remain pending/unverified. No such restriction occurred in the listed checks; prior blocks are not cleared. |

[Backend query/expiry helper](../backend/nexus/approval_history.py) · [Shared history UI](../frontend/src/ActionHistory.tsx) · [API regressions](../backend/tests/test_approval_history.py) · [Browser scenario](../backend/browser_tests/test_approval_history.py).
