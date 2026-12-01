# Reviewed proposal origin binding

Local source development, 1 December 2026. The running app and actual records remain untouched.

A proposal queue intent must identify both the workflow and the model output the human reviewed. Previously, two saved calls containing identical workflow JSON could reuse one queue key: the durable engine compared only the normalized workflow and returned the first run, even though the second queue request named a different source. The new regression reproduced this behavior before the fix.

New proposal runs store server-owned `proposal_source` metadata containing the saved call ID and preview digest in their immutable definition. It participates in the request fingerprint and payload integrity hash. A changed source or a newly reviewed preview cannot reuse the original key, even if the workflow text is identical. Generic workflow creation cannot inject this metadata or reuse a new proposal run as a generic intent. The existing strict generic request schema remains unchanged.

Same-source, same-preview replay still returns the original run and writes no duplicate review event. Current source visibility, completed-answer eligibility, agent generation, grants, tools, business policy, destination and explicit human confirmation are still checked before queueing. No provider request or business action runs during preview or queue admission. Each purchase still requires its independent workflow approval.

## Legacy and recovery behavior

Existing runs without immutable proposal metadata retain their definition and hashes. Proposal-endpoint replay is accepted only when exactly one original review event in the same workspace/environment binds that run to the requested call and preview. Missing, ambiguous or conflicting provenance is rejected. The code never invents historical provenance or rewrites an old run to imply a review that cannot be established.

The existing owner-of-intent recovery endpoint `/v1/agent-runs/recover` remains available with the original key, including after answer retention or loss of proposal source availability. Recovery retrieves the existing run and does not enqueue another one. If the original audit review payload was retained away, recover the existing run rather than treating a source as newly authorized. New immutable origin metadata remains inside the run independently of audit payload retention.

## Verification

`backend/tests/test_proposal_origin.py` covers the original source mix-up, immutable hashes, single-event replay, changed preview identity, generic/proposal key collisions, strict generic input, legacy review availability/ambiguity, recovery after answer retention and continued bounded execution. Existing proposal, durable execution, evidence, conditional-step and scheduling regressions run alongside it.

From repository root with its Python environment:

```powershell
python -m pytest backend/tests/test_proposal_origin.py backend/tests/test_plan_proposals.py backend/tests/test_durable.py backend/tests/test_durable_evidence.py backend/tests/test_durable_conditions.py backend/tests/test_durable_schedule.py -q
python scripts/export_production_roadmap.py --check
```

Synthetic saved answers, disposable databases and local synthetic business actions only. No customer system or model provider is contacted. Baseline and later engineering reports remain separate in the work folder outside this checkout. Frontend source is unchanged and is not rebuilt for this increment. No migration, merge, deployment, live acceptance or production-completeness claim is included. Broader workflow development remains in `REMAINING_DEVELOPMENT_PHASES.md`.
