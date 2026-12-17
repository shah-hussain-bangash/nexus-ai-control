# Consolidated local verification and review handoff

[Current consolidated review — 10 December 2026](CURRENT_REVIEW_2026_12_10.md) binds the latest UI and the historical full-backend scope, current package and remaining acceptance gates. This document retains its original milestone scope.

[Later integrated retest](INTEGRATED_RETEST_2026_12_07.md) on 9cecca6 passed the current full local suite, including both native Ctrl+C cases. It does not explain or erase the earlier failure recorded below.

[Direct worker follow-up](DIRECT_WORKER_SUPERVISION.md) removes the Windows worker redirector while preserving venv context. Local identity/native checks pass; the original full-run failure remains unconfirmed and is not replaced.

[Native ownership follow-up](NATIVE_PROCESS_OWNERSHIP.md) adds process-creation identity guards and bounded native checks. It does not replace the full-run failure or establish its cause; application runtime is unchanged.

7 December 2026, Asia/Dubai. Full checked-out source `05553abbcf11994e62364fb16ffdb2497534e5d5`, tree `6ec7972623a334a22cb9aeadd770202128afb918`. **The full backend run is not a pass: native Windows shutdown remains unresolved.** Raw results, source manifest, environment and artifact hashes are in the [receipt](evidence/local-review-2026-12-07/receipt.json). No merge, hosted CI, security or deployment acceptance is implied.

## Recorded results

| Check | Outcome |
| --- | --- |
| Full SQLite backend suite | **2,699 passed, 31 skipped, 1 failed**, 0 errors; 2,731 cases in 974.4s. |
| Frontend on the same source | 213 passed, 0 failed/skipped; production build exit 0. |
| Browser on the same source | Seven passed, 0 failures/errors/skips in 46.1s; real disposable loopback APIs, trusted installed Chrome and owned workers. |
| Roadmap generation | Matches source definitions, exit 0. |
| Pinned backend distributions | All ten installed versions match repository pins. This is not vulnerability/provenance acceptance. |
| Native follow-up | Four focused runs, eight cases passed after test-only diagnostic instrumentation. **They do not erase the full-run failure or establish its cause/fix.** |

The checkout was clean when the full checks began. Python `3.14.8`, SQLite `3.50.4`, Windows. Application runtime remains unchanged. After the full run, only [native test diagnostics](../backend/tests/test_windows_local_shutdown.py) changed in `62b8cf60bb9170641c90abdef98e71bcb62ae0bd`; the other 511 recorded source/test/tool/lock files retain their initial hashes. Existing Starlette/httpx deprecation and Vite bundle-size warnings remain. No new performance experiment was run.

## Native failure and next dependency

`test_windows_ctrl_c_stops_api_and_worker_after_verified_action[False]` failed because an owned process handle remained alive after Ctrl+C, launcher exit and the existing wait deadline. API and worker logs contain their shutdown messages, but the original assertion did not record which held child survived. The test's existing finally block handled its owned cleanup. The inherited-ignore=True case passed in the full run.

The follow-up keeps the same survivor assertion and wait; it records survivor PID/image names from already-held owned handles when a failure occurs. Both inherited-ignore cases passed in all four bounded follow-up runs, leaving the original failure unconfirmed. No production shutdown behavior was changed and the test was not skipped/weakened. The next native occurrence should provide process identity evidence for diagnosis; run the intended tree on the Windows CI lane and representative host before closing this gate. These local passes are not proof of a shutdown fix.

Raw [full-run JUnit](evidence/local-review-2026-12-07/full-backend-results.xml), native console logs and all four follow-up reports are retained. The 31 skipped cases are not passes:

| Cases | Recorded skip reason |
| ---: | --- |
| 9 | Creating symlinks requires Windows privileges on this host. |
| 1 | POSIX process shutdown assertion; Windows wrapper needs native smoke testing |
| 1 | POSIX process-group deadline assertion; not available on Windows |
| 8 | PostgreSQL row-lock evidence requires a live PostgreSQL server. |
| 1 | Requires the disposable Linux GitHub PostgreSQL service; never selects local operator data. |
| 6 | Set NEXUS_KEYCLOAK_HOME to run real Keycloak protocol tests. |
| 3 | Set OPA_BIN to run the real OPA HTTP integration. |
| 1 | Tesseract binary required for real OCR acceptance |
| 1 | This Windows identity cannot create symlinks. |

## Combined review scope

The combined patch starts from the previously recorded PR118 checkout `624c4108751a5996d9b862e213bf625ebe1294a1`, not freshly verified remote main. It includes the [work-focused UI](WORKSPACE_CLARITY_2026_12_07.md), bounded [action](ACTION_HISTORY.md)/[approval](APPROVAL_HISTORY.md) history, [explicit request references](HISTORY_REFERENCE_LOOKUP.md), [SQL overview aggregation](OVERVIEW_AGGREGATION.md), [full-history unknown counts](OVERVIEW_ATTENTION.md), [unknown-outcome](UNKNOWN_OUTCOME_SHORTCUT.md)/[pending-review](PENDING_REVIEW_SHORTCUT.md) shortcuts, disposable measurement tooling and this test diagnostic/evidence handoff. Historical timing/feature reports retain their original source scopes. The application stays schema 12 with no new index migration; the original existing-account schema 11 workspace is separate and untouched.

## Evidence portability correction

The audit verifies 53 historical source-file hashes against their original commits and 108 saved artifact blobs against the corrected review bytes. Nine logs and three measurement JSON files had receipts bound to raw CRLF working bytes while Git stored LF-normalized payloads. Retained originals restore those recorded hashes. Evidence attributes now preserve exact bytes across platforms; files remain readable locally and travel as binary patch payloads. Original receipts and test outcomes were not rewritten. Historical commits/earlier incremental patches remain unchanged and retain that packaging limitation.

Twenty-two referenced historical XML reports and five hash-matching frontend logs were also retained in local outputs but missing from repository evidence folders. They are now included beside their receipts, including failed runs. The new combined patch carries the corrected artifacts. Export metadata records patch hash, base, final review tree and a temporary-index application/tree-equality check; the actual worktree is left unchanged by that check.

## Remaining acceptance and reproduction

Use the combined patch at its recorded 624c410 base, or individual patches at their respective parents. Companion changes remain local drafts, the testing repository stays archived and unrelated project/root ordering is preserved. No push/PR/merge, deployment, external account write or primary credential/database change was performed.

PostgreSQL is not run under prior Docker configuration/engine denial; native psql was unavailable and no approved disposable endpoint was supplied. Native shutdown, intended integration-tree hosted CI, other platform lanes, independent security/native provenance, external sandbox, deployment/rollback and representative load gates remain open. Earlier unnamed restricted checks remain pending/unverified; no expanded-access retry/bypass. The primary's running revision remains unverified.

From backend with pinned requirements and fresh fixtures: `python -m pytest tests -q -ra --junitxml=full-backend-results.xml`; focused native checks: `python -m pytest tests/test_windows_local_shutdown.py -q --junitxml=native-results.xml`. From frontend: `npm.cmd test` and `npm.cmd run build`; then backend: `python -m pytest browser_tests -q --junitxml=browser-results.xml`. From root: `python scripts/export_production_roadmap.py --check`. Leave operator database inputs unset; do not target an existing-account workspace.
