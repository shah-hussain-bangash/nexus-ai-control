# Operator-defined monthly model cost groups

Models/Usage includes **Monthly model cost groups**. Owners can assign model-route
IDs to named groups and inspect combined monthly recorded costs, held reservations
and call states. Users with `export` permission can read the report and mapping
history. No mapping is created by default; unassigned routes remain visible.

This is operator-defined ledger attribution, not verification of provider accounts,
invoices or balances. A group may represent an internal team or cost category;
its label is not proof of a real provider billing account. Prices and charges are
those already recorded by the application. Local zero-cost records exclude hardware
and energy costs unless those are accounted for elsewhere.

## Report semantics

Select a UTC accounting month in `YYYY-MM` form and reload. The default is the
current UTC month. The selected period is the existing inference record's accounting
month, not the date of an external invoice or later reconciliation.

The **current saved mapping** applies to every selected month's records, including
historical periods. Changing it reattributes the report without rewriting any
call, model, charge, reservation, budget, route limit or provider state. This is
not a stored historical statement. The response identifies the mapping version,
period and sampling time. Earlier mapping receipts remain available for review;
recovering one does not reactivate it or reproduce a historical ledger snapshot.

- Recorded charged cost sums `charged` for completed/reconciled calls.
- Held reservations sum `reserved` for pending/unknown calls; these are estimates,
  not confirmed charges or available provider balances.
- Call counts distinguish charged, pending, unknown and other states. Unexpected
  historical states remain counted as other states instead of being silently
  described as settled. Their amounts are not classified into known-state totals.
- Each route can belong to only one group. The Unassigned bucket includes unmatched
  routes and legacy records without a current model asset. Group totals plus
  Unassigned partition the overall report without double counting.
- Routes are identified by stable asset ID across versions. Archived routes may
  be grouped for historical reporting. Creating a new route ID does not inherit
  a previous assignment. Repointing a route does not prove historical provider
  account identity; review attribution when a route's purpose changes.

All amounts are returned as decimal **integer micro-USD strings** and displayed
with exact integer formatting. No client floating-point addition is used. Monetary
amounts and state counts come from one scoped ledger query. The report returns
aggregate model metadata/counts, not answers, provider endpoints, credential
references or private call IDs. Negative aggregate values or ambiguous persisted
mappings fail for operator review rather than inventing a usable total.

## Owner workflow

1. Load the intended accounting month and inspect saved mapping/version and totals.
2. Add uniquely named cost groups (maximum 20). Summary names Unassigned, All routes
   and Total are reserved. Group labels are internal aliases; do not enter secrets.
3. Select one group or Unassigned for each desired route. Up to 100 routes/group
   and 200 unique assigned routes are supported; the inventory view supports 500
   model records. Blank groups can be prepared before assigning routes.
4. Enter a visible 10–1000 character reason and save the reviewed mapping.
5. Inspect the reloaded report. Removing a group from a proposed mapping moves its
   routes to Unassigned after save; it deletes no costs or model records.

The operation checks current policy/model versions, member permission and current
workspace/environment access. Archived model status does not prohibit reporting
attribution. Stale metadata requires reload and another review. Duplicate routes
across groups, duplicate IDs/names and invalid dimensions are rejected.

## APIs and receipt recovery

- `GET /v1/model-cost-groups?period=2026-11`: current mapping, model metadata and
  monthly report. Omit/empty `period` for the current UTC month. Read-only.
- `GET /v1/model-cost-groups/history`: paginated revisions with `offset` and `limit`
  (default 20, maximum 50), using current export permission.
- `PUT /v1/model-cost-groups`: owner `members` permission, CSRF and `Idempotency-Key`.
  Body: `expected_version`, `groups` and `note`. Groups have stable `id`, `label`
  and `models`; each member supplies `model_id` and `expected_model_version`.
- `POST /v1/model-cost-groups/recover`: CSRF-protected own receipt lookup with
  `{ "key": "..." }` and current export permission.

Exact retries return the original mapping receipt, while a changed body conflicts.
Superseded payloads remain intact. Browser recovery stores only key/hash/timing in
an account/environment namespace distinct from spending policies. No report or
provider request is produced as a side effect of receipt recovery.

History is bounded to 200 revisions/environment; the final slot is reserved for
clearing all groups. Existing receipts are preserved at capacity. Generic workbench
execution history excludes these administrative mappings. Uses existing schema 12
storage, with no migration, new dependency, runtime setting or worker.

## Verification and remaining scope

Disposable checks cover exact totals across states, Unassigned partitioning,
large-integer precision, historical reattribution without ledger changes, archived
routes, duplicate prevention, stale versions, scope/permission/CSRF boundaries,
receipt recovery, invalid periods and final-slot clearing. Frontend checks verify
reviewed request construction, precision-safe display and isolated recovery.

Provider-verified invoices/accounts, immutable historical statements, provider-account
aggregation/limits, billing retention and deployment acceptance remain separate
work. No actual account, record, credential, provider request, existing mapping or
running application is changed by this development increment.
