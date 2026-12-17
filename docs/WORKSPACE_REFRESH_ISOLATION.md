# Workspace refresh isolation

Local UI source `973e377cbad50be061186be70f52c8fbeae1000c` (tree `fcab9c23c541b3c3377f3b5a19f6a6ccb21cdd47`) extends `c0ddbfa4c8e38daf3e538bc9f1305eb0c1d64e67` on 7 December 2026. [Raw receipt](evidence/workspace-refresh-2026-12-07/receipt.json) binds source and eight evidence artifacts. The final working files were tested before committing; the new SHA was not checked out during the runs.

Previously, the workspace's ten reads used one `Promise.all`: a single failed read discarded every successful result. Overlapping refreshes could also let an older response replace newer data. Successful reads now merge into the current workspace; failed sources retain their last loaded values and are named in a persistent warning. A source that has never loaded shows an unavailable state in its dependent view instead of a false empty result. Manual refresh retries; a successful retry clears the source warning.

The generation guard reuses the existing request coordinator: automatic polling coalesces while a read batch is pending, explicit refresh supersedes an older batch, and only the latest generation in the captured session context may update state. Existing context remount/invalidation remains authoritative. Refresh warnings are separate from action errors; background polling no longer clears an action error. Successful actions still clear their earlier action error.

Overview, agents, tools, policies, evaluations, incidents and observability gate their source-dependent view until the corresponding first successful read. Independent paged history views remain available. Run action requires loaded agents/tools; the agent registration primary action is withheld when that registry has never loaded. Missing settings no longer imply a reference policy engine; missing operations counts no longer imply zero. A retained overview timestamp carries **(refresh failed)** after an overview read failure.

This is partial-failure handling after requests settle. It adds no request deadline, network abort or cancellation: a hung request still delays its batch. Cached data can be stale and server-side write validation remains unchanged. Shape checks cover object/collection roots and selected overview, operations and policy-engine fields; they are not complete response schemas.

## Observed verification

216 frontend tests passed, with zero failures/skips, and the production build passed with its existing bundle-size warning. Ten browser scenarios passed with zero failures/errors/skips in 63.949 seconds. The two new scenarios use disposable local state and controlled read responses to verify partial failure, cached values, recovery, private-error omission, explicit initial unavailable state, a usable independent ledger, disabled run action without agent data, stale snapshot wording and a held older response delivered after a newer one. Both report zero browser page errors and zero downstream effects. The eight existing scenarios also passed, including the synthetic purchase workflow and mobile/footer checks.

![Cached registry with named failed sources](evidence/workspace-refresh-2026-12-07/refresh-cached-agent.png)

![Retained overview snapshot explicitly marked](evidence/workspace-refresh-2026-12-07/refresh-overview-stale.png)

![Independent ledger during registry outage](evidence/workspace-refresh-2026-12-07/refresh-independent-ledger.png)

![Newer snapshot survives older response](evidence/workspace-refresh-2026-12-07/refresh-newer-snapshot-wins.png)

These are after-change captures of synthetic outages, not before-change screenshots. Earlier normal-state captures are retained in the [footer metadata record](CONSOLE_FOOTER_METADATA.md); no baseline outage was newly run. The defect comparison comes from the previous source implementation.

Reproduce with `npm.cmd test` and `npm.cmd run build` in frontend, followed by `python -m pytest browser_tests -q --junitxml=browser-results.xml` in backend using the trusted Chrome selected by `NEXUS_TEST_CHROMIUM`. Set `NEXUS_BROWSER_EVIDENCE_DIR` for screenshots. The focused selection is `browser_tests/test_workspace_refresh.py`. Browser fixtures use disposable accounts, database and synthetic connector state.

## Acceptance and remaining work

| Area | Observed status | Remaining dependency |
| --- | --- | --- |
| Partial reads and ordering | Implemented; 216 frontend checks/build and 10 browser scenarios pass locally | Review exact source and retained evidence |
| Backend regression | Runtime unchanged; historical [integrated retest](INTEGRATED_RETEST_2026_12_07.md) at 9cecca6: 2,715 passes / 31 skips | Fresh full run for future integration acceptance |
| Native worker | Earlier integrated native and identity cases passed; original intermittent failure cause unconfirmed | Representative platform acceptance and provenance |
| PostgreSQL | Not run; earlier engine access denial and no authorized disposable endpoint | Approved disposable endpoint; no broader-access retry |
| Hosted CI and deployment | Not triggered or accepted here | Exact-tree CI and separately authorized deployment/load acceptance |
| External business connector | Synthetic workflow only | Approved sandbox and connector acceptance |
| Security review and prior restrictions | Independent acceptance open; earlier unnamed restricted checks pending/unverified | Permitted independent review; no bypass or inferred clearance |

No primary workspace/database/credential changes, push, PR, merge, deployment or cloud writes. Companion drafts remain local and testing stays archived. The primary running revision remains unverified.
