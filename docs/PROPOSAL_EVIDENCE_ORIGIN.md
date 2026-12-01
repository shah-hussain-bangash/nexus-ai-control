# Recorded proposal origin in workflow evidence

Local source development, 1 December 2026. The live app, records and credentials remain unchanged.

The existing workflow evidence export now includes an allowlisted `run.proposal_origin` object. New proposal runs with immutable origin metadata export status `recorded`, their saved-call reference and preview digest. Runs without that metadata export status `not_recorded`; this does not infer that a run was manually authored or model-generated. No raw answer, source excerpt, workflow argument, review note or credential is added to the export.

The exporter validates the origin shape as well as the existing immutable workflow hashes. Malformed metadata fails with the existing fixed inconsistent-evidence error; arbitrary fields are never copied into the export. Source answers need not remain available: retention or later access changes do not rewrite what the run recorded. Export itself does not fetch an answer, query a provider, execute a workflow or write an audit event.

## Offline boundary and compatibility

The offline verifier validates the exact origin fields and reports `proposal_origin_status`. Format version 1 retains compatibility through an optional run field, following the existing optional scheduling-field pattern. Historical v1 reports without an origin still verify and report `not_recorded`. Use the updated verifier for new exports; older strict verifiers may reject a report containing the added field.

A recorded reference is a claim in an unsigned snapshot. Checksum and field validation do not establish source existence, source authenticity, human approval, current server state, model-answer quality or production readiness. A changed reference with a recomputed checksum can pass format/integrity validation while remaining unauthenticated. The verifier does not contact the source server and does not infer trust from the word recorded.

## Engineering verification

`backend/tests/test_proposal_evidence_origin.py` covers recorded and missing origin, retained-answer privacy, no-dispatch/read-only export, historical reports, malformed field rejection even after checksum recomputation, and the unsigned-authenticity limitation. Existing proposal identity, workflow export, offline verifier and proposal admission regressions run alongside it.

From repository root with its Python environment:

```powershell
python -m pytest backend/tests/test_proposal_evidence_origin.py backend/tests/test_proposal_origin.py backend/tests/test_durable_evidence.py backend/tests/test_run_evidence_verifier.py backend/tests/test_evidence_verifier.py backend/tests/test_plan_proposals.py -q
python scripts/export_production_roadmap.py --check
```

The initial regression established that the original export omitted the immutable origin. Baseline and later results remain separately retained in the work folder outside this checkout. All checks use disposable synthetic databases and local synthetic business fixtures. No customer system or model provider is contacted. Frontend source is unchanged and is not rebuilt. No migration, merge, deployment, live UI acceptance, PostgreSQL execution or production acceptance is included. Broader development remains in `REMAINING_DEVELOPMENT_PHASES.md`.
