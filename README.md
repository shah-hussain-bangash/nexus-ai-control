# NEXUS AI Control

**One inspectable procurement workflow with current-authority dispatch and conservative recovery.** Requester → policy → independent exact-request approval → durable queue → receiver acknowledgement → audit. Uncertain purchases wait for original-operation lookup.

Assessed product **389e63ae15800f92ec19ced5c36a725ebc5514cb**, schema **12** / console **0.16.2**. [Current source-bound evidence](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bcfe2ef0d89e34b3ef0b9f251c221181abf0a782/projects/nexus-ai-control/evidence/dispatch-envelope-389e63a-2026-12-16/README.md) · [CI/images](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bcfe2ef0d89e34b3ef0b9f251c221181abf0a782/projects/nexus-ai-control/evidence/dispatch-envelope-389e63a-2026-12-16/ci-completion.json) · [Source/dependency bindings](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bcfe2ef0d89e34b3ef0b9f251c221181abf0a782/projects/nexus-ai-control/evidence/dispatch-envelope-389e63a-2026-12-16/source/binding.json). Documentation publication revisions can differ; all eight product subtrees and selected build inputs must match this assessed source.

[Maintainer review map: 90 code/test/build/contract/config paths](docs/PROCUREMENT_REVIEW_MAP_2026_12_17.md) · [Reviewer entry point](docs/RELEASE_CANDIDATE_2026_12_16.md) · [Case study](docs/case-study/NEXUS_AI_CONTROL_CASE_STUDY.md) · [Acceptance gates](docs/PRODUCTION_ACCEPTANCE.md) · [Incident runbook](docs/operations/governed-execution-incident-runbook.md). Both images HOLD; no customer or production acceptance.

![Independent review of an exact synthetic purchase](docs/evidence/dispatch-envelope-389e63a-captures-2026-12-16/keyboard-route-1440-light-business-review.png)

## Verified behavior and latest fix

The worker rechecks current requester/reviewer eligibility, environment, agent/grant/tool version, policy, request fingerprint, reviewed destination and approval expiry. Workspace write admission stays held through dispatch authorization commit; later revocation cannot undo an already-sent call. Dispatch connector invocation occurs outside the SQL transaction. Post-commit uncertainty is preserved for authoritative lookup instead of automatic purchase replay.

A focused review found that malformed stored JSON could raise before fingerprint validation, roll back its claim and hold the oldest queue position. Three retained baseline failures cover missing action, array and null shapes after synthetic stored-state corruption. The fix blocks that row before field access, preserves its original approval/hash and corrupt evidence, and lets the next independently approved purchase execute once. This is a stored-state availability fix, not evidence of an API authentication bypass. [Regression and measured scope](docs/acceptance/DISPATCH_ENVELOPE_INTEGRITY_2026_12_16.md).

Existing dispatch-revocation and stale-completion fences remain preserved. Light runtime-dialog focus fixes remain covered by current browser regressions. SQL intent durability does not guarantee universal exactly-once effects in arbitrary external systems; receiver idempotency, conflict handling and scoped status lookup are adapter obligations.

| Evidence at 389e63a | Observed | Boundary |
| --- | --- | --- |
| Fresh hosted CI | 11 successful jobs; current backend/PG suites include all 3 new regression cases | Exact source/tree/artifact identities; skips retained |
| Procurement and recovery | TLS/negative lookup, encrypted copy, batches, stale claims, native restarts and in-flight loss pass | Actual synthetic stored effects/audit; distinct protocols, not customer acceptance |
| Production-built UI | 14 keyboard +4 stale-command +4 unmatched-lookup cases; 12 inspected raw captures | 320/1440 light/dark; human/AT/full accessibility pending |
| Fresh images | Default 59 High/6 Unknown; experimental 190 Medium | Both HOLD; all severities OPEN, tool/database/date/native records retained |
| Document-backed AI | 6 actual calls/36 controls; separate canned fixtures | Source/ACL/trace controls and scoped usage/latency; independent semantic/bilingual review pending |

CI 49787108199: 11 successful jobs, 11 agreeing source guards and 7 verified artifact-ZIP digests. Python 3.12/3.14 each 2771 passed/22 skipped; PostgreSQL 2752/17 plus recovery 24/0; browser 88/0; Windows 22/1; Node 22/24 each 219 passes. Final hosted failures/errors are zero; original skip reasons remain in the reports. Suites overlap and are not summed into unique accepted workflows.

## Architecture and trade-offs

FastAPI enforces workspace/environment/document authority. React/TypeScript serves requester, reviewer and operator views. A SQL outbox stores immutable intent, approval, claims and audit; a separate worker fences stale completion. SQLite is the local default; hosted PostgreSQL checks have their own retained scope. One malformed queued row is blocked without rewriting its evidence; arbitrary database-byte corruption is outside that test.

Shared workspace admission makes the authority cutoff explicit and trades same-workspace write concurrency for ordering. Reconciliation uses an authenticated transaction and can hold workspace admission while waiting for a bounded lookup; representative contention/fairness remain unaccepted. Optional Ed25519 export signs bounded audit metadata only, not arguments, fingerprints or receiver receipt contents. Fixture-key verification is not organizational trust, database completeness, immutability or independent timestamping.

The **216-function catalogue is design scope**, not 216 delivered services. The [generated roadmap](docs/PRODUCTION_ROADMAP.md) records source capabilities; the [14-gate release ledger](docs/release/PROCUREMENT_RELEASE_GATES_2026_12_16.json) records unaccepted release decisions. Source readiness definitions and runtime readiness records were not changed to imply signoff.

## Document-backed AI boundary

Authorized retrieval returns source-linked document/version/chunk/text metadata. Missing sources stop before inference; deletion withholds saved source-linked output. Model text does not approve purchases or automatically bind document citations into their fingerprints. Six actual local-model calls/36 pipeline controls are separate from six canned dispatches/35 controls. Actual tokens 1063/142; HTTP/body mean/max 0.58382/2.715001s and in-process API 0.682391/2.936368s. Six sequential developer cases, self-reported usage and first-load/cache/fixture effects are not billing, representative capacity/latency/SLO or a causal performance improvement from the worker fix. Independent reference labels, reviewer and grounding/citation/refusal/language scores remain null.

[Current saved traces and blank review forms](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bcfe2ef0d89e34b3ef0b9f251c221181abf0a782/projects/nexus-ai-control/evidence/dispatch-envelope-389e63a-2026-12-16/model/measurement-summary.json) · [Reference form](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bcfe2ef0d89e34b3ef0b9f251c221181abf0a782/projects/nexus-ai-control/evidence/dispatch-envelope-389e63a-2026-12-16/model/pending-reference-review.json) · [Answer form](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bcfe2ef0d89e34b3ef0b9f251c221181abf0a782/projects/nexus-ai-control/evidence/dispatch-envelope-389e63a-2026-12-16/model/pending-answer-review.json). All six outputs are retained with no retries or result-driven selection. Earlier b1446b7 and interrupted campaigns remain historical and unchanged. No reviewer is appointed or contacted; independent review remains pending by user decision.

## Run in a new disposable workspace

Use Git, Python 3.14 and Node 22/24 on Windows; hosted checks also cover Python 3.12. The retained clean-setup report uses a fresh local clone/new environment and synthetic schema 12 state. Choose a new empty destination:

```powershell
git clone https://github.com/shah-hussain-bangash/nexus-ai-control.git nexus-procurement-demo
cd nexus-procurement-demo
git checkout --detach 389e63ae15800f92ec19ced5c36a725ebc5514cb
py -3.14 -m venv .venv
npm.cmd run setup
npm.cmd start
```

Use the loopback URL and generated synthetic password printed by setup. Keep the launcher open; Ctrl+C stops its owned API/worker. No paid model key or customer adapter is needed. Never run setup, migrate or restore against the primary workspace to reproduce this candidate. For an uncertain purchase, keep its reference and reconcile; do not resubmit to discover the outcome. Refresh history and reopen existing details after another actor changes state. Recovered rows can leave the unknown filter.

## Release decision and evidence

Default rebuilt receipt `sha256:7ca8abcd79c6d7b9cba810f29f420a8ffcebcec3acdc002823bccca1d684c9b7`; experimental `sha256:d12aadbcc075a41fa5ecbc6fb97b69aa80467f5eb63506bcb32b46f399c00108`. Both remain HOLD. Full config/image/manifest identities and fresh scans belong to hosted checkout `884b3dbebdeb04e1bdc944e72845c0a64cc05cc3`, whose tree matches this assessed source. Critical-only CI success is not adoption or risk acceptance. Artifacts contain reports/SBOMs, not a published reconstructable image release.

Maintainer preservation/scope review of [draft app PR #120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120) and [security PR #2](https://github.com/shah-hussain-bangash/ai-security-governance/pull/2) is next; recommend conditional supersession of PR #115/116/118/119 after that review, without merging the older stack first. None merged, closed, retargeted or assigned.

Both image adoption holds; supported vendor/native remediation and provenance review; independent semantic/English–Arabic review pending by user decision; human/AT accessibility; representative contention/capacity and recovery objectives; key custody/off-host recovery; authorized customer/real-IdP/managed-secret/cloud/production acceptance remain pending. No merge, primary schema upgrade, paid resource or deployment is authorized. Primary workspace/state/settings/credentials/services remain preserved. Testing stays archived with its NEXUS-only proposal in app docs; Cloud/MLOps and System Design drafts remain local. Synthetic local/hosted evidence is not production acceptance.

[Offline current-packet check](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bcfe2ef0d89e34b3ef0b9f251c221181abf0a782/projects/nexus-ai-control/evidence/dispatch-envelope-389e63a-2026-12-16/verify.py) · [Original b1446b7 review entry](https://github.com/shah-hussain-bangash/ai-security-governance/blob/29da6666b655f02b27859f4988be5140915f4c8d/projects/nexus-ai-control/evidence/review-entrypoints-b1446b7-2026-12-16/README.md). Historical checks retain their source/date; they are not substituted proof for this revision.
