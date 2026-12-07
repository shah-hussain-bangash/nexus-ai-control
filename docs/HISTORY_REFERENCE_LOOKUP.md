# Explicit request-reference lookup

Local milestone, 7 December 2026. Application source `f050b75c01f3334cecb43b5f5f6f71b00777d7d5`, tree `57737bc6f787a77294e7d8f7601dbf0d0708094c`, extends `0acd839b235deff39c857a8ac1cde0eae5de5461`. Tests/build and measurements ran before commit; [receipt](evidence/reference-lookup-2026-12-07/receipt.json) binds their source bytes to this commit. No primary workspace/database changes, publication or deployment.

## Behavior and contract

Both history endpoints accept optional `reference` (maximum104 characters). It is combined with `q`, status and the existing authenticated organization/environment scope using AND. Broad `q` search keeps its existing multi-field substring behavior, including business external references. Reference lookup selects request IDs only; it never rewrites an ID or substitutes a business purchase reference.

| Input | Action history | Approval history |
| --- | --- | --- |
| Full bare ID | Exact action ID | Exact approval ID |
| `ACT-` + full ID | Exact action ID | Exact associated action ID |
| `APR-` + full ID | 422 `INVALID_REFERENCE` | Exact approval ID |
| `ACT-` + eight hex characters | Action ID prefix | Associated action ID prefix |
| `APR-` + eight hex characters | 422 | Approval ID prefix |
| Bare eight characters | Exact opaque ID | Exact opaque ID |

Leading/trailing whitespace is removed; empty means no filter. Type prefixes and canonical full UUIDs are case-insensitive and normalized to lowercase. Other permitted opaque IDs are exact and case-sensitive:1–100 characters, first alphanumeric, then alphanumeric/dot/underscore/colon/hyphen. Wildcards, spaces and malformed input are rejected before approval expiry writes. Generated request UUIDs are lowercase; typed short-reference lookup uses an explicit ID range plus literal prefix predicate over the existing ID index. No index/schema migration was added.

Short references are not unique identifiers. All matches are returned through existing bounded keyset pages, ordered by created time/ID. The console warns when the visible page has multiple matches or a following page, and read-only full ACT/APR references are available inside request details. Users must inspect the full reference before selecting a collision. New cursor bindings distinguish exact versus prefix mode and action versus approval identity; previous signed cursors without a reference claim are accepted only with no new reference filter.

Responses add boolean `reference_applied`, true when a nonempty valid reference filter was applied (including zero matches). With an applied reference, the console requires true before displaying a returned page. An older server ignoring the parameter produces an explicit unavailable message. This is version-compatibility handling, not an independent security attestation. Existing authentication, expiry/decision fences and approval polling/focus behavior remain in force; approval history can still conditionally expire returned overdue pending reviews and write its existing audit event.

## Observed verification

233 selected backend checks passed, including22 new reference cases, prior history/expiry/workspace tests,11 measurement guards and purchase recovery/operational regressions.208 frontend checks and the production build passed. Six browser scenarios passed, including exact/full lookup, uppercase normalization, combined filters, deliberate short-reference collisions, full references in both dialogs, requester self-review disabled,390px no horizontal overflow and a controlled response without server confirmation. All final test reports have zero failures/errors/skips. Existing Starlette/httpx deprecation and Vite bundle-size warnings remain.

The new browser scenario uses one API-created purchase proposal plus two synthetic storage-only collision fixtures. It performs zero downstream writes. Separate existing browser purchase scenarios retain their own evidence and synthetic effects. These are local functional observations, not independent security or production acceptance. [JUnit, logs, screenshots and source hashes](evidence/reference-lookup-2026-12-07/receipt.json) retain exact scopes.

![Short reference collision](evidence/reference-lookup-2026-12-07/reference-action-collisions.png)

![Full review references](evidence/reference-lookup-2026-12-07/reference-full-review.png)

![Narrow-screen lookup](evidence/reference-lookup-2026-12-07/reference-mobile.png)

## Disposable SQLite measurement

The [measurement tool](../scripts/measure_history_queries.py) now includes exact, short and absent references plus approval-by-action lookup:21 cases per strategy, two target sizes, two strategies, two warmups/seven samples,588 measured authenticated in-process requests. The same fresh datasets measure existing broad `q` alongside explicit reference lookup. Baseline runs before temporary fixture-only indexes, with ANALYZE for each. Table sizes below exclude20% additional hidden workspace/environment distractors. No worker runs; deadlines are future-dated.

| Target rows/table | Request | Normal schema p50 ms | Temporary indexes p50 ms |
| --- | --- | ---: | ---: |
| 10,000 | `action_older_reference` | 74.274 | 74.616 |
| 10,000 | `action_reference_exact` | 6.804 | 4.668 |
| 10,000 | `action_reference_short` | 12.661 | 5.151 |
| 10,000 | `approval_older_reference` | 75.610 | 82.244 |
| 10,000 | `approval_reference_exact` | 5.332 | 10.664 |
| 10,000 | `approval_reference_short` | 5.389 | 11.851 |
| 10,000 | `approval_reference_via_action` | 5.628 | 7.968 |
| 25,000 | `action_older_reference` | 185.057 | 184.103 |
| 25,000 | `action_reference_exact` | 5.901 | 4.788 |
| 25,000 | `action_reference_short` | 6.365 | 5.119 |
| 25,000 | `approval_older_reference` | 200.018 | 217.021 |
| 25,000 | `approval_reference_exact` | 5.809 | 8.830 |
| 25,000 | `approval_reference_short` | 5.248 | 10.310 |
| 25,000 | `approval_reference_via_action` | 8.494 | 9.198 |

Raw samples, descriptive p95 maxima and actual SQL/EXPLAIN plans are in [measurements.json](evidence/reference-lookup-2026-12-07/measurements.json). Existing broad text search retains its wider semantics; an explicit reference is a separate, narrower request. This is a warm sequential TestClient experiment with small samples and fixed strategy order. Setup, seeding, indexes, ANALYZE, plans, hashing and cleanup are excluded. Network, concurrent load, expiry writes, PostgreSQL and production latency/capacity are unmeasured. Fixture scope/order indexes remain experimental and are absent from application metadata/migrations.

All Action/Approval/Audit hashes match before/after; semantic page hashes match across index strategies, hidden-scope searches return no rows and downstream effects stay zero. Both owned fixture directories were verified and removed. Reproduce in an isolated development environment with a new output path:

```powershell
python scripts/measure_history_queries.py --run --rows 10000 25000 --samples 7 --warmups 2 --compare-indexes --scratch-root <owned-scratch-directory> --output <new-report.json>
cd backend
python -m pytest tests/test_history_reference.py tests/test_history_query_measurement.py tests/test_action_history.py tests/test_approval_history.py -q
# Browser fixtures require the built frontend and installed Chromium/Chrome.
python -m pytest browser_tests -q
```

## Remaining dependencies

PostgreSQL verification remains not run: prior Docker configuration/engine access was denied, native psql was unavailable and no authorized disposable endpoint was supplied. No expanded-access retry, container/schema or hosted CI run was started. Exact intended integration-tree CI, PostgreSQL, index/write-cost decisions, independent security/native provenance, external business sandbox and deployment acceptance remain open. Prior unnamed content-restriction checks remain pending/unverified. Companion changes are local drafts; the testing repository remains archived. Historical [query evidence](HISTORY_QUERY_EVALUATION.md), [approval history](APPROVAL_HISTORY.md) and [action history](ACTION_HISTORY.md) keep their original revision scopes.
