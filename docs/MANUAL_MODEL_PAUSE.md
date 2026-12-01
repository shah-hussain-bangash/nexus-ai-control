# Owner-controlled model route pause

Source development increment, 1 December 2026. Local review checkout only; the running pilot and its policies remain unchanged.

Owners can now pause new inference admissions for a configured model route through the existing route-failure controls. The saved rule accepts strict boolean `paused`, default false. A pause takes precedence over the unknown-outcome threshold and returns `MODEL_ROUTE_PAUSED` before any new provider dispatch or committed reservation. It is scoped to the current workspace/environment and model asset across its versions.

The dashboard provides a checkbox beside the existing threshold. Set a 1–100 unknown-outcome limit before saving a pause. After resuming, that limit remains effective; clearing the manual pause cannot bypass an already-reached threshold. To remove the entire guard, uncheck the pause and leave the limit blank. Policy changes still require an owner, current policy/model revisions, a visible reason, CSRF protection and the existing recoverable intent key.

Paused calls are not cancelled. Work admitted before the policy commit may finish; original intent replay and recovery remain available. Pausing or resuming does not reconcile uncertain usage, release existing reservations, reset unknown counts, send health probes, retry calls or change business workflows. A new route ID is unguarded unless explicitly configured. Existing policy history bounds and the final clear-all slot still apply.

Legacy saved rules without `paused` remain unpaused. Omitted or explicit false preserves historical request fingerprints and stored rule shape, so old intent replay keeps working. Changing an old intent to true conflicts rather than silently changing its meaning. Policy receipt recovery reports a historical receipt and does not reactivate it.

## Verification

`backend/tests/test_manual_model_pause.py` covers a healthy-route pause, no new call/reservation, unchanged original replay and recovery, explicit resume, retained unknown limits, historical fingerprints, strict booleans and owner/scope boundaries. Existing uncertainty, spending and inference checks run alongside it. The frontend request-contract check covers explicit pause, required threshold and omission of false for compatibility.

From repository root with the configured Python environment:

```powershell
python -m pytest backend/tests/test_manual_model_pause.py backend/tests/test_model_uncertainty.py backend/tests/test_model_spending.py backend/tests/test_inference.py -q
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
python scripts/export_production_roadmap.py --check
```

Synthetic databases and mock provider transports only. Check reports and the development receipt remain outside this checkout in the work folder. No migration, live-provider call, live policy change, merge or deployment is included. Live UI acceptance and PostgreSQL execution were not performed for this increment. Broader development work remains in `REMAINING_DEVELOPMENT_PHASES.md`.
