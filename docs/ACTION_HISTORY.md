# Search and page through action history

Current follow-up: [bounded approval history](APPROVAL_HISTORY.md) closes the separate approval-page gap and adds `changes_requested` to the action-history outcome filter. The200-backend/five-browser verification belongs to that follow-up; the original measurements below remain scoped to `e2f27db`.

Local milestone, 7 December2026. Application source `e2f27dbc9c14f2ce36d57b0cf76f24fba7780290`, tree `17b63cfa8779ce40028980347456eb0f4c5f5a51`, extends local review `6724531`. No push, PR update, merge, deployment, primary schema upgrade or independent security acceptance. The prior [workspace clarity report](WORKSPACE_CLARITY_2026_12_07.md) retains its original test/source scope.

## Problem and resulting behavior

The ledger previously searched only the latest100 actions already loaded into the browser. An older request could exist in the database and still produce an empty search result. The ledger now searches all matching saved actions in the selected workspace/environment through a bounded server endpoint, with25 rows per page, previous/next controls, saved-query feedback and explicit loading/error/recovery states. The existing `/v1/actions` list and its response shape remain unchanged for other callers; the overview still uses that recent-record view.

The browser regression creates110 denied synthetic requests through the actual local API. It confirms that the oldest request is absent from the legacy100-row response, reaches it on page5 in the new ledger, then finds it directly using Arabic purpose text. All110 requests are policy-denied and create **zero synthetic business effects**. The separate procurement browser scenarios still exercise review, worker replacement, verified/failed/unknown outcomes and reconciliation.

![Search finds a request beyond the legacy cutoff](evidence/action-history-2026-12-07/older-search.png)

[Page5](evidence/action-history-2026-12-07/page-five.png) · [Mobile view](evidence/action-history-2026-12-07/mobile.png) · [Recovery state](evidence/action-history-2026-12-07/recovery.png) · [Source-bound receipt](evidence/action-history-2026-12-07/receipt.json).

## Implemented contract

`GET /v1/action-history` uses the same authenticated human-session and current-environment membership checks as the existing actions API. It performs no writes, connector calls or migrations.

| Input | Behavior |
| --- | --- |
| `q` | At most120 characters and12 whitespace-separated words. Words must all match at least one permitted field. Case-insensitive matching follows database lowercasing; Arabic text matches directly. Literal `%` and `_` are escaped, not wildcard operators. |
| Searchable fields | Action ID/ACT reference, business reference, status, decision, action type, supplier, amount, currency, purpose and **current** agent name. No audit bodies, credentials or hidden idempotency fields are searched. |
| `status` | `all`, `awaiting_approval`, `queued`, `executing`, `denied`, `rejected`, `expired`, `failed`, `blocked`, `outcome_unknown`, `verified`. |
| `limit` | Default25; validated range1–100. The UI uses25. |
| `cursor` | Optional signed continuation, at most2048 characters;15-minute expiry. Bound to user, organization, environment, normalized search, outcome and page size. A changed scope/filter, invalid signature, malformed position or expired token returns a generic400 `INVALID_CURSOR`. |
| Response | `items`, `has_more`, `next_cursor`, `limit`. Each item preserves the existing public action fields and adds the current `agent_name`. No total count is fabricated. |

Rows sort by `(created DESC, id DESC)`, and continuation compares both values. This avoids duplicate/omitted rows caused by timestamp ties in an otherwise unchanged result set. This is a **live traversal**, not a frozen database snapshot: newly inserted or status-edited records can alter later pages. Start at the latest requests to refresh the traversal. Agent names are current metadata, not names pinned at action creation. Cursor signatures provide integrity, not encryption.

The server applies explicit organization/environment predicates to action rows and agent-name lookups in addition to the existing bound ORM scope. Access is checked again on every page; possession of a cursor does not grant access. Cursor use by another actor/workspace/environment is refused. A removed environment assignment blocks the request. These automated checks are functional regression evidence, not independent security sign-off.

## UI and source map

- [Backend page query and endpoint](../backend/nexus/action_history.py): scoped literal search, bounded query results, deterministic continuation and current names in one additional batch query.
- [Endpoint registration](../backend/nexus/app.py): adds the new read route without changing the legacy actions endpoint.
- [Ledger component](../frontend/src/ActionHistory.tsx): explicit text application; outcome changes and refresh restart paging; earlier responses are ignored after a newer request or unmount. Existing client session-context validation and component keys also fence context changes.
- [Console wiring](../frontend/src/main.tsx): reuses the action table and evidence dialog; manual workspace refresh and successful operations refresh the paged history. The periodic overview refresh does not silently reset page navigation.
- [Backend regressions](../backend/tests/test_action_history.py) and [browser history scenario](../backend/browser_tests/test_action_history.py).

The search input uses automatic text direction and the saved query is isolated with `bdi`. English navigation and broader Arabic/RTL acceptance remain separate. A390px browser viewport has no document-width overflow; the ledger table retains its own horizontal scrolling. Keyboard evidence opening and the earlier business workflow remain covered.

## Observed verification

All final runs preceded the application commit. The receipt records raw checkout hashes and verifies normalized committed bytes against those same source/test files. Historical results for624c410 or28954c1 do not establish results for this milestone.

| Check | Observed result |
| --- | --- |
| New history API tests | **19 passed**,0 skips/failures/errors. Older-than100 search;130-row traversal with tied timestamps; field/Unicode/literal search; bounded inputs; cursor and access isolation. Included in the larger selection below. |
| Targeted backend regression | **165 passed**,0 skips/failures/errors. Includes history, existing control plane, runtime context, local switching, completion/readiness history and flagship purchase tests. SQLite disposable state only. Existing Starlette/httpx deprecation warning remains. |
| Frontend | **208 passed**,0 failures/skips; TypeScript/Vite build passed. Existing >500kB chunk advisory remains. Node24.21.0; Python3.14.8; trusted installed Chrome. |
| Browser | **4 passed**,0 skips/failures/errors. Three business-outcome scenarios plus full-history search/paging, outcome reset, mobile reflow, failed-load recovery and a delayed earlier response that cannot erase a newer result. |
| Earlier failure | Initial API run:18 pass/1 failure because the test assumed the existing environment-switch helper returned an HTTP response; it actually returns a dictionary. Corrected test expectation, no application workaround. Original failed JUnit hash retained. |
| Hosted CI/PostgreSQL/security/performance | Not run for this local revision. No new hosted CI, PostgreSQL acceptance, query-load benchmark or independent security acceptance is claimed. |

From `frontend` after installing the locked dependencies:

```powershell
npm.cmd test
npm.cmd run build
```

From `backend`, in a disposable development environment with browser dependencies and trusted Chromium available:

```powershell
python -m pytest tests/test_action_history.py tests/test_control_plane.py tests/test_runtime_context.py tests/test_core_environment_context.py tests/test_local_switching.py tests/test_completion_history.py tests/test_readiness_history.py tests/test_flagship_purchase_workflow.py -q --junitxml=history-regression.xml
python -m pytest browser_tests -q --junitxml=browser-results.xml
```

`NEXUS_BROWSER_EVIDENCE_DIR` enables screenshots; `NEXUS_TEST_CHROMIUM` can select an existing trusted Chromium. Leave production database inputs unset. The existing-account workspace, credentials and services were not opened, restarted or upgraded during this follow-up.

## Acceptance and remaining work

| Item | Status / next dependency |
| --- | --- |
| Full action-history query and navigation | Implemented locally and verified with disposable SQLite/browser fixtures. The prior latest100 search gap is closed for the execution ledger. |
| PostgreSQL behavior | Query uses the existing SQLAlchemy JSON/string/keyset patterns, but this milestone was not run against PostgreSQL. Verify the exact branch on a disposable PostgreSQL service or hosted CI before claiming that scope. |
| Larger histories | Leading substring/JSON searches and sorting can scan substantial data. No new index or schema change. Measure a representative authorized corpus and query plans before deciding on indexes or dedicated search storage. No latency/scale claim. |
| Approval history | Approval text/status filtering remains the existing browser workflow; this endpoint pages actions only. A bounded server-side approval history is a separate follow-up. |
| Publication/integration | Local branch remains stacked on unmerged review work. Review this delta and run CI on the intended integration tree; no merge/deployment authorized here. Companion drafts remain local. |
| External, security and operations gates | Earlier sandbox, vulnerability/native provenance, identity, secrets/egress, accessibility and deployment recovery dependencies remain open. No disposition changed. |
| Historical platform restriction | The earlier content-restriction checks remain unnamed and unverified. No such restriction occurred during these listed checks; this does not clear prior blocks. |
