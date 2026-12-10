# NEXUS AI Control

> [Final procurement dialog follow-up](docs/DIALOG_DISCLOSURE_CONTRAST_2026_12_10.md) covers the purchase disclosure alongside reviewer controls. Local 27 browser cases and 219 frontend checks/build pass; final-source hosted and image checks are pending. Earlier results retain their exact source scopes.

> [Reviewer control follow-up](docs/REVIEWER_CONTROL_CONTRAST_2026_12_10.md) fixes measured low contrast in the decision label and canonical-action disclosure. Local 27-case browser and 219 frontend/build checks pass; fresh hosted and final-image evidence is required for this new source. Earlier native/image reports retain their own revisions.

> [Pillow inventory follow-up](docs/NATIVE_PILLOW_INVENTORY_2026_12_10.md) adds the omitted renderer to the selected native measurements. Fresh hosted/image verification is pending; a93b255 below remains the prior assessed baseline until the new results complete. Application runtime and dependency pins are unchanged.

**A governed execution control plane: turn a proposed business action into an independently reviewed, permission-checked operation with recoverable evidence.**

AI agents can propose purchases or retrieve enterprise documents. The engineering problem is controlling what they may read and change, proving who approved the exact request, and handling a timeout when the business effect may already exist. NEXUS implements that boundary with a React/TypeScript console, FastAPI, durable SQL state, policy evaluation and a separately operated worker.

**Flagship workflow:** a synthetic USD 12,500 purchase for `SUP-DEMO-104`. An authenticated requester retrieves authorized procurement evidence, submits the purchase, an independent reviewer approves its fingerprint/policy/expiry, and the worker revalidates before dispatch. A lost response remains unknown until the original operation is reconciled. The tested recovery scenario produces one downstream synthetic purchase, without an automatic second write. This is not a general exactly-once guarantee.

**Assessed application release:** `a93b255b2129d9588d2557cfd59d932798e9e5b1`, schema 12, console 0.16.2. [All 11 CI jobs passed](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48531402656): Python 3.12/3.14 each 2,731 passed/22 skipped; PostgreSQL 2,712 passed/17 skipped plus 24 recovery cases passed; browser 23 passed/0 skipped; Windows 22 passed/1 skipped; Node 22/24 each 219 checks/build; OPA, Compose and separate image gates passed. These platform suites overlap. [Raw completion receipt](https://github.com/shah-hussain-bangash/ai-security-governance/blob/61e931648c357aa631e13ba0f25a52c77bbd8eac/projects/nexus-ai-control/evidence/procurement-publication-2026-12-10/ci-completion.json).

**Adoption HOLD:** the default image retains 57 High findings. Independent security/native provenance, bilingual/accessibility and authorized external acceptance remain open. [Current case study](docs/case-study/NEXUS_AI_CONTROL_CASE_STUDY.md) · [Revision/evidence map](docs/RELEASE_EVIDENCE_MAP_2026_12_10.md) · [Draft PR 120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120). Later Markdown-only review commits are separate from the assessed application/image. No merge, primary upgrade or deployment.

[Walkthrough and connector contract](docs/FLAGSHIP_PURCHASE_WORKFLOW.md) · [Earlier workflow baseline](docs/evidence/flagship-purchase-2026-12-07/README.md) · [Architecture](docs/ENTERPRISE_ARCHITECTURE.md) · [Production roadmap](docs/PRODUCTION_ROADMAP.md)

**Historical local UI milestone:** [UI evidence and captures](docs/PROCUREMENT_FORM_READABILITY.md), source `41d8cc0`, passed 219 frontend checks/build and 23 browser scenarios. Its tracked frontend tree is identical at assessed release a93b255. Current hosted results and remaining gates are in the [release evidence map](docs/RELEASE_EVIDENCE_MAP_2026_12_10.md).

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

Use a **new checkout/directory**. Draft PR 120 consolidates the unmerged hardening/procurement stack and reviewer guard; main remains separate. Reproduce the assessed application source a93b255 in a fresh clone. Setup creates a new schema 12 synthetic workspace; an existing schema 11 installation remains separate and must not be upgraded for this demonstration.

The hosted matrix tests Python 3.12/3.14 and Node 22/24. On Windows, create a fresh checkout, select the assessed revision, then run setup:

```powershell
git clone https://github.com/shah-hussain-bangash/nexus-ai-control.git nexus-procurement-demo
cd nexus-procurement-demo
git checkout --detach a93b255b2129d9588d2557cfd59d932798e9e5b1
npm.cmd run setup
npm.cmd start
```

Use the loopback URL and generated local app password printed by setup. Requester/owner, reviewer and auditor demo accounts are separate; keep passwords private. Setup creates private `backend/.env` and local data. Keep the launcher terminal open; Ctrl+C stops its API/worker. [Cursor setup, ports and lifecycle](CURSOR_QUICKSTART.md). No paid key is required for the synthetic workflow. Do not enable live inference or HTTP customer mode merely to run the demo.

## Demonstrate one business outcome

1. In the disposable console, submit **Run governed action → Procurement Atlas → Purchase requests**, supplier `SUP-DEMO-104`, USD `12500.00`, and a clearly synthetic purpose. The policy requires independent review.
2. Verify that the requester cannot approve. In a separate browser session, sign in as `reviewer@nexus.local`, inspect the exact payload, fingerprint, policy and expiry, then approve.
3. Inspect the execution ledger and audit timeline. Show the matching amount, result, attempt count and synthetic business reference.
4. Run the automated workflow suite below to demonstrate permission-aware retrieval, altered/expired approval rejection, grant revocation, timeout after commit, reopened-state reconciliation and zero duplicate effects. The browser test separately stops/restarts a real OS worker process. The real loopback HTTPS test separately exercises a connection closed after commit.

![Independent review of a synthetic purchase, captured from the disposable browser test](docs/evidence/purchase-labels-2026-12-10/independent-review.png)

![Recovered synthetic purchase and audit evidence after lost response](docs/evidence/purchase-labels-2026-12-10/verified-action-timeout_after_commit.png)

These final local captures show synthetic independent review and timeout/reconciliation evidence at UI source 41d8cc0. Its tracked frontend tree is identical at assessed release a93b255; the full hosted browser suite separately passed 23 cases. No external sandbox or production acceptance is depicted. [Exact walkthrough, scope distinctions and reproducible commands](docs/FLAGSHIP_PURCHASE_WORKFLOW.md).

## Reproduce the governance and failure checks

After installing `backend/requirements-dev.txt`, from `backend`:

```powershell
python -m pytest tests/test_flagship_purchase_workflow.py tests/test_business_reference.py tests/test_business_connector.py tests/test_business_sandbox.py tests/test_execution_completion_fence.py tests/test_execution_operational_evidence.py tests/test_control_plane.py tests/test_documents.py tests/test_document_environment_context.py -q
```

Use disposable test databases only; leave `NEXUS_TEST_DATABASE_URL` unset for SQLite. PostgreSQL tests require explicit disposable-schema authorization. Browser reproduction additionally installs `backend/requirements-browser.txt`, builds `frontend`, and uses Playwright Chromium or an explicitly selected trusted Chromium executable. The walkthrough gives commands and evidence output paths.

| Evidence scope | What is implemented/tested | Acceptance boundary |
| --- | --- | --- |
| Local synthetic reference | Actual NEXUS API/worker + Business v1 adapter, persisted reference gateway, ACL retrieval, independent review, unknown outcome and authoritative reconciliation | In-process test transport; no external TLS/customer endpoint |
| Local loopback HTTPS | Actual TLS adapter; untrusted CA rejection; connection lost after one synthetic commit; original-result lookup | Disposable single-tenant test service, not a customer sandbox |
| Browser and process | Separate browser sessions, real API and OS worker replacement, matching ledger result, one synthetic purchase, readable approval heading/explanation | Built-in synthetic ledger; no model/provider/customer called |
| Hosted CI | Supported-version backend/frontend, PostgreSQL, browser, policy, image and lifecycle checks | Assessed source a93b255; [raw reports, hashes and per-test skips](https://github.com/shah-hussain-bangash/ai-security-governance/blob/61e931648c357aa631e13ba0f25a52c77bbd8eac/projects/nexus-ai-control/evidence/procurement-publication-2026-12-10/ci-completion.json) |
| External sandbox / production | [Acceptance plan](docs/acceptance/EXTERNAL_SANDBOX_VERIFICATION.md) | **Pending** approved system, scoped credentials and authoritative downstream evidence |

## Release risks and acceptance gates

The baseline `4e42cad` passed 11 CI jobs on 7 December 2026. Its hosted experimental candidate still reported 189 Medium/6 Low findings; the default image had 55 High findings, with exact source/image/database scopes in the [security review](https://github.com/shah-hussain-bangash/ai-security-governance/blob/e01782d6e14e4af3c3a184c5641e76a3156c52de/projects/nexus-ai-control/README.md). Those are historical baseline measurements, not automatically a scan of this change. No suppression, waiver or security acceptance is implied. The [current assessed-source receipt](https://github.com/shah-hussain-bangash/ai-security-governance/blob/61e931648c357aa631e13ba0f25a52c77bbd8eac/projects/nexus-ai-control/evidence/procurement-publication-2026-12-10/README.md) records the new default/experimental images and findings separately.

Remaining gates: supported vulnerability fixes and native-build provenance; approved external sandbox/resource mapping; institutional identity/MFA and offboarding; managed secrets/rotation and enforced egress; representative AI-quality, accessibility, sustained-load, alerting and deployment recovery/RPO/RTO acceptance. [Risk triage](docs/acceptance/IMAGE_VULNERABILITY_TRIAGE.md) · [Incident runbook](docs/operations/governed-execution-incident-runbook.md).

The generated roadmap currently lists 1 implemented workstream awaiting acceptance and 17 partial workstreams. The 18-area/216-function catalogue and `demo-preview` are design previews, not 216 working services. The authenticated application, synthetic contract exercises, optional model controls and unimplemented external acceptance are distinct. [Documentation index](docs/README.md) · [Earlier demonstration history](docs/FLAGSHIP_DEMO_GUIDE.md).

**Local portfolio/pilot evidence, not complete production readiness.** Existing-account data/settings are preserved; no cloud deployment, paid provisioning or customer integration is implied.
