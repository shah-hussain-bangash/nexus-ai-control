# History query measurements and PostgreSQL handoff

[Explicit reference lookup follow-up](HISTORY_REFERENCE_LOOKUP.md) adds request-ID equality/prefix predicates separately from broad text search, using existing ID indexes with no runtime schema/index migration. Scope and cursor binding still apply; the client requires server confirmation and exposes full references for collisions. New measurements and evidence have their own source scope; historical results below are preserved. PostgreSQL/hosted CI and deployment acceptance remain pending.

Local investigation, 7 December2026. Benchmark/tool source `56dcacd52bee57f1924531e4d7f81626b06eb704`, tree `6a70d1f27b6427cec4b5dc64f670c2db0c133f1d`, extends `b1326e8`. Application runtime files are unchanged from the preceding [approval-history milestone](APPROVAL_HISTORY.md). Measurements ran before the tool commit with `b1326e8` as HEAD; the script hash and runtime-file hashes bind the tested bytes to the committed tool and unchanged application. No application index migration, primary database change, source publication or deployment.

## PostgreSQL verification — unavailable

Docker is installed, but both the server-version and local image-inventory checks returned permission-denied messages for Docker configuration access and the engine pipe. A native `psql` client was not found on PATH, and no separately authorized disposable database endpoint was supplied. No PostgreSQL server/container/schema or PostgreSQL tests were started. No broader-access retry was requested.

| Attempt | Observed outcome |
| --- | --- |
| `docker version --format '{{json .Server}}'` | Server output `null`; configuration and engine API access denied. |
| `docker image ls --format '{{.Repository}}:{{.Tag}} {{.ID}}' postgres` | Engine API access denied; image availability unverified. |
| Actual PostgreSQL history/expiry regression | **Not run**. This gate remains open. SQLite functional or performance results do not populate it. |

The existing [PostgreSQL CI job](../.github/workflows/ci.yml) already provisions a disposable PostgreSQL16 service, sets the schema-creation opt-in and runs the full backend suite. The new history tests are included by normal collection. The next action is to verify the exact intended review/integration tree on that job, or use an explicitly approved disposable service with the existing [test fixture gates](../backend/tests/conftest.py). Do not copy an operator `.env` or point those fixtures at the primary workspace database. No hosted run was triggered in this milestone.

## SQLite experiment — completed

The new [opt-in measurement script](../scripts/measure_history_queries.py) creates a fresh schema12 SQLite fixture inside an owned temporary directory, uses actual authenticated in-process API calls and captures the SQL passed to SQLite for `EXPLAIN QUERY PLAN`. It never calls `Settings.from_env`, accepts no database URL and starts no worker. One API-created proposal is adjusted for the corpus; the remaining records are bulk synthetic storage fixtures, not a history of actual business executions.

Each dataset contains the requested target number of actions **and** approvals in the visible staging scope, plus10% in another environment and10% in another workspace. All deadlines are in the future; measured approval requests do not perform expiry writes. State hashes over all Action, Approval and Audit records match before/after, returned-page hashes match between strategies, hidden-scope searches return zero rows and downstream effects remain zero. Both owned fixture directories were verified and removed; no fixture database is retained as a deliverable.

The experiment compares the normal schema with two indexes added **only to that disposable fixture**:

```sql
CREATE INDEX benchmark_actions_scope_order
  ON actions (org_id, env, created DESC, id DESC);
CREATE INDEX benchmark_approvals_scope_order
  ON approvals (org_id, env, created DESC, id DESC);
```

Both strategies run `ANALYZE`. The baseline runs first; each case has two warmups and seven measured sequential requests. This fixed order, host background activity, small sample and warm caches limit causal/statistical conclusions. The53 functional checks include a two-fixture test showing that experimental indexes do not leak into the next fresh baseline's SQLAlchemy metadata/schema.

## Selected observed results

Median milliseconds for authenticated in-process ASGI/TestClient requests, including application authentication, query, serialization and middleware. Table sizes refer to each visible target table; the10,000 case has12,000 total actions and12,000 total approvals including distractors, and the25,000 case has30,000 of each. Raw samples, all14 cases per strategy/dataset, response sizes, query parameters and actual plans are retained in [measurements.json](evidence/history-query-2026-12-07/measurements.json).

| Target rows per table | Request | Normal schema p50 ms | Temporary indexes p50 ms |
| --- | --- | ---: | ---: |
| 10,000 | Action first page | 30.140 | 8.227 |
| 10,000 | Approval first page | 37.958 | 8.164 |
| 10,000 | Pending approval page | 37.739 | 9.120 |
| 10,000 | Older action reference through text search | 75.745 | 75.920 |
| 25,000 | Action first page | 50.358 | 8.221 |
| 25,000 | Approval first page | 70.224 | 7.668 |
| 25,000 | Pending approval page | 68.090 | 7.590 |
| 25,000 | Older action reference through text search | 182.507 | 187.373 |
| 25,000 | Older approval reference through text search | 188.816 | 186.896 |
| 25,000 | No-match action text search | 180.766 | 185.427 |

The normal first-page plans use a scope lookup followed by `USE TEMP B-TREE FOR ORDER BY`. With the temporary indexes, action pages use `benchmark_actions_scope_order`; approval pages begin with `benchmark_approvals_scope_order` and join actions by ID. Those shown first-page plans no longer contain the temporary order-by tree.

The broad multi-field substring/reference searches still inspect substantial scoped data. The index experiment did not materially improve them. An older reference supplied through the current `q` contract searches other fields too; replacing that query with an ID-only lookup would change its semantics. An additive explicit reference filter and its own contract/tests are a possible next design task.

Environment: Windows, Python3.14.8, SQLite3.50.4,24 logical CPUs. The392 measured requests exclude setup, corpus insertion, index construction, `ANALYZE`, explicit `EXPLAIN` execution, hashing and cleanup; lightweight SQL-capture/logging overhead is included. The nearest-rank p95 in the raw record is descriptive—seven samples make it the sample maximum. There is no network latency, concurrent client load, expiry-write latency, browser rendering, PostgreSQL result, production SLO or capacity acceptance in this measurement.

## Reproduce in disposable state

After installing the existing development dependencies, run from a new/local review checkout with a new output path and a scratch directory that can hold a bounded generated fixture:

```powershell
python scripts/measure_history_queries.py --run --rows 10000 25000 --samples 7 --warmups 2 --compare-indexes --scratch-root .\work\history-query-fixtures --output .\work\history-query-measurements.json
```

The tool requires explicit `--run`; accepts1–3 distinct sizes of100–25,000 target records per table,3–30 samples and1–5 warmups; refuses existing receipt files; checks scratch-space headroom; and creates only uniquely named child fixtures. It checks resolved cleanup paths and ownership before removal. Existing application configuration and database environment variables are ignored. A failed query or cleanup cannot produce a passing receipt. The output is written after fixture cleanup; earlier evidence is never overwritten.

The temporary index option is an experiment flag, not an application configuration or migration. The normal launcher/runtime/schema files are unchanged. The scratch-space guard is conservative; the largest observed end-of-run fixture files in this run totaled94,398,448 bytes, which is not a peak disk/RSS measurement.

From `backend`, reproduce the related functional checks:

```powershell
python -m pytest tests/test_history_query_measurement.py tests/test_action_history.py tests/test_approval_history.py -q --junitxml=history-query-results.xml
```

## Verification and remaining work

| Item | Result / dependency |
| --- | --- |
| Functional checks | **53 passed**,0 failures/errors/skips:11 new tool/isolation/cleanup cases and42 existing action/approval history cases. Existing Starlette/httpx deprecation warning remains. |
| Measured fixtures | Both10,000 and25,000 target-row datasets completed; two strategies and14 cases each; state/page hashes unchanged, zero downstream effects and successful cleanup. |
| Ambient configuration boundary | Tests set a canary primary path, poisonous database environment inputs and a local `.env`; the canary remains unchanged and generated fixtures are removed. No actual-account configuration was loaded. |
| PostgreSQL | **Pending**, current Docker access unavailable. Run the existing history/expiry regressions on an authorized disposable service or exact-tree CI. |
| Application indexes | **Not implemented/adopted**. Evaluate migration/adoption separately after PostgreSQL plans, representative status/query distributions, write overhead and rollback/recovery constraints are measured. Primary workspace upgrades remain outside this milestone. |
| Text/reference search | Broad substring cost remains. Consider an additive indexed reference-search contract while retaining existing `q` behavior and scope/identity guarantees. |
| Larger workload acceptance | Mixed statuses, expired-review writes, many users, concurrent reads/writes, network, browser and deployment load remain unmeasured. Agree thresholds and corpus before acceptance. |
| Frontend/browser | Unchanged; their earlier208-test/five-browser results retain the preceding source scope. No new UI/build/browser pass is claimed here. |
| Security/deployment | Existing vulnerability/native provenance, independent security, external sandbox, identity/secrets/egress and deployment recovery gates remain open. |
| Historical restriction | Prior unnamed “This content can’t be shown” checks remain pending/unverified. The Docker permission denial above is separately recorded; no content-restriction override or broader access was used. |

[Source/verification receipt](evidence/history-query-2026-12-07/receipt.json). The100-row initial smoke run and earlier test run are historical sanity checks, not the source of the large-fixture timing table. No failed verification is recorded as passed.
