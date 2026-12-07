# Integrated retest on the direct-worker revision

7 December 2026, Asia/Dubai. Checked-out source `9cecca64a4619d7e176dcd23df4d63d9ac533e90`, tree `55d1259f688dd3f135bbadd848d12f321fc373ed`. The current local regression passed. The checkout was clean before/after and all 625 tracked non-documentation files retained their raw hashes. [Receipt, source manifest and raw reports](evidence/integrated-retest-2026-12-07/receipt.json) preserve the exact scope. A later docs/evidence commit is not another application test run.

## Observed results

| Check | Result |
| --- | --- |
| Full backend on disposable SQLite | **2,715 passed, 31 skipped, 0 failures/errors**, out of 2,746 cases; 1152.9s. |
| Native cases inside that full run | Both inherited Ctrl+C modes passed the unchanged survivor/deadline/port checks. Real venv interpreter identity, environment/package preservation and stop completion also passed. |
| Frontend | 213 passed, 0 failed/skipped; production build exit 0. |
| Browser | Seven real disposable loopback scenarios passed, 0 failures/errors/skips; 49.9s. |
| Generated roadmap | Matches source definitions, exit 0. |
| Historical evidence audit | 61 original-commit source hash checks and 207 artifact checks match current Git/working bytes. |

Environment: Windows, Python `3.14.8`, SQLite `3.50.4`; installed package versions are in the start manifest. Existing Starlette/httpx deprecation and Vite bundle-size warnings remain. Browser evidence uses trusted installed Chrome, fresh synthetic workspaces and owned workers. Procurement scenarios exercise synthetic effects; storage-only unknown/collision fixtures do not claim real worker history. Selected fresh screenshots and full browser JUnit are included.

Skipped cases are not passes:

| Cases | Recorded reason |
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

## Relationship to the earlier failure

The [earlier full run](LOCAL_REVIEW_HANDOFF.md) at 05553ab remains 2,699 passes, 31 skips and one Windows survivor failure. Its original assertion did not capture the survivor's identity. The [ownership guards](NATIVE_PROCESS_OWNERSHIP.md) and [direct venv worker handle](DIRECT_WORKER_SUPERVISION.md) are verified changes, but no record proves which caused or explains that earlier failure. Both native cases and the deterministic identity case passed within this fresh full suite. This establishes the current local result, not a causal fix, a guarantee against intermittence or representative/hosted native acceptance. Historical failed reports are retained unchanged.

## Review package and evidence boundaries

The refreshed combined patch starts from recorded PR118 checkout `624c4108751a5996d9b862e213bf625ebe1294a1` and includes the local UI/history/reference/overview/navigation work, measurements, native ownership/worker supervision changes and dated evidence. It is not a fresh remote-main or merge result. Export metadata records the tested tree, final packaging tree, patch hash and temporary-index application/tree-equality check. No source checkout or primary workspace mutation is needed for that check.

The supported historical receipt schemas cover 61 source hashes and 207 artifact hashes. `docs/evidence/focused-2026-12-04/receipt.json` uses a different older schema and is explicitly listed as unvalidated by this audit; its acceptance is not inferred. The prior evidence-byte correction preserves raw log/measurement/JUnit data; original receipts and incremental patch outputs retain their dated scopes. All new packet files are byte-checked against committed Git blobs. The local companion drafts stay unpublished and the testing repository stays archived.

The original existing-account c89707b/schema 11 workspace is separate and unchanged; its running revision remains unverified. The reviewed app stays schema 12 with no new index migration. PostgreSQL was not run under prior Docker access denial, with no approved disposable endpoint/native psql available. No broader-access retry or remote service/schema was started. Exact intended integration-tree hosted CI, other platforms/Python3.12, independent security/native provenance, external business sandbox, representative load and deployment/rollback acceptance remain open. Earlier unnamed restricted checks remain pending/unverified. No merge, publication, cloud write or deployment occurred.

Reproduce using pinned dependencies and fresh fixtures, leaving operator database inputs unset. From backend: `python -m pytest tests -q -ra --junitxml=backend-results.xml`. From frontend: `npm.cmd test` and `npm.cmd run build`. Then backend: `python -m pytest browser_tests -q --junitxml=browser-results.xml`; use installed trusted Chromium. From root: `python scripts/export_production_roadmap.py --check`.
