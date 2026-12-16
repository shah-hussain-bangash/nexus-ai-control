# NEXUS AI Control: governed procurement with explicit uncertainty

Assessed product **389e63ae15800f92ec19ced5c36a725ebc5514cb**, schema **12** / console **0.16.2**. [Current source-bound evidence](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bcfe2ef0d89e34b3ef0b9f251c221181abf0a782/projects/nexus-ai-control/evidence/dispatch-envelope-389e63a-2026-12-16/README.md) · [CI/images](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bcfe2ef0d89e34b3ef0b9f251c221181abf0a782/projects/nexus-ai-control/evidence/dispatch-envelope-389e63a-2026-12-16/ci-completion.json) · [Source/dependency bindings](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bcfe2ef0d89e34b3ef0b9f251c221181abf0a782/projects/nexus-ai-control/evidence/dispatch-envelope-389e63a-2026-12-16/source/binding.json). Documentation publication revisions can differ; all eight product subtrees and selected build inputs must match this assessed source.

## Problem and delivered scope

A purchase needs a traceable authority chain and a safe response to uncertainty. NEXUS implements one authenticated requester → policy → independent exact-request approval → queue → receiver acknowledgement → audit workflow, with a production-built requester/reviewer/operator UI. A supervised durable run adds supplier lookup and independent workflow review before the exact-purchase approval. Earlier completed steps remain inspectable. The216-function catalogue describes design scope, not 216 delivered services.

```mermaid
flowchart LR
  R[Authenticated requester] --> P[Policy and immutable intent]
  P --> A[Independent exact-request approval]
  A --> Q[SQL outbox]
  Q --> W[Current-authority dispatch cutoff]
  W -->|invalid stored envelope or authority| B[Blocked with audit]
  W --> X[Scoped business receiver]
  X -->|matching receipt| V[Verified result and audit]
  X -->|lost or uncertain response| U[Outcome unknown]
  U --> G[Authorized original-operation GET]
  G -->|matching scoped receipt| V
  G -->|missing or uncertain| U
```

Document-backed answers are optional requester support. Source ACL enforcement precedes retrieval and saved answers are withheld after source deletion. Model text cannot approve purchases or automatically bind cited documents into a purchase fingerprint.

## Architecture decisions and trade-offs

The local SQL outbox stores intent, policy/approval identity, claims and audit. The worker shares workspace human-write admission until its authorization commit, rechecking current requester/reviewer eligibility, environment, agent/grant/tool version, policy, destination, fingerprint and expiry. Dispatch connector invocation is outside that transaction. Later revocation cannot undo a committed authorization or external call. Same-workspace write concurrency is traded for an explicit authority boundary; representative contention/fairness are not accepted. Reconciliation itself runs within the authenticated transaction and can hold workspace admission while awaiting a bounded remote lookup.

[Two controlled SQLite schedules](../acceptance/RECONCILIATION_ADMISSION_2026_12_16.md) now measure that reconciliation trade-off: an imposed 270–272 ms lookup hold kept concurrent request admission waiting 332–334 ms, while a read-only action request completed in about 9 ms. Successful receipt and injected unavailable lookup both preserved one purchase/claim; the new request remained awaiting approval. These are two in-process observations with artificial timing, not remote latency, PostgreSQL capacity, fairness or an SLO. No authorization/locking behavior changed.

An availability defect surfaced during focused review: malformed stored JSON was indexed before integrity validation, so an exception rolled back the claim and repeatedly selected the same oldest row. Three frozen baseline failures show both that row and its healthy follower queued with zero effects. Early object/action/hash validation now blocks the malformed record, preserves its original approval/hash/corrupt evidence and permits the next approved request to execute once. This is bounded stored-state fault handling, not an API authentication bypass or arbitrary database recovery. No primary repair or schema upgrade is performed.

Receiver stable operation identity, idempotency/conflict behavior and authoritative scoped lookup remain remote contract obligations. A lost response can follow a committed purchase; recovery looks up that original operation rather than automatically repeating it. SQL durability and these synthetic observations do not establish universal exactly-once execution.

Optional Ed25519 snapshots authenticate bounded audit metadata, not fingerprints, arguments, detail or receiver receipt contents. Public checksum bundles and fixture keys do not supply organizational trust, pre-export immutability, independent timestamps or complete history. SQLite is the local default; hosted PostgreSQL tests retain their separate scope. Managed secrets, real identity and cloud operations require intended-environment acceptance.

## Evidence and practical limits

CI 49787108199: 11 successful jobs, 11 agreeing source guards and 7 verified artifact-ZIP digests. Python 3.12/3.14 each 2771 passed/22 skipped; PostgreSQL 2752/17 plus recovery 24/0; browser 88/0; Windows 22/1; Node 22/24 each 219 passes. Final hosted failures/errors are zero; original skip reasons remain in the reports. Suites overlap and are not summed into unique accepted workflows.

New-source local checks: integrity 3, components 18, native restart 3, abrupt in-flight loss 1, keyboard 14, controlled stale-command UI 4 and unmatched-lookup UI 4 pass, with zero failures/errors/skips in their separate scopes. The three failing pre-fix cases remain retained. Fresh local-clone/setup completes 8 stages; 18 AI storage/fault tests pass. Existing TestClient deprecation and >500kB build-chunk warnings remain recorded. All owned temporary state, private keys, generated credentials and task caches were removed.

Current local protocols assert actual stored synthetic receiver effects and audit continuity. Abrupt in-flight loss kills only an owned worker after real loopback TLS commit; the replacement observes natural 60s lease expiry and lookup verifies one effect/claim. Controlled batches and descriptive timings do not establish representative capacity, SLO, RPO/RTO or fairness. Twelve inspected raw screenshots cover independent review, unknown and recovered views at 320/1440 light/dark with explicit scroll-position limits. Full human/AT accessibility is pending; old selected dark-pixel measurements remain historical, not a new conformance verdict.

Six actual local-model calls/36 pipeline controls are separate from six canned dispatches/35 controls. Actual tokens 1063/142; HTTP/body mean/max 0.58382/2.715001s and in-process API 0.682391/2.936368s. Six sequential developer cases, self-reported usage and first-load/cache/fixture effects are not billing, representative capacity/latency/SLO or a causal performance improvement from the worker fix. Independent reference labels, reviewer and grounding/citation/refusal/language scores remain null. Existing Ollama0.40.21/qwen2.5:3b digest357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b is unchanged before/after. All six actual outputs remain alongside distinct canned fixtures,18 storage/fault tests, receipt/checkpoint bindings and blank independent review forms. The earlier corrupt campaign remains failed and unchanged. Source/citation metadata and keyword/canary controls do not constitute independent semantic quality scores.

Fresh image receipts `sha256:7ca8abcd79c6d7b9cba810f29f420a8ffcebcec3acdc002823bccca1d684c9b7` (default) and `sha256:d12aadbcc075a41fa5ecbc6fb97b69aa80467f5eb63506bcb32b46f399c00108` (experimental) retain source/SBOM/scan/config/manifest/tool/database/date/native records. Default 59 High/6 Unknown and experimental 190 Medium keep both adoption holds and all severities OPEN. Selected finding tuples match prior scans; the worker fix does not remediate dependencies or establish native build provenance. No suppressed findings, waiver, VEX or invented acceptance.

[Real OPA HTTP supplement](../acceptance/LIVE_OPA_HTTP_AND_SKIPS_2026_12_16.md) separates direct Rego rule testing from application HTTP integration. Three original current-source cases now pass against an owned loopback OPA fixture, producing queued/awaiting_approval/denied records for allow/require_approval/deny with zero dispatch claims/effects. The legacy 1.0.1 test version is not an engine adoption recommendation. A cross-report audit preserves 62 hosted skips across 26 test names:16 have alternate platform/database passes;10 were unexecuted in those reports. Three new local OPA cases are separate, while six Keycloak/one OCR case and intended-environment identity/security acceptance stay pending.

## Release and review boundary

[Current reviewer entry](../RELEASE_CANDIDATE_2026_12_16.md) · [Evidence packet](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bcfe2ef0d89e34b3ef0b9f251c221181abf0a782/projects/nexus-ai-control/evidence/dispatch-envelope-389e63a-2026-12-16/README.md) · [Unaccepted gates](../PRODUCTION_ACCEPTANCE.md) · [Operator runbook](../operations/governed-execution-incident-runbook.md). PR #115/116/118 ancestry and original PR #119 regression remain preserved; maintainer scope review of draft PR #120/security PR #2 is next, with conditional older-PR supersession recommended. Both image adoption holds; supported vendor/native remediation and provenance review; independent semantic/English–Arabic review pending by user decision; human/AT accessibility; representative contention/capacity and recovery objectives; key custody/off-host recovery; authorized customer/real-IdP/managed-secret/cloud/production acceptance remain pending. No merge, primary schema upgrade, paid resource or deployment is authorized. Primary workspace/state/settings/credentials/services remain preserved. Testing stays archived with its NEXUS-only proposal in app docs; Cloud/MLOps and System Design drafts remain local. Synthetic local/hosted evidence is not production acceptance.

[Previous case study](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/2522625d36e46f13d63fbbe953eeacae570ba5c4/docs/case-study/NEXUS_AI_CONTROL_CASE_STUDY.md) retains the original source, measurements and wording. A later documentation head is not another full-tree CI run or production signoff.
