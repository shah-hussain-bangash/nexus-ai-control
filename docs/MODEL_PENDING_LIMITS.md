# Per-route recorded pending-call limits

Local source increment, 1 December 2026. The running app and its policies are unchanged.

The existing owner-managed model admission policy now accepts optional `pending_limit` on each route rule. Values are strict integers from 1 to 100; omitted or null means no extra route limit. Existing unknown-outcome limits, manual pauses, workspace request/concurrency controls and spending limits continue to apply independently. The dashboard shows the recorded pending count and optional limit, and provides a bounded input alongside the existing route controls. A route still requires an unknown-outcome threshold to save a rule.

The admission transaction counts all pending call records for this workspace, environment and model asset across route versions and months. It includes the newly flushed request exactly once. Exceeding the configured limit returns `MODEL_PENDING_LIMIT`; the transaction rolls back the new call and reservation before any provider dispatch. Successful admission records the policy revision, configured pending limit and pending count after admission in the existing uncertainty-control receipt.

These are recorded pending calls, not a measurement of live provider concurrency. Stale pending records do not expire from the route count automatically. Owners must investigate and use the existing age-gated reconciliation flow when appropriate. Unknown outcomes use their separate threshold and retained spending reservations. No count reset, retry, automatic reconciliation, cancellation or health probe is added. Previously admitted work can still finish.

Policy changes retain owner authorization, CSRF, revision/model checks, bounded history and recoverable intent keys. Historical policies without the field remain unchanged; omitted and null fields preserve their old request fingerprints and stored rule shape. Replaying an old key with a newly configured limit conflicts rather than overwriting its original meaning. Existing calls keep their replay and recovery behavior.

## Engineering checks

`backend/tests/test_model_pending_limits.py` covers exact admission boundary, rollback, stale records, cross-period/version counting, exclusion of other workspace/environment/model scopes, unknown-state separation, explicit owner reconciliation and compatibility/validation. Existing manual-pause, uncertainty, spending and inference regressions run alongside it. The frontend request-contract test covers bounded values, required rule threshold and omission of blank values.

From repository root with its Python environment:

```powershell
python -m pytest backend/tests/test_model_pending_limits.py backend/tests/test_manual_model_pause.py backend/tests/test_model_uncertainty.py backend/tests/test_model_spending.py backend/tests/test_inference.py -q
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
python scripts/export_production_roadmap.py --check
```

Disposable synthetic databases and mock transports only. Historical reports and the engineering receipt stay outside this checkout in the work folder. No live provider, live policy, migration, merge or deployment is included. PostgreSQL execution, real concurrent-process/load acceptance and live UI acceptance were not performed for this increment. Broader development remains in `REMAINING_DEVELOPMENT_PHASES.md`.
