# Overview aggregation without full-history materialization

Local milestone, 7 December 2026. Application source `97f2faacfd8ef8ed5dbb975087dbf237a7e64798`, tree `fe9ec2715289b8d66aa7374f07826d801ee8541c`, extends `80827b65a9920a528adaaeb2811d73a6c5da620a`. Tests and measurements ran before commit; the [receipt](evidence/overview-aggregates-2026-12-07/receipt.json) binds tested checkout bytes to committed source. No primary workspace/database changes, schema migration, index adoption, publication or deployment.

## Problem and resulting behavior

`GET /v1/overview` previously loaded every scoped action envelope and every agent into Python on each refresh, calculated totals and seven daily buckets in memory, then kept six recent actions. This cost grew with retained history even though the response was small.

The [new helper](../backend/nexus/overview.py) obtains agent counts, action totals/conditional sums and unexpired pending reviews as fixed-size SQL results. Only the six most recent actions are materialized. SQL predicates explicitly include authenticated organization/environment in addition to the existing ORM context fence. The chart keeps seven half-open UTC day windows; one request-time cutoff drives those windows, review expiry eligibility and `updated`. Recent actions use descending created time then ID for deterministic ties; the previous created-only tie order was unspecified.

Response keys, all-history action/status totals, active-agent count, pending deadline rule, verification-rate formula and unconnected-cost explanation are preserved. The verification-rate denominator still counts actions with attempts>0, not the sum of attempts; no new interpretation or clamp was added. Overall counts include older and future-dated records, while the chart retains its bounded UTC windows. No approval expiry transition or audit write is added by the overview. Existing approval-history lazy expiry remains separate.

This bounds Python record materialization, not database work: all-history aggregates still scan scoped rows, and sorting the recent page may need a temporary order tree with the current schema. No constant-time, production latency, capacity or PostgreSQL claim follows.

## Verification

244 selected backend checks passed, including 11 new overview cases. They compare a 151-record mixed status/decision/attempt corpus against the prior response contract, check empty workspaces, seven UTC edge cases, deterministic recent ordering, expiry equality, unchanged approval/audit records, selected context and ORM load counts. A 240-action case materializes exactly six Action objects and no Agent/Approval objects. Existing context/revocation/switching, action/approval/reference history, purchase completion and recovery tests also passed. The first targeted 104-check run passed independently; it is not added to the 244 final total.

Six existing disposable browser scenarios passed against the new backend and the unchanged built frontend. They cover normal purchase, pre-commit failure, unknown outcome/recovery, action/approval history and explicit reference handling. All three recorded JUnit reports have zero failures/errors/skips. Frontend source and assets were unchanged: the prior 208 frontend tests/build remain bound to their earlier milestone and were not rerun. Existing Starlette/httpx deprecation warnings remain. These functional observations do not establish independent security acceptance.

![Overview with the new backend](evidence/overview-aggregates-2026-12-07/overview-normal.png)

## Same-fixture SQLite comparison

The saved [reproduction script](evidence/overview-aggregates-2026-12-07/measure_overview.py) reads the exact parent app source from Git and loads its app factory as a separate local module. Both old and new factories use explicit disposable settings and the same owned schema12 fixture, authentication session and frozen overview cutoff. No operator `.env` or database URL is read and no worker or temporary index runs. The existing synthetic corpus helper creates one API proposal plus storage fixtures, with 20% extra hidden workspace/environment records. Records are predominantly historical pending purchase proposals; this is not representative production traffic. Mixed chart/status behavior is covered separately by the functional corpus.

Two warmups and seven measured sequential authenticated in-process requests per implementation/dataset give 28 measured requests. Previous implementation runs first. Separate untimed requests collect ORM hydration counts and actual SQL/EXPLAIN plans. The entire response hashes match between implementations at the frozen time, including totals, chart and six recent records.

| Visible actions | Previous p50 / p95 ms | Aggregate p50 / p95 ms | Previous Action / Agent objects | Aggregate Action / Agent objects |
| ---: | ---: | ---: | ---: | ---: |
| 10,000 | 223.639 / 261.812 | 44.716 / 48.087 | 10,000 / 3 | 6 / 0 |
| 25,000 | 603.965 / 780.210 | 90.650 / 105.479 | 25,000 / 3 | 6 / 0 |

Raw samples, plans, source hashes and business-state hashes are in [measurements.json](evidence/overview-aggregates-2026-12-07/measurements.json). Descriptive p95 is the maximum of seven samples. Warm caches, fixed order, host activity and small samples limit the comparison. Setup, seeding, SQL plan collection, object-count instrumentation, state hashes and cleanup are excluded; authentication/serialization/middleware are included. There is no network, concurrent load, expiry-write, PostgreSQL or production SLO measurement. All Action/Approval/Audit hashes match before/after, downstream effects stay zero and both owned fixture directories were verified and removed.

Reproduce with the baseline commit available in the same checkout, an isolated development Python environment and a fresh output path:

```powershell
python docs/evidence/overview-aggregates-2026-12-07/measure_overview.py --run --repo <checkout> --scratch-root <owned-scratch-parent-outside-checkout> --output <new-report.json>
cd backend
python -m pytest tests/test_overview_aggregates.py tests/test_runtime_context.py tests/test_core_environment_context.py tests/test_local_switching.py tests/test_approval_history.py -q
python -m pytest browser_tests -q
```

## Remaining dependencies

PostgreSQL remains not run under the previously observed Docker configuration/engine permission denial; native psql was unavailable and no authorized disposable endpoint was supplied. No expanded-access retry, hosted CI, cloud write or deployment was performed. Exact intended integration-tree CI, PostgreSQL semantics/plans, representative concurrency/write-load measurements, independent security/native provenance, external business sandbox and deployment acceptance remain open. Previous unnamed content-restriction checks remain pending/unverified. Local companion drafts were updated; the testing repository remains archived and unrelated project/root ordering is preserved.
