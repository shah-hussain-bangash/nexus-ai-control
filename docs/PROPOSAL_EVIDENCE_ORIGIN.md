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

## Source authority through new-action dispatch

New saved-model proposal reviews include server-owned `proposal_evidence` version
1 in the immutable workflow definition. Document-library citations pin document ID,
version, full-text digest, passage position and passage digest. No source text is
copied into the action or audit event. A source-free/legacy-asset proposal carries
an explicit empty pin list; it has no document-grounding claim.

The review digest covers these pins. Generic workflow/action APIs cannot submit
them. Each derived action copies the binding into its hashed approval envelope.
The worker verifies its immutable parent binding and current requester access
before dispatch. Required business reviewers and the immediately preceding
independent workflow reviewer must retain account, approval and environment
authority and source access. This also covers a small purchase allowed by the
business threshold: the proposal's workflow review still applies.

Checks also run at independent workflow and business approval, and before admitting
new governed steps. Content/version changes, deletion, altered passage hashes or
lost access stop the work with `PROPOSAL_EVIDENCE_CHANGED`. An old active
model-derived workflow without a binding cannot be silently upgraded; create a
new reviewed proposal. Historical exports remain readable, and generic manually
authored workflows retain their existing behavior.

API/source mutations and dispatch now share the organization admission mutex.
The successful dispatch transaction is the cutoff: revocation before it blocks;
revocation afterward cannot undo a call already authorized outside the transaction.
The destination's scoped idempotency and receipt contract still governs effects.

A recorded uncertain effect is never blindly retried because a source changed.
Authoritative reconciliation and collection of an already-recorded result remain
available. Further new actions require current evidence; the last output step may
report a verified receipt after source changes. Removing retained model answer
text does not erase or silently alter a committed review's source pins.

The review screen can load the exact pinned passage through the existing
versioned, permission-checked citation API. An inaccessible/changed source is not
substituted with the newest text. Workflow/action records retain their existing
workspace operational access rules; this increment does not implement native NAWA
membership, customer ACL federation or retroactive erasure of operation records.

### Reproduce the bounded journey

Use an isolated checkout and disposable database:

```text
python -m pytest tests/test_proposal_source_dispatch.py tests/test_plan_proposals.py tests/test_durable.py tests/test_control_plane.py tests/test_reviewer_dispatch.py
python -m pytest browser_tests/test_proposal_source.py
```

Build the frontend before browser tests. The dedicated CI workflow repeats selected
regressions on Windows/Linux and PostgreSQL. Saved model outputs, fixture documents,
connector effects and reviewer decisions in these tests are **simulated**; no
provider or consenting human approval is asserted.

Five-minute demonstration: (1) preview a saved synthetic proposal and read its
pinned passage; (2) queue it and show the independent checkpoint; (3) record a
disposable-account simulated review and business approval; (4) demonstrate one
changed-source attempt blocked before the purchase; (5) in a separate unchanged
case, lose the committed connector response and reconcile its receipt without a
second purchase. The tests expose these cases separately so no blocked request is
silently repurposed for the successful case.

The initial regression observed a changed supporting document after both approvals
while the synthetic purchase still dispatched. Preserve that failing result as
the before-case; passing results must identify their repaired source and environment.
