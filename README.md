# NEXUS AI Control

**A governed execution control plane: turn a proposed business action into an independently reviewed, permission-checked operation with recoverable evidence.**

AI agents can propose purchases or retrieve enterprise documents. The engineering problem is controlling what they may read and change, proving who approved the exact request, and handling a timeout when the business effect may already exist. NEXUS implements that boundary with a React/TypeScript console, FastAPI, durable SQL state, policy evaluation and a separately operated worker.

**Flagship workflow:** a synthetic USD 12,500 purchase for `SUP-DEMO-104`. An authenticated requester retrieves authorized procurement evidence, submits the purchase, an independent reviewer approves its fingerprint/policy/expiry, and the worker revalidates before dispatch. A lost response remains unknown until the original operation is reconciled. The tested recovery scenario produces one downstream synthetic purchase, without an automatic second write. This is not a general exactly-once guarantee.

**Current assessed application:** `b676f65654c2c2e881230622f9043b797e005767`, schema 12, console 0.16.2. [All 11 jobs passed](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48721936306); [source-bound reports, image identities and remaining gates](docs/RELEASE_EVIDENCE_MAP_2026_12_11.md). Business receipts now require unambiguous JSON. A committed purchase with an invalid acknowledgement remains uncertain until a valid authoritative lookup; the test asserts one stored purchase and no automatic write replay.

**Adoption HOLD:** the default image retains 57 High findings. Independent security/native provenance, bilingual/accessibility and authorized external acceptance remain open. [Current case study](docs/case-study/NEXUS_AI_CONTROL_CASE_STUDY.md) · [Revision/evidence map](docs/RELEASE_EVIDENCE_MAP_2026_12_11.md) · [Draft PR 120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120). Later documentation/evidence commits remain separate from their assessed application/image. No merge, primary upgrade or deployment. [Current-image publisher/remediation evidence](https://github.com/shah-hussain-bangash/ai-security-governance/blob/6f90a8f6ee4ded490c6bacd37ab8ae671fa4f6b0/projects/nexus-ai-control/evidence/image-remediation-b676f65-2026-12-11/README.md) binds 50 selected files to expected publishers, with 16 index-only and further native/provider applicability gaps; no default-image switch or finding suppression.

[Walkthrough and connector contract](docs/FLAGSHIP_PURCHASE_WORKFLOW.md) · [Earlier workflow baseline](docs/evidence/flagship-purchase-2026-12-07/README.md) · [Architecture](docs/ENTERPRISE_ARCHITECTURE.md) · [Production roadmap](docs/PRODUCTION_ROADMAP.md)

**Current UI evidence:** [24 sanitized captures and source-bound receipt](docs/evidence/receipt-json-b676f65-captures-2026-12-11/receipt.json) follow a fresh production build on clean source `b676f65654c2c2e881230622f9043b797e005767`. All 11 selected capture checks passed; hosted browser passed 27. Suites overlap. Screen-reader/device/RTL acceptance remains pending.

**Bounded AI evidence:** [Six frozen English–Arabic local-model outputs with exact source/prompt/response traces](https://github.com/shah-hussain-bangash/ai-security-governance/blob/133598f22d282058e478d4f81e0a9be163bf5816/projects/nexus-ai-control/evidence/answer-trace-b676f65-2026-12-11/README.md) keep actual inference separate from canned fixtures. Two unsupported-question answers and all qualified grounding/citation/refusal/language judgments remain pending; no model-quality score is claimed. [Offline review intake](https://github.com/shah-hussain-bangash/ai-security-governance/blob/f74f111b923e14d7d4a826857de1bffa42b480dc/projects/nexus-ai-control/evidence/answer-review-intake-2026-12-11/README.md) keeps incomplete or structurally complete-but-unverified labels from being treated as acceptance; independent review remains pending.

[Action history](docs/ACTION_HISTORY.md) · [Approval history](docs/APPROVAL_HISTORY.md) · [Reference lookup](docs/HISTORY_REFERENCE_LOOKUP.md) · [Overview measurements](docs/OVERVIEW_AGGREGATION.md) · [Unknown attention](docs/OVERVIEW_ATTENTION.md) · [Unknown shortcut](docs/UNKNOWN_OUTCOME_SHORTCUT.md) · [Pending review shortcut](docs/PENDING_REVIEW_SHORTCUT.md)

## Engineering contribution demonstrated

- Separate requesting, reviewing and operating authority; enforce organization/environment and document ACLs at the API.
- Bind approval to canonical arguments, policy version and expiry; recheck grants, requester, current reviewer eligibility, destination and approval at dispatch.
- Persist intent identity, worker claims, attempts, receipts and correlated audit events; preserve uncertainty instead of silently retrying a possible purchase.
- Validate a versioned Business v1 contract, including downstream deduplication and authoritative operation lookup.
- Test business effects and audit history alongside API responses, browser behavior, real loopback TLS failure and recovery.
- Retain reproducible source/image/tool evidence, explicit skips and unresolved security findings. Functional CI is not security acceptance.

The 216-function catalogue is a secondary design preview, not a claim that every function is delivered. The roadmap records implemented and partial boundaries.

These are inspectable repository artifacts, not claims of customer adoption, employment delivery, savings or institutional certification. The selected journey is manually initiated; a model does not autonomously decide or approve this purchase. Retrieved policy text is supporting evidence, not automatically included in the action's approval hash.

## Request path and architecture

```mermaid
flowchart LR
  U[Authenticated requester] --> R[ACL-filtered policy retrieval]
  U --> A[Typed action and intent key]
  A --> P[Grant and policy decision]
  P --> H[Independent exact-request approval]
  H --> D[(Durable SQL action and audit)]
  D --> W[Worker claim and dispatch revalidation]
  W --> B[Business v1 adapter]
  B --> G[Synthetic reference or approved sandbox]
  G --> V[Match receipt to original request]
  V --> D
  B --> X[Uncertain outcome: no automatic write replay]
  X --> L[Authoritative operation lookup]
  L --> V
```

The default local installation uses SQLite, reference policy and the built-in synthetic connector. PostgreSQL/OPA and a fixed HTTPS business adapter are implemented, but require their own configuration and acceptance. [Source/trust-boundary map](docs/ENTERPRISE_ARCHITECTURE.md). A reference gateway is a local contract implementation, **not an external customer integration**.

## Run in a fresh local workspace

Use a **new checkout/directory**. Draft PR 120 consolidates the unmerged hardening/procurement stack and reviewer guard; main remains separate. Reproduce assessed application `b676f65654c2c2e881230622f9043b797e005767` in a fresh clone. Setup creates a new schema 12 synthetic workspace; an existing schema 11 installation remains separate and must not be upgraded for this demonstration.

The hosted matrix tests Python 3.12/3.14 and Node 22/24. On Windows with Git, Python 3.14 and Node 22 or 24 installed, create a fresh checkout, select the assessed revision and create the dedicated environment before setup:

```powershell
git clone https://github.com/shah-hussain-bangash/nexus-ai-control.git nexus-procurement-demo
cd nexus-procurement-demo
git checkout --detach b676f65654c2c2e881230622f9043b797e005767
py -3.14 -m venv .venv
npm.cmd run setup
npm.cmd start
```

Use the loopback URL and generated local app password printed by setup. Requester/owner, reviewer and auditor demo accounts are separate; keep passwords private. Setup creates private `backend/.env` and local data. Keep the launcher terminal open; Ctrl+C stops its API/worker. [Cursor setup, ports and lifecycle](CURSOR_QUICKSTART.md). No paid key is required for the synthetic workflow. Do not enable live inference or HTTP customer mode merely to run the demo.

## Demonstrate one business outcome

1. In the disposable console, submit **Run governed action → Procurement Atlas → Purchase requests**, supplier `SUP-DEMO-104`, USD `12500.00`, and a clearly synthetic purpose. The policy requires independent review.
2. Verify that the requester cannot approve. In a separate browser session, sign in as `reviewer@nexus.local`, inspect the exact payload, fingerprint, policy and expiry, then approve.
3. Inspect the execution ledger and audit timeline. Show the matching amount, result, attempt count and synthetic business reference.
4. Run the automated workflow suite below to demonstrate permission-aware retrieval, altered/expired approval rejection, grant revocation, timeout after commit, reopened-state reconciliation and zero duplicate effects. The browser test separately stops/restarts a real OS worker process. The real loopback HTTPS test separately exercises a connection closed after commit.

![Independent review of a synthetic purchase, captured from the disposable browser test](docs/evidence/receipt-json-b676f65-captures-2026-12-11/independent-review.png)

![Recovered synthetic purchase and audit evidence after lost response](docs/evidence/receipt-json-b676f65-captures-2026-12-11/verified-action-timeout_after_commit.png)

These retained local captures show synthetic independent review and timeout/reconciliation evidence at committed application `b676f65654c2c2e881230622f9043b797e005767`, after its production build. The capture receipt records reused dependencies; this is not a clean dependency installation. All 11 selected capture checks passed, overlapping the 27-case full browser suite. No external sandbox or production acceptance is depicted. [Exact walkthrough and boundaries](docs/FLAGSHIP_PURCHASE_WORKFLOW.md).

## Reproduce the governance and failure checks

After the fresh Windows setup above, use its dedicated interpreter. From the repository root:

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt
Set-Location backend
..\.venv\Scripts\python.exe -m pytest tests/test_flagship_purchase_workflow.py tests/test_business_reference.py tests/test_business_connector.py tests/test_business_sandbox.py tests/test_execution_completion_fence.py tests/test_execution_operational_evidence.py tests/test_control_plane.py tests/test_documents.py tests/test_document_environment_context.py -q
```

Use disposable test databases only; leave `NEXUS_TEST_DATABASE_URL` unset for SQLite. PostgreSQL tests require explicit disposable-schema authorization. Browser reproduction additionally installs `backend/requirements-browser.txt`, builds `frontend`, and uses Playwright Chromium or an explicitly selected trusted Chromium executable. The walkthrough gives commands and evidence output paths.

| Evidence scope | What is implemented/tested | Acceptance boundary |
| --- | --- | --- |
| Local synthetic reference | Actual NEXUS API/worker + Business v1 adapter, persisted reference gateway, ACL retrieval, independent review, unknown outcome and authoritative reconciliation | In-process test transport; no external TLS/customer endpoint |
| Local loopback HTTPS | Actual TLS adapter; untrusted CA rejection; connection lost after one synthetic commit; original-result lookup | Disposable single-tenant test service, not a customer sandbox |
| Browser and process | Separate browser sessions, real API and OS worker replacement, matching ledger result, one synthetic purchase, readable approval heading/explanation | Built-in synthetic ledger; no model/provider/customer called |
| Hosted CI | Supported-version backend/frontend, PostgreSQL, browser, policy, image and lifecycle checks | Assessed source b676f65; [raw reports, hashes and per-test skips](https://github.com/shah-hussain-bangash/ai-security-governance/blob/2cedc31693a5eec79373b82572e087b105db063c/projects/nexus-ai-control/evidence/receipt-json-b676f65-2026-12-11/ci-completion.json) |
| External sandbox / production | [Acceptance plan](docs/acceptance/EXTERNAL_SANDBOX_VERIFICATION.md) | **Pending** approved system, scoped credentials and authoritative downstream evidence |

## Release risks and acceptance gates

**11 December — package mapping review:** [Four-package graph and exact archive correlation](https://github.com/shah-hussain-bangash/ai-security-governance/blob/ce185df727a26d6de6e56094c1e7bce327cab2f3/projects/nexus-ai-control/evidence/coreutils-provider-b676f65-2026-12-11/README.md) identify both GNU and Rust payloads in the retained experimental image. Eight selected payload hashes match four exact-version Ubuntu archives. GNU `gnu-coreutils` is `9.7-3ubuntu2.1`; the two GNU findings match the separate `coreutils-from` compatibility package name/version. Two GNU mapping corrections and one Rust CVE-2026-35371 vendor/source applicability correction are proposed for independent security review, with no accepted disposition. Rust CVE-2026-35370 remains open. All raw findings remain unchanged (experimental 180 Medium / 6 Low; default 57 High). No suppression, accepted VEX, image rebuild or default switch. [Signed archive follow-up](https://github.com/shah-hussain-bangash/ai-security-governance/blob/e8e40def7e7e4b209635f1e93452f1722caa0e4b/projects/nexus-ai-control/evidence/archive-auth-b676f65-2026-12-11/README.md) now verifies three release signatures, six index hashes and the four binary/three Rust source file hashes under the pinned Ubuntu vendor key. Five tampering controls reject. No Valid-Until field is present, so this is not an anti-rollback/latest-state guarantee. Source-to-binary build provenance, configured APT upgrade and fresh filesystem/reachability checks remain unverified. Both image paths remain HOLD; qualified bilingual review remains pending per user instruction.

[Current-source recovery and restart audit](https://github.com/shah-hussain-bangash/ai-security-governance/blob/2ed4f0dee69c83ae768414aeadac1370c83d0685/projects/nexus-ai-control/evidence/operations-b676f65-2026-12-11/README.md) separates one actual PostgreSQL fixture restore/rollback from safety cases, controlled worker replacement and native shutdown. No measured production RTO/RPO or abrupt-crash acceptance.

The baseline `4e42cad` passed 11 CI jobs on 7 December 2026. Its hosted experimental candidate still reported 189 Medium/6 Low findings; the default image had 55 High findings, with exact source/image/database scopes in the [security review](https://github.com/shah-hussain-bangash/ai-security-governance/blob/e01782d6e14e4af3c3a184c5641e76a3156c52de/projects/nexus-ai-control/README.md). Those are historical baseline measurements, not automatically a scan of this change. No suppression, waiver or security acceptance is implied. The [current assessed-source receipt](https://github.com/shah-hussain-bangash/ai-security-governance/blob/2cedc31693a5eec79373b82572e087b105db063c/projects/nexus-ai-control/evidence/receipt-json-b676f65-2026-12-11/README.md) records the new default/experimental images and findings separately.

Remaining gates: supported vulnerability fixes and native-build provenance; approved external sandbox/resource mapping; institutional identity/MFA and offboarding; managed secrets/rotation and enforced egress; representative AI-quality, accessibility, sustained-load, alerting and deployment recovery/RPO/RTO acceptance. [Risk triage](docs/acceptance/IMAGE_VULNERABILITY_TRIAGE.md) · [Incident runbook](docs/operations/governed-execution-incident-runbook.md).

The generated roadmap currently lists 1 implemented workstream awaiting acceptance and 17 partial workstreams. The 18-area/216-function catalogue and `demo-preview` are design previews, not 216 working services. The authenticated application, synthetic contract exercises, optional model controls and unimplemented external acceptance are distinct. [Documentation index](docs/README.md) · [Earlier demonstration history](docs/FLAGSHIP_DEMO_GUIDE.md).

**Local portfolio/pilot evidence, not complete production readiness.** Existing-account data/settings are preserved; no cloud deployment, paid provisioning or customer integration is implied.
