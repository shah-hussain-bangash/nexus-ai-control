# NEXUS AI Control

**Assessed release:** `a93b255b2129d9588d2557cfd59d932798e9e5b1`, schema 12. [Current case study](docs/case-study/NEXUS_AI_CONTROL_CASE_STUDY.md) and [revision/evidence map](docs/RELEASE_EVIDENCE_MAP_2026_12_10.md) bind procurement, screenshots, CI and acceptance boundaries to that immutable source. Later documentation commits are separate from the tested application/image.

> [Hosted follow-up](docs/HOSTED_PUBLICATION_FOLLOWUP.md) retains the first hosted browser failure, synchronization correction and separate dated image scans. Latest-head outcomes are tracked in PR120.

**GitHub review:** [Consolidated draft PR #120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120) is published. [Publication and companion evidence](docs/GITHUB_PUBLICATION_2026_12_10.md) distinguishes ongoing hosted checks from the source-bound local results below. No merge or deployment; adoption HOLD.

**A governed execution control plane: turn a proposed business action into an independently reviewed, permission-checked operation with recoverable evidence.**

AI agents can propose purchases or retrieve enterprise documents. The engineering problem is controlling what they may read and change, proving who approved the exact request, and handling a timeout when the business effect may already exist. NEXUS implements that boundary with a React/TypeScript console, FastAPI, durable SQL state, policy evaluation and a separately operated worker.

**Flagship workflow:** a synthetic USD 12,500 purchase for `SUP-DEMO-104`. An authenticated requester retrieves authorized procurement evidence, submits the purchase, an independent reviewer approves its fingerprint/policy/expiry, and the worker revalidates before dispatch. A lost response remains unknown until the original operation is reconciled. The tested recovery scenario produces one downstream synthetic purchase, without an automatic second write. This is not a general exactly-once guarantee.

[Walkthrough and connector contract](docs/FLAGSHIP_PURCHASE_WORKFLOW.md) · [Workflow evidence](docs/evidence/flagship-purchase-2026-12-07/README.md) · [Architecture](docs/ENTERPRISE_ARCHITECTURE.md) · [Production roadmap](docs/PRODUCTION_ROADMAP.md)

**Local candidate — 10 December 2026:** [Current procurement UI evidence](docs/PROCUREMENT_FORM_READABILITY.md), source `41d8cc0580d4c5c979affde80019ffb9557bd1b2`, passed 219 frontend checks/build and 23 browser scenarios. Includes unchanged submission retry, preserved navigation, readable light-theme field labels and opaque evidence headers. Backend runtime/tests/pins/workflows are unchanged from the [integrated candidate](docs/PROCUREMENT_RELEASE_CANDIDATE_2026_12_10.md) at 1b8ea07 (2,722 passes/31 skips), not rerun here. Exact-tree CI, current image/digest/scan and independent/external acceptance remain open. No merge, primary upgrade or deployment.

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

Use a **new checkout/directory**. Do not run setup over an existing-account workspace for this demonstration. Review changes are stacked above unmerged PR115/116; follow the exact review revision and CI link in the evidence record rather than assuming `main` contains them. Current review schema is12; an older schema11 installation is separate.

On Windows, install Python3.12+ and Node22/24, open the new repository folder in Cursor, then:

```powershell
npm.cmd run setup
npm.cmd start
```

Use the loopback URL and generated local app password printed by setup. Requester/owner, reviewer and auditor demo accounts are separate; keep passwords private. Setup creates private `backend/.env` and local data. Keep the launcher terminal open; Ctrl+C stops its API/worker. [Cursor setup, ports and lifecycle](CURSOR_QUICKSTART.md). No paid key is required for the synthetic workflow. Do not enable live inference or HTTP customer mode merely to run the demo.

## Demonstrate one business outcome

1. In the disposable console, submit **Run governed action → Procurement Atlas → Purchase requests**, supplier `SUP-DEMO-104`, USD `12500.00`, and a clearly synthetic purpose. The policy requires independent review.
2. Verify that the requester cannot approve. In a separate browser session, sign in as `reviewer@nexus.local`, inspect the exact payload, fingerprint, policy and expiry, then approve.
3. Inspect the execution ledger and audit timeline. Show the matching amount, result, attempt count and synthetic business reference.
4. Run the automated workflow suite below to demonstrate permission-aware retrieval, altered/expired approval rejection, grant revocation, timeout after commit, reopened-state reconciliation and zero duplicate effects. The browser test separately stops/restarts a real OS worker process. The real loopback HTTPS test separately exercises a connection closed after commit.

![Independent review of a synthetic purchase, captured from the disposable browser test](docs/evidence/flagship-purchase-2026-12-07/independent-review.png)

![Verified synthetic purchase and audit timeline after a new worker process starts](docs/evidence/flagship-purchase-2026-12-07/verified-action.png)

Screenshots show only synthetic local records. They do not depict the timeout/reconciliation scenario or an external sandbox. [Exact walkthrough, scope distinctions and reproducible commands](docs/FLAGSHIP_PURCHASE_WORKFLOW.md).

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
| Hosted CI | Supported-version backend/frontend, PostgreSQL, browser, policy, image and lifecycle checks | Exact revision/artifacts and skips in [dated evidence](docs/evidence/flagship-purchase-2026-12-07/README.md) |
| External sandbox / production | [Acceptance plan](docs/acceptance/EXTERNAL_SANDBOX_VERIFICATION.md) | **Pending** approved system, scoped credentials and authoritative downstream evidence |

## Release risks and acceptance gates

The baseline `4e42cad` passed11 CI jobs on7December2026. Its hosted experimental candidate still reported189 Medium/6 Low findings; the default image had55 High findings, with exact source/image/database scopes in the [security review](https://github.com/shah-hussain-bangash/ai-security-governance/blob/e01782d6e14e4af3c3a184c5641e76a3156c52de/projects/nexus-ai-control/README.md). Those are historical baseline measurements, not automatically a scan of this change. No suppression, waiver or security acceptance is implied. The current evidence record identifies subsequent CI/scans and differences.

Remaining gates: supported vulnerability fixes and native-build provenance; approved external sandbox/resource mapping; institutional identity/MFA and offboarding; managed secrets/rotation and enforced egress; representative AI-quality, accessibility, sustained-load, alerting and deployment recovery/RPO/RTO acceptance. [Risk triage](docs/acceptance/IMAGE_VULNERABILITY_TRIAGE.md) · [Incident runbook](docs/operations/governed-execution-incident-runbook.md).

The generated roadmap currently lists1 implemented workstream awaiting acceptance and 17 partial workstreams. The18-area/216-function catalogue and `demo-preview` are design previews, not216 working services. The authenticated application, synthetic contract exercises, optional model controls and unimplemented external acceptance are distinct. [Documentation index](docs/README.md) · [Earlier demonstration history](docs/FLAGSHIP_DEMO_GUIDE.md).

**Local portfolio/pilot evidence, not complete production readiness.** Existing-account data/settings are preserved; no cloud deployment, paid provisioning or customer integration is implied.
