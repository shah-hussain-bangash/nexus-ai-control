# NEXUS AI Control: governed procurement case study

Shah Hussain Bangash · [Application draft review](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120)

NEXUS controls one synthetic USD 12,500 purchase from an authenticated requester through policy evaluation, independent approval, queued execution, receiver acknowledgement and audit evidence. The engineering problem is preserving authority and recovering an uncertain purchase without blindly repeating it.

**Assessed application `b676f65654c2c2e881230622f9043b797e005767`, schema 12, console 0.16.2.** [All 11 hosted jobs passed](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48721936306); [release evidence map](../RELEASE_EVIDENCE_MAP_2026_12_11.md) and [raw results/identity records](https://github.com/shah-hussain-bangash/ai-security-governance/blob/2cedc31693a5eec79373b82572e087b105db063c/projects/nexus-ai-control/evidence/receipt-json-b676f65-2026-12-11/ci-completion.json) distinguish the tested source from later documentation commits. This is a portfolio demonstration with disposable synthetic state, not customer adoption or production acceptance. The 216-function catalogue is design scope; the source roadmap records one implemented workstream awaiting acceptance and 17 partial workstreams.

[Reproduce the exact assessed source in a fresh Windows checkout](../../README.md#run-in-a-fresh-local-workspace).

## Authority and execution boundary

An engineer requester can retrieve an authorized procurement document and submit an action. An approver can review the exact fingerprint but cannot act as the requester; an auditor has read-only evidence access. Before dispatch, the worker checks requester and current reviewer eligibility, organization/environment, grant, workload generation, policy version, destination, payload fingerprint and approval expiry. Rejection, cancellation, revoked access, changed payload/policy and expired approval prevent dispatch in the tested cases.

The requester enters the action manually. Retrieval is supporting evidence; it is not automatically part of the approval hash, autonomous planning, or a model-authorized purchase. The model cannot approve the request. A durable SQL action and worker claim make intent/recovery observable, while receiver-side idempotency and authoritative status implement a separate business contract.

```mermaid
flowchart LR
  R[Authenticated requester] --> P[Policy and exact-request admission]
  A[Independent reviewer] --> D[(Durable action and audit)]
  P --> D
  D --> W[Worker revalidates authority]
  W --> B[Business v1 receiver]
  B --> V[Strict JSON and effect verification]
  V --> D
  W --> U[Uncertain outcome]
  U --> G[Authoritative GET without write replay]
  G --> V
```

## Recovery trade-off and receipt hardening

A purchase can commit even if its response is lost or unusable. NEXUS preserves outcome_unknown rather than asserting failure or automatically sending another POST. The receiver deduplicates identical operation/tenant/organization requests, rejects conflicting key reuse and retains a read-only operation result. PostgreSQL competition and stale completion checks fence local worker claims; component reopen and controlled OS-worker replacement are separate from an abrupt in-flight process crash.

This follow-up found that the business adapter accepted repeated JSON keys and non-UTF-8 encodings. It now reuses the existing strict decoder: UTF-8, unique object keys, finite numbers and bounded nesting, for acknowledgements and lookups. Thirteen pre-fix regression cases failed as expected; all 62 targeted post-fix cases passed. Two valid Arabic/quoted-bracket cases check encoding preservation, not model quality.

The added receiver test commits one purchase and returns duplicate conflicting organization keys. The action stays unknown. Three worker polls do not replay it; an ambiguous GET is rejected; a valid GET later verifies the stored purchase. Assertions inspect one receiver operation/one purchase, one dispatch attempt, POST/GET/GET, and unknown/reconciled audit events. [Current 18-group workflow map](https://github.com/shah-hussain-bangash/ai-security-governance/blob/2cedc31693a5eec79373b82572e087b105db063c/projects/nexus-ai-control/evidence/receipt-json-b676f65-2026-12-11/procurement-workflow-ci-map.json) links the broader journey and failure/recovery assertions to passing reports. This is bounded synthetic recovery, not universal exactly-once execution.

## Usability evidence

![Narrow purchase dialog](../evidence/receipt-json-b676f65-captures-2026-12-11/purchase-labels-light-390.png)

![Independent review](../evidence/receipt-json-b676f65-captures-2026-12-11/independent-review.png)

![Recovered operation evidence](../evidence/receipt-json-b676f65-captures-2026-12-11/verified-action-timeout_after_commit.png)

All 24 sanitized captures follow a production build on assessed source `b676f65654c2c2e881230622f9043b797e005767`. Existing dependencies were reused; no clean dependency installation is claimed. Eleven selected capture checks and the hosted 27-case browser suite passed; they overlap. The checks exercise requester/reviewer/operator journeys, keyboard/focus, contrast and narrow layouts. Actual screen-reader/device/RTL acceptance remains pending. The UI source is unchanged from the prior capture milestone; these are newly produced images, not relabelled older screenshots.

## Verification and limits

**11 December — package mapping review:** [Four-package graph and exact archive correlation](https://github.com/shah-hussain-bangash/ai-security-governance/blob/ce185df727a26d6de6e56094c1e7bce327cab2f3/projects/nexus-ai-control/evidence/coreutils-provider-b676f65-2026-12-11/README.md) identify both GNU and Rust payloads in the retained experimental image. Eight selected payload hashes match four exact-version Ubuntu archives. GNU `gnu-coreutils` is `9.7-3ubuntu2.1`; the two GNU findings match the separate `coreutils-from` compatibility package name/version. Two GNU mapping corrections and one Rust CVE-2026-35371 vendor/source applicability correction are proposed for independent security review, with no accepted disposition. Rust CVE-2026-35370 remains open. All raw findings remain unchanged (experimental 180 Medium / 6 Low; default 57 High). No suppression, accepted VEX, image rebuild or default switch. [Signed archive follow-up](https://github.com/shah-hussain-bangash/ai-security-governance/blob/e8e40def7e7e4b209635f1e93452f1722caa0e4b/projects/nexus-ai-control/evidence/archive-auth-b676f65-2026-12-11/README.md) now verifies three release signatures, six index hashes and the four binary/three Rust source file hashes under the pinned Ubuntu vendor key. Five tampering controls reject. No Valid-Until field is present, so this is not an anti-rollback/latest-state guarantee. Source-to-binary build provenance, configured APT upgrade and fresh filesystem/reachability checks remain unverified. Both image paths remain HOLD; qualified bilingual review remains pending per user instruction.

[Six raw hosted JUnit reports](https://github.com/shah-hussain-bangash/ai-security-governance/blob/2cedc31693a5eec79373b82572e087b105db063c/projects/nexus-ai-control/evidence/receipt-json-b676f65-2026-12-11/ci-completion.json) retain exact passes/skips; both backend versions and the main PostgreSQL suite include all 15 new cases. All 11 jobs have checked checkout/tree log lines and seven artifact ZIP hashes were independently recomputed. The [current release map](../RELEASE_EVIDENCE_MAP_2026_12_11.md) records the counts without summing overlapping suites.

The default and experimental images were rebuilt/scanned for this source with distinct identities. Default findings remain 57 High/68 Medium/12 Low/55 Negligible; experimental findings remain 180 Medium/6 Low, with adoption HOLD. Fresh scan/SBOM hashes, Syft/Grype versions and database build date are retained. A Critical-only passing gate does not accept High findings. Fresh selected native RECORD comparisons and encrypted synthetic recovery checks do not authenticate publishers, recover exact compiler/header inputs, establish deployed restore/cutover or measure RPO/RTO. Earlier publisher/vendor/file reviews retain their original image scopes. A [fresh external follow-up for current b19ba298](https://github.com/shah-hussain-bangash/ai-security-governance/blob/6f90a8f6ee4ded490c6bacd37ab8ae671fa4f6b0/projects/nexus-ai-control/evidence/image-remediation-b676f65-2026-12-11/README.md) matches 66 retained CI files to newly downloaded wheel bytes and verifies four publisher identities covering 50 files, with eight negative controls. Psycopg 404 leaves 16 index-only; ten further RECORD objects remain excluded. Publish/v1 is not build-input provenance. Six selected vendor pages expose GNU compatibility/Rust mapping questions and a scanner/vendor discrepancy; no finding was closed or severity changed. A supported drop-in upgrade has not been verified; both image paths stay HOLD. The first verifier launch was blocked by WinError 5, then a separate pinned task-local environment passed without upgrading the application.

Two fresh single-run local workload points measured 32 below-threshold purchases/four workers in 1.248 s (end-to-end p95 750.950 ms), and 64/eight in 2.846 s (p95 1634.244 ms), with zero timed errors. These use in-process TestClient/SQLite and the mock connector; the timer excludes setup/auth/fault probes and does not measure independent review, network HTTP receipt parsing or sustained arrivals. Separate fault probes reconciled without increasing receiver effects (33/33 and 65/65). Both workload size and worker count changed, so no causal scaling claim or measured safe capacity limit follows. [Exact measurement boundary and raw receipts](https://github.com/shah-hussain-bangash/ai-security-governance/blob/2cedc31693a5eec79373b82572e087b105db063c/projects/nexus-ai-control/evidence/receipt-json-b676f65-2026-12-11/bounded-workload-summary.json).

A separate six-case actual local-model replay at this assessed source now retains full provider prompts/responses, API envelopes and exact citation document IDs/versions/chunk/text hashes. Its protocol was committed/pushed before dispatch. Four existing fact/source-instruction cases and two new unsupported-question cases are public developer-authored fixtures, with no independently reviewed references. The canned six-dispatch phase is separate from actual inference. Actual pipeline/trace controls passed 36, fixture controls 35; these are not quality scores. [Trace and qualified-review worksheets](https://github.com/shah-hussain-bangash/ai-security-governance/blob/133598f22d282058e478d4f81e0a9be163bf5816/projects/nexus-ai-control/evidence/answer-trace-b676f65-2026-12-11/README.md).

Actual provider-reported usage is 1,063 prompt/142 output tokens. Provider chat HTTP/body mean/max is 0.854066/4.368659 s; in-process inference API mean/max is 0.922716/4.499316 s. Capture overhead and first-load/cache effects are retained. Six sequential public cases do not establish representative latency, quality, cost or capacity. One Arabic-requested answer contains the literal Latin word excerpts; the two unsupported-question answers remain ungraded. Qualified reference/answer review, grounding, citation entailment, refusal and language-quality acceptance remain pending. Server missing/deleted-source withholding is distinct from model abstention. Historical four-call metrics retain their original source and evidence gap. [Offline review handoff](https://github.com/shah-hussain-bangash/ai-security-governance/blob/f74f111b923e14d7d4a826857de1bffa42b480dc/projects/nexus-ai-control/evidence/answer-review-intake-2026-12-11/README.md) rejects changed references, false completion and mismatched bindings/quotes, but never scores or authenticates human judgment. Twenty canned checks passed; real worksheet labels stay pending as requested.

## Reproduce and next decisions

Follow the [repository setup](../../README.md), [Business v1 contract](../BUSINESS_CONNECTOR_0_12_0.md) and [source-bound release map](../RELEASE_EVIDENCE_MAP_2026_12_11.md) using disposable fixtures. The change preserves runtime dependency pins and schema; it does not upgrade the user's primary application or state.

Adoption remains HOLD pending independent security/applicability/native review and supported image remediation, qualified bilingual/accessibility review, and explicitly authorized customer sandbox, real IdP, managed-secret, cloud, representative operations/load and production acceptance. Both review PRs remain drafts. No main merge, primary schema upgrade, deployment or paid resource. Historical records, including PR118's corrected CI scope, remain available through the [10 December evidence map](../RELEASE_EVIDENCE_MAP_2026_12_10.md).
