# NEXUS AI Control: governed procurement case study

Shah Hussain Bangash · [Source and draft review](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120)

NEXUS controls one business decision from an authenticated purchase proposal through policy evaluation, independent approval, queued execution, receiver acknowledgement and correlated audit evidence. The main engineering challenge is preserving authority and handling an uncertain purchase without blindly repeating it.

**Release under assessment:** `409cf909b45505c3028e57ade63c28e815c6a32c`, schema 12, console 0.16.2. [Revision/evidence map](../RELEASE_EVIDENCE_MAP_2026_12_10.md) · [Hosted run 48555190492](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48555190492). All 11 jobs completed successfully; [raw reports and exact per-test skips](https://github.com/shah-hussain-bangash/ai-security-governance/blob/f56500da36e15850644b8383b7653b091543609d/projects/nexus-ai-control/evidence/procurement-409cf90-2026-12-10/ci-completion.json) are retained. Adoption HOLD. Documentation revisions can follow this immutable application source; they do not constitute a newly tested image or deployment.

## Business problem and bounded demonstration

The demonstration is a synthetic USD 12,500 purchase for supplier `SUP-DEMO-104`. A requester can propose it but cannot approve their own action. Approval covers the exact request and policy version, with an expiry. Before dispatch, the worker rechecks requester authority, current reviewer eligibility, organization/environment scope, fingerprint, policy, permissions and expiry. A receiver receipt or authoritative status lookup establishes the observed business outcome.

The fixtures are disposable. No customer purchasing endpoint, real IdP, managed-secret deployment or production database was accepted. Senior engineering evidence here is the implementation and measured failure behavior, rather than a claim that every designed screen is a finished platform feature.

```mermaid
flowchart LR
  Requester[Authenticated requester] --> API[FastAPI admission and policy]
  API --> DB[(Durable control records)]
  Reviewer[Independent reviewer] --> API
  DB --> Worker[Separately operated worker]
  Worker --> Receiver[Synthetic Business v1 receiver]
  Receiver --> Audit[Receipt and correlated audit]
  Worker --> Audit
  DB --> Console[React requester / reviewer / operator views]
```

## Implemented boundary

The selected workflow implements scoped sessions and CSRF, policy decisions, exact-request approval, independent reviewers, durable queued actions, execution claims, idempotency, receiver reconciliation and auditable outcomes. The console supports requester submission, independent review and operator evidence/recovery journeys.

The 216-function catalogue describes design scope and is not 216 accepted runtime capabilities. The generated roadmap still records one implemented workstream awaiting acceptance and 17 partial workstreams. [Current source roadmap](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/409cf909b45505c3028e57ade63c28e815c6a32c/docs/PRODUCTION_ROADMAP.md) distinguishes implementation from environment-specific acceptance.

## Authority and dispatch decisions

| Decision | Benefit | Trade-off |
| --- | --- | --- |
| Persist intent and queued action together | Authority and queued work survive process restart | State retention and operational ownership still need deployment design |
| Bind approval to exact arguments, policy and expiry | Changed payloads and stale decisions fail before execution | A fresh request may require another independent review |
| Recheck the reviewer at dispatch | Deactivation, lost access, wrong organization/environment or self-review cannot authorize dispatch | The cutoff cannot reverse a remote operation already admitted |
| Separate worker from the API | Explicit queue ownership, claim recovery and supervision | A separate operator-managed process is required |
| Preserve unknown outcomes | A lost response does not trigger a blind second purchase | Authoritative reconciliation and an operator journey are necessary |
| Keep receiver idempotency and status lookup explicit | Duplicates and conflicting key reuse can be tested against actual stored effects | Guarantees depend on the particular receiver contract |

[Worker implementation](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/409cf909b45505c3028e57ade63c28e815c6a32c/backend/nexus/worker.py) · [Business adapter](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/409cf909b45505c3028e57ade63c28e815c6a32c/backend/nexus/business_connector.py) · [Full workflow and contract](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/409cf909b45505c3028e57ade63c28e815c6a32c/docs/FLAGSHIP_PURCHASE_WORKFLOW.md).

## Failure and recovery evidence

The tests assert stored receiver effects and application audit records, rather than inferring success solely from HTTP responses. Scenarios cover rejection, revoked access, changed payload, expired approval, cancellation, worker restart, competing workers and stale claims. Earlier unsuccessful attempts remain in the evidence history.

| Trigger | Observed recovery boundary |
| --- | --- |
| Receiver commits a purchase, response is lost | Action remains unknown; no blind write replay; authoritative reconciliation returns the original effect |
| Duplicate immutable request | Recover the original request/operation under the receiver's idempotency contract |
| Conflicting reuse of a key | Reject changed immutable intent rather than silently treating it as the original operation |
| Competing/stale worker | Claim/fencing controls prevent stale completion from replacing recovered state |
| Cancellation during uncertainty | Preserve cancellation intent and reconcile possible effects; do not pretend an accepted purchase was reversed |
| Admission acknowledgement lost before the requester sees it | Unchanged form retry returns the same key/body/ID; one action/approval remains stored |

Admission retry is separate from downstream commit/lost-response recovery. Its browser test stops the worker, so its receiver count is zero. The downstream uncertainty test commits one synthetic purchase and reconciles that purchase. Neither establishes universal exactly-once execution.

## Requester, reviewer and operator experience

The production-built browser suite exercises 27 unique scenarios. It covers the governed purchase outcomes, persisted history, scoped reference lookup, recovery, keyboard navigation/focus, narrow widths and evidence dialogs. The latest held-refresh regression preserves a user's later Execution ledger choice after submission succeeds. The error form retains entered values and explains memory-only unchanged-retry state and changed-payload risk.

Screenshots exposed two additional defects: transparent sticky evidence headings and pale light-theme field labels. Scoped theme fixes produce opaque headers; purchase labels measure 12.16:1 in light mode and 17.39:1 in dark mode at 1440px/390px. These are bounded computed-style checks, not actual screen-reader, RTL/device or complete accessibility acceptance.

![Narrow purchase dialog with readable fields and disclosure](../evidence/procurement-409cf90-captures-2026-12-10/purchase-labels-light-390.png)

![Independent review in the synthetic workflow](../evidence/procurement-409cf90-captures-2026-12-10/independent-review.png)

![Recovered operation evidence](../evidence/procurement-409cf90-captures-2026-12-10/verified-action-timeout_after_commit.png)

These 24 sanitized captures were produced after a fresh production build on clean committed application source `409cf909b45505c3028e57ade63c28e815c6a32c`. All 11 selected capture checks passed; they overlap the full 27-case browser suite. The reviewer decision label now measures 11.38:1 and light-theme canonical-action disclosure 9.02:1. Earlier 41d8cc0 screenshots remain historical. No screen-reader/device/RTL or production acceptance is claimed.

## Bounded document-backed AI

The procurement demonstration uses authorized document retrieval; the separate bounded answer evaluation exercises a maintenance-policy source through the same source-linked inference controls. That evaluation is not an end-to-end model-generated purchase decision. A model answer does not grant tool authority.

At source `1b8ea07dda765fe624620be0d5f3fc0a37369643`, four frozen developer-authored English/Arabic fact and instruction-canary cases ran against locally installed `qwen2.5:3b` through Ollama 0.40.21. Final measured usage was 701 prompt/117 output tokens; provider HTTP/body duration mean 1.1075s, maximum 3.8643s, excluding the complete retrieval/auth journey. All four passed narrow duration/citation-presence/script/canary controls. These controls do not establish citation entailment, representative grounding or model-refusal quality.

Missing/deleted source requests are withheld by application gates; those are not measured model refusals. Mock fixture controls, preliminary model campaigns and the final four model calls are reported separately. Qualified independent English/Arabic labels and answer review remain pending. [Frozen cases, model digest, raw answers and scope](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/409cf909b45505c3028e57ade63c28e815c6a32c/docs/BOUNDED_AI_EVALUATION_2026_12_10.md).

## Operational measurements and limits

The earlier source-bound local run at 1b8ea07 passed 2,722 backend cases with 31 skips. Application backend runtime, requirements and image recipes are unchanged at the assessed release; native verification and reviewer CSS/browser checks changed. Separately, the assessed-source hosted matrices separately passed 2,735/22 skipped on each Python version and 2,716/17 skipped on PostgreSQL, with 24/0 skipped recovery cases. The reports overlap and are not summed as unique coverage.

One bounded 32-action/4-worker exercise measured 3.088s elapsed, end-to-end p95 2252.36ms, submission p95 800.302ms and 10.361 actions/s with zero recorded action errors. It used in-process SQLite and amounts below the independent-approval threshold. It excludes network and human review latency and is not capacity/soak acceptance.

Disposable backup checks and 39-step encrypted SQLite recovery exercise retained source state and verified recovered records without replay. They did not restore an active application database or prove customer/PostgreSQL restore, measured RPO/RTO or production cutover. [Operational evidence and retained failures](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/409cf909b45505c3028e57ade63c28e815c6a32c/docs/PROCUREMENT_RELEASE_CANDIDATE_2026_12_10.md).

## Image, dependency and provenance scope

The assessed hosted checkout is `952e2d825e3da0154e4bebfb84565f2139e61e07`, tree `fce31db6167a306ee01e591927ba5c735f70657b`, equal to release `409cf909b45505c3028e57ade63c28e815c6a32c`. New default/experimental image records retain separate local/configuration/manifest/repository identities, source, SBOM/scan hashes, Syft 1.57.2, Grype 0.122.1 and database v6.1.10 built 10 December. Archive digests were recomputed.

| Image | Assessed local identity | Remaining findings |
| --- | --- | --- |
| Default root Dockerfile | `sha256:8d591d4bed0c739704ccbda72723ff4e6254180109bc6cd96809620db4a75315` | 57 High / 68 Medium / 12 Low / 55 Negligible |
| Experimental Ubuntu, not adopted | `sha256:2acaecbfa31180cf3bf62501e7b9c14af870b589efe2a94e50ee4b3f51345d19` | 180 Medium / 6 Low |

Passing the fail-on-Critical policy is not independent security acceptance. Expat applicability, coreutils provider/source mapping, other findings and exact native compiler/header provenance remain open. No suppression or risk waiver was introduced. Installed RECORD consistency does not authenticate publishers. [Current exact-source image evidence](https://github.com/shah-hussain-bangash/ai-security-governance/blob/f56500da36e15850644b8383b7653b091543609d/projects/nexus-ai-control/evidence/procurement-409cf90-2026-12-10/README.md) · [Historical coreutils mapping review](https://github.com/shah-hussain-bangash/ai-security-governance/blob/f96d522422c2391836a7c6d07987f32a15edf24d/projects/nexus-ai-control/evidence/procurement-publication-2026-12-10/coreutils-mapping-review.json).

[Fresh selected native proof](https://github.com/shah-hussain-bangash/ai-security-governance/blob/f56500da36e15850644b8383b7653b091543609d/projects/nexus-ai-control/evidence/procurement-409cf90-2026-12-10/README.md) matches 66 measured files to exact public wheels, including 26 Pillow files. Four publisher signatures cover 50 files; eight negative controls reject as expected. Psycopg provenance is HTTP 404 for 16 index-only bindings. [Explicit SBOM boundary](https://github.com/shah-hussain-bangash/ai-security-governance/blob/f56500da36e15850644b8383b7653b091543609d/projects/nexus-ai-control/evidence/procurement-409cf90-2026-12-10/selected-inventory-boundary.json) lists 10 further shared objects in four excluded distributions; OS/CPython libraries and exact compiler/header inputs remain outside the proof. [Fresh vendor-fix checks](https://github.com/shah-hussain-bangash/ai-security-governance/blob/f56500da36e15850644b8383b7653b091543609d/projects/nexus-ai-control/evidence/procurement-409cf90-2026-12-10/vendor-fix-recheck.json) retain selected SQLite/GCC/Expat findings as open.

[Procurement workflow CI map](https://github.com/shah-hussain-bangash/ai-security-governance/blob/f56500da36e15850644b8383b7653b091543609d/projects/nexus-ai-control/evidence/procurement-409cf90-2026-12-10/procurement-workflow-ci-map.json) binds the complete authenticated journey, nine dispatch revalidation variants, rejection/cancellation, real loopback TLS lost-response recovery and PostgreSQL worker competition to actual passing report entries. Its reference receipt records one purchase, one dispatch attempt, POST then GET and correlated audit events; this is bounded synthetic recovery evidence.

The successful hosted frontend jobs perform a fresh dependency installation; the earlier local checkout reused dependencies after an offline cache-access failure. Local Python, container runtimes and hosted matrices are separate environments. Neither a scan count nor a green job turns the source into a production deployment.

## Reproduce and review

Use the [repository setup](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/409cf909b45505c3028e57ade63c28e815c6a32c/README.md) and disposable fixtures. Run the frontend checks/build and backend browser tests with the documented trusted browser, then selected API/recovery checks. The existing hosted workflow covers Python 3.12/3.14, PostgreSQL, Windows, Node 22/24, browser, OPA, Compose and separate image gates. Follow [the evidence map](../RELEASE_EVIDENCE_MAP_2026_12_10.md) for exact revisions, raw results and skips; do not add overlapping platform suites together as unique cases.

The original 21 November case-study review, source 6fd8dcb and run 44884584540 remain historical. Their 954 backend/100 frontend figures and schema 11 description are not current verification. [Original reviewed baseline](https://github.com/shah-hussain-bangash/nexus-ai-control/commit/6fd8dcb6e84ce181db5b587426555facf9d34cd6).

## Remaining decisions

Adoption stays HOLD. Review the complete current CI outcome and default-image findings, obtain independent security/native-build review and qualified bilingual/accessibility review, then define an authorized customer sandbox with identity/secrets/operations owners. Customer, cloud, managed-secret, real IdP, representative load and production acceptance remain pending. No main merge, primary schema upgrade, deployment or paid resource is authorized by this case study.
