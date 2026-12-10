# Workspace read deadlines

Local UI source `a001639614195904c47afb49f94061faf7603aa5`, tree `1f16d35bbc553f30451709623be0e1e5813b5d3d`, extends `e4468580a72e97197d509b3bd099bc89be755583` on 10 December 2026. [Source and artifact receipt](evidence/refresh-deadline-2026-12-10/receipt.json). Relevant checks ran on working files before the final source commit. After build/browser checks, only the standalone API cancellation test gained an explicit populated-context assertion; all 219 frontend checks were rerun successfully. Runtime and browser-test bytes stayed unchanged. The earlier local source commit was amended to bind that final test; the final SHA was not checked out during these runs.

The [previous refresh isolation](WORKSPACE_REFRESH_ISOLATION.md) retained healthy reads after a source failure but could wait indefinitely for a request that never settled. Each of the ten workspace summary reads now has an **eight-second deadline**, below the ten-second background poll interval. On expiry the read fails, its signal is aborted and healthy results are retained. The existing named warning and unavailable/cached states provide recovery through Refresh workspace. This supersedes the previous document's no-timeout limitation; its receipt remains historical and unchanged.

A promise race bounds even a reader that ignores cancellation. Every settled read clears its timer. The API helper accepts an optional signal and checks it again after body parsing, before a late auth error can clear the session. Only workspace reads supply this signal; existing writes and their server-side checks are unchanged. The latest-generation and captured-session checks still reject superseded/context-stale results.

## Verification and rendered result

**219 frontend checks passed**, zero failures/skips; production build passed with the existing bundle-size warning. New checks cover a stalled reader that ignores abort, healthy values retained, late resolution ignored, successful retry, fast-read timer cleanup and cancellation during body reading without late session invalidation.

**11 browser scenarios passed**, zero failures/errors/skips, in 70.598 seconds. The new case holds an actual browser registry request, uses the production eight-second deadline, observes one cancelled registry request, verifies loading becomes unavailable while a healthy overview timestamp loads, checks registration is withheld, and recovers the real registry on manual retry. It records no browser page errors or downstream effects. Existing ten scenarios, including partial failure, late response ordering, mobile/history and synthetic purchase workflow, also passed.

![Stalled registry becomes unavailable while healthy overview loads](evidence/refresh-deadline-2026-12-10/refresh-deadline-unavailable.png)

![Manual retry restores the real disposable registry](evidence/refresh-deadline-2026-12-10/refresh-deadline-recovered.png)

These are controlled synthetic after-change captures. No before-change stalled browser run was newly performed; the earlier unbounded behavior is established by its source. Reproduce from frontend using `npm.cmd test` and `npm.cmd run build`, then from backend using `python -m pytest browser_tests -q --junitxml=browser-results.xml` with trusted Chrome selected by `NEXUS_TEST_CHROMIUM`. Set `NEXUS_BROWSER_EVIDENCE_DIR` to save images. The focused case is `browser_tests/test_workspace_refresh.py::test_stalled_registry_read_times_out_without_blocking_healthy_sources_and_recovers`. Use disposable fixtures rather than operator accounts/data.

## Scope and remaining acceptance

The deadline covers the ten workspace summary reads only. It adds no deadlines to mutations, independently paged views or every service call. Browser timers require a responsive event loop. Aborting the client is best effort and does not prove server computation stopped. Supersession/unmount does not immediately abort reads; they remain bounded by their own deadline and guarded by existing generation/context checks. Healthy values merge when the batch settles or reaches its deadlines, rather than arriving progressively. Cached data may be stale; response validation is still limited to root shapes and selected summary fields.

| Area | Current evidence | Remaining dependency |
| --- | --- | --- |
| Workspace read deadlines | 219 frontend checks/build and 11 browser scenarios passed locally | Review exact source and receipts |
| Backend | Runtime unchanged; historical [integrated result](INTEGRATED_RETEST_2026_12_07.md) at 9cecca6 remains 2,715 passes / 31 skips | Future integration-tree full regression |
| Native worker | Prior integrated native/identity cases passed; original intermittent cause unconfirmed | Representative native acceptance and provenance |
| PostgreSQL | Not run after prior engine access denial; no approved disposable endpoint | Approved endpoint, without broader-access retry |
| Hosted CI / deployment / external connector | Not accepted here; connector remains synthetic | Exact-tree CI, approved sandbox and separately authorized deployment/load acceptance |
| Independent security / earlier restriction | Acceptance open; earlier unnamed restricted checks pending/unverified | Permitted independent review; no bypass or inferred clearance |

No push, PR, merge, deployment, cloud write, primary database/schema/credential change or expanded access. Companion drafts remain local and testing stays archived. Original primary running revision remains unverified.
