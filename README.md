# NEXUS AI Control

**Pending-review navigation follow-up, 7 December 2026:** [Review shortcuts](docs/PENDING_REVIEW_SHORTCUT.md) open Pending directly from the hero, attention card and bell; sidebar history stays complete. Source `5bf016f`:213 frontend checks/build and seven browser scenarios passed. Backend unchanged; local only, PostgreSQL/hosted CI pending.

**Unknown-outcome navigation follow-up, 7 December 2026:** [Attention shortcut](docs/UNKNOWN_OUTCOME_SHORTCUT.md) opens the full-history ledger with Outcome unknown selected. Source `4adb5ac`:211 frontend checks/build and seven browser scenarios passed. Backend unchanged; local only, PostgreSQL/hosted CI pending.

**Overview attention follow-up, 7 December 2026:** [Full-history unknown counts](docs/OVERVIEW_ATTENTION.md) include unresolved requests beyond the legacy100-record list and distinguish unavailable counts from zero. Source `5d901c3`:208 frontend checks/build and seven browser scenarios passed. Backend unchanged; local only, PostgreSQL/hosted CI pending.

**Overview follow-up, 7 December 2026:** [SQL overview aggregation](docs/OVERVIEW_AGGREGATION.md) replaces full-history Python loading with fixed-size aggregates and six recent records. Application source `97f2faa`:244 selected backend checks and six browser scenarios passed; same-fixture SQLite comparison/source-bound evidence included. Frontend unchanged; PostgreSQL and hosted CI remain pending. Local only.

**Reference lookup follow-up, 7 December 2026:** [Explicit request-reference lookup](docs/HISTORY_REFERENCE_LOOKUP.md) adds full/short ACT/APR filters while preserving broad text search, collision handling and server confirmation. Application source `f050b75`:233 selected backend checks,208 frontend checks/build and six browser scenarios passed. Updated disposable SQLite measurements and source-bound evidence are included; PostgreSQL and exact-tree hosted CI remain pending. Local only.

**A governed execution control plane: turn a proposed business action into an independently reviewed, permission-checked operation with recoverable evidence.**

AI agents can propose purchases or retrieve enterprise documents. The engineering problem is controlling what they may read and change, proving who approved the exact request, and handling a timeout when the business effect may already exist. NEXUS implements that boundary with a React/TypeScript console, FastAPI, durable SQL state, policy evaluation and a separately operated worker.

**Flagship workflow:** a synthetic USD 12,500 purchase for `SUP-DEMO-104`. An authenticated requester retrieves authorized procurement evidence, submits the purchase, an independent reviewer approves its fingerprint/policy/expiry, and the worker revalidates before dispatch. A lost response remains unknown until the original operation is reconciled. The tested recovery scenario produces one downstream synthetic purchase, without an automatic second write. This is not a general exactly-once guarantee.

[Walkthrough and connector contract](docs/FLAGSHIP_PURCHASE_WORKFLOW.md) · [Current evidence](docs/evidence/flagship-purchase-2026-12-07/README.md) · [Architecture](docs/ENTERPRISE_ARCHITECTURE.md) · [Production roadmap](docs/PRODUCTION_ROADMAP.md)

**Runtime UI review, 7 December2026:** [approval history](docs/APPROVAL_HISTORY.md) and [action history](docs/ACTION_HISTORY.md) now use bounded server pages, alongside the [work-focused overview and distinct evidence states](docs/WORKSPACE_CLARITY_2026_12_07.md). Runtime source7117bf6:200 selected backend tests,208 frontend tests/build and five browser scenarios passed. Exact source/scopes, screenshots and remaining PostgreSQL/hosted CI/security acceptance are in the dated records; no merge or deployment is implied.

[Query measurements and PostgreSQL handoff](docs/HISTORY_QUERY_EVALUATION.md) add10,000/25,000-row synthetic SQLite evidence and a disposable index experiment. Application indexes remain unchanged; PostgreSQL verification is unavailable under current Docker access. The new tool/history selection passed53 checks.

## Engineering contribution demonstrated

- Separate requesting, reviewing and operating authority; enforce organization/environment and document ACLs at the API.
- Bind approval to canonical arguments, policy version and expiry; recheck grants, requester, destination and approval at dispatch.
- Persist intent identity, worker claims, attempts, receipts and correlated audit events; preserve uncertainty instead of silently retrying a possible purchase.
- Validate a versioned Business v1 contract, including downstream deduplication and authoritative operation lookup.
- Test business effects and audit history alongside API responses, browser behavior, real loopback TLS failure and recovery.
- Retain reproducible source/image/tool evidence, explicit skips and unresolved security findings. Functional CI is not security acceptance.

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

The generated roadmap currently lists1 implemented workstream awaiting acceptance and17 partial workstreams. The18-area/216-function catalogue and `demo-preview` are design previews, not216 working services. The authenticated application, synthetic contract exercises, optional model controls and unimplemented external acceptance are distinct. [Documentation index](docs/README.md) · [Earlier demonstration history](docs/FLAGSHIP_DEMO_GUIDE.md).

**Local portfolio/pilot evidence, not complete production readiness.** Existing-account data/settings are preserved; no cloud deployment, paid provisioning or customer integration is implied.
