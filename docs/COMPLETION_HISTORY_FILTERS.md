# Completion history outcome filters

Local source development, 1 December 2026. This review checkout does not update or restart the running pilot.

The Runtime history panel now filters by recorded completion outcome: answer, output limit, structured refusal, content filtering, or unclassified completed records. Changing the outcome starts a fresh history page and resets status to all. Selecting pending, unknown or reconciled clears the outcome filter. Existing search, paging and page export continue to use the selected history result. The UI explains that reported outcomes do not establish answer quality.

The read-only `GET /v1/inference-calls` endpoint accepts `outcome=all|answer|truncated|refused|filtered|unclassified`, defaulting to all for existing clients. Specific outcomes match completed calls only; other status/outcome combinations return an empty page. Classification uses recorded `response_state` metadata, never answer contents. Missing, null or unrecognized states belong to unclassified; historical records are never inferred to be answers or refusals.

Filtering happens in the scoped database query before page size and cursor limits. Signed cursors bind outcome alongside workspace, environment, search and accounting status. Old cursors without an outcome remain valid only for all outcomes. All existing call visibility, document access and retention handling still runs on returned rows. Outcome is accounting/response metadata, not permission to retrieve a source or answer; retained or access-withheld content stays hidden even when its record matches a filter. No data is backfilled or rewritten.

## Verification

`backend/tests/test_completion_history.py` covers each outcome, equal-timestamp pagination without gaps or duplicates, tenant/environment exclusion, reference-only search, status intersection, cursor binding, legacy cursor compatibility, validation and withheld answers. Existing history, environment, document access and retention regressions run alongside it.

From the repository root with its Python environment:

```powershell
python -m pytest backend/tests/test_completion_history.py backend/tests/test_readiness_history.py backend/tests/test_inference_environment_context.py backend/tests/test_inference_retention.py backend/tests/test_inference_documents.py -q
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
python scripts/export_production_roadmap.py --check
```

Checks use disposable synthetic records. They do not contact a model provider, alter live data, validate model answer quality or establish production acceptance. The engineering receipt and raw check reports remain in the work folder outside this review checkout. Live UI acceptance and PostgreSQL execution were not performed for this increment.

Broader provider resilience and the remaining development workstreams stay open in `REMAINING_DEVELOPMENT_PHASES.md`.
