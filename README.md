# NEXUS AI Control

**A governed execution control plane for one inspectable procurement workflow.** An authenticated requester submits a synthetic USD 12,500 purchase; an independent reviewer approves the workflow and exact business request, then a worker rechecks current authority before dispatch. A lost or ambiguous acknowledgement stays uncertain until authoritative lookup verifies the original effect.

Assessed application **ce645280d3252b027fe0e067264292825175ac88**, schema 12, console 0.16.2. [All eleven CI jobs passed](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48790092919) · [Exact source, images, reports and gates](docs/RELEASE_EVIDENCE_MAP_2026_12_11_REJECTION_EXPLANATION.md) · [Case study](docs/case-study/NEXUS_AI_CONTROL_CASE_STUDY.md) · [Draft PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120).

The latest fix replaces the stale approval-threshold/retry notice after rejection. The UI now distinguishes reviewer rejection of a workflow from rejection of a business action, explains that the rejected action was not sent, preserves earlier completed steps, and requires a new review for a new request. [Before/final regression and stored audit/effects](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5ef1909389b02c541eccab285a0818db7bacb962/projects/nexus-ai-control/evidence/rejection-explanation-ce64528-2026-12-11/local-validation.json). Backend controls and prior uncertainty/dispatch/receipt fixes remain preserved.

## One verified workflow

Requester creation → supplier lookup → independent workflow checkpoint review → purchase policy evaluation → independent exact-request business approval → queued worker execution → stored acknowledgement and audit. Current local tests complete all five checkpoints through the production-built UI; worker and API are separate local processes. They record one supplier result and one purchase result, two mock calls and one purchase attempt. Rejection at either review boundary leaves the prior supplier lookup and no purchase result.

![Completed five-checkpoint supervised procurement run](docs/evidence/rejection-explanation-ce64528-completion-captures-2026-12-11/complete-1440-dark-final.png)

![Clear rejected-business-action explanation](docs/evidence/rejection-explanation-ce64528-captures-2026-12-11/reject_purchase-390-light-final.png)

[36 rejection](docs/evidence/rejection-explanation-ce64528-captures-2026-12-11/receipt.json) and [20 completion](docs/evidence/rejection-explanation-ce64528-completion-captures-2026-12-11/receipt.json) captures have source/tree/production-asset receipts and five selected visual reviews with viewport limits. Eight local rejection cases and four local completion cases pass; the 8 rejection cases also pass within the 68-case hosted browser report. These overlap and are not unique-operation totals. Read-only SQL checks actual MockBusiness calls/results and audit, not an external customer purchase table. No direct API fixture admission, forced clocks/polls or worker-function calls in these default-UI cases. [Detailed walkthrough](docs/FLAGSHIP_PURCHASE_WORKFLOW.md).

**Adoption HOLD.** Fresh default image: 58 High/68 Medium/12 Low/55 Negligible. Experimental: 188 Medium/6 Low. Independent security/native review and supported remediation remain open; CI and synthetic evidence are not production acceptance.

## Architecture and trade-offs

```mermaid
flowchart LR
  U[Authenticated requester] --> R[ACL-filtered document retrieval]
  U --> P[Typed intent, grant and policy]
  P --> A[Independent exact-request approval]
  A --> D[(Durable SQL action and audit)]
  D --> W[Worker claim and current-authority checks]
  W --> B[Fixed Business v1 adapter]
  B --> S[Synthetic receiver or approved sandbox]
  S --> V[Strict receipt and effect verification]
  V --> D
  B --> X[Unknown outcome: no automatic write replay]
  X --> L[Authoritative original-operation lookup]
  L --> V
```

React/TypeScript presents the requester, reviewer and operator journeys. FastAPI enforces organization/environment/document access and records intent in SQL. The action row is a small durable outbox; a separate worker claims work and fences stale completion. This keeps a bounded local system inspectable without introducing a broker, and does not establish multi-host capacity or independent worker heartbeat monitoring.

The default local workspace uses SQLite, reference policy and the built-in synthetic connector. PostgreSQL, OPA and a fixed HTTPS Business v1 adapter have separate implemented/tested boundaries. Receiver-side deduplication and authoritative lookup are obligations of that remote contract; SQL state alone cannot make an arbitrary external effect exactly once. Retrieved text supports the requester but is not automatically included in the approval hash. [Architecture and trust boundaries](docs/ENTERPRISE_ARCHITECTURE.md) · [Incident runbook](docs/operations/governed-execution-incident-runbook.md).

## Run in a fresh local workspace

Use a new directory with Git, Python 3.14 and Node 22 or 24 installed on Windows. Hosted CI also covers Python 3.12. This draft stack is unmerged; main is separate. Setup creates a new schema 12 synthetic workspace.

```powershell
git clone https://github.com/shah-hussain-bangash/nexus-ai-control.git nexus-procurement-demo
cd nexus-procurement-demo
git checkout --detach ce645280d3252b027fe0e067264292825175ac88
py -3.14 -m venv .venv
npm.cmd run setup
npm.cmd start
```

Use the loopback URL and generated password printed by setup. `owner@nexus.local`, `reviewer@nexus.local` and `auditor@nexus.local` are separate local demo accounts; keep credentials private. Setup writes the new checkout's `backend/.env` and local data. Keep the launcher terminal open; Ctrl+C stops its owned API/worker. Use **Agent execution → Start durable run → Supervised procurement → Procurement Atlas → SUP-DEMO-104**, enter USD 12,500.00 and a synthetic purpose, then create the run. In a separate reviewer browser session, approve the workflow checkpoint and then the exact purchase under Human approvals. No paid key or live model/customer adapter is needed. [Windows setup, ports and lifecycle](CURSOR_QUICKSTART.md). Do not run demonstration setup over an existing-account installation.

[Current ce64528 fresh local setup](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5ef1909389b02c541eccab285a0818db7bacb962/projects/nexus-ai-control/evidence/rejection-explanation-ce64528-2026-12-11/fresh-local-setup.json) passed a new local source clone/venv, documented dependency installation, production build with 14 byte-identical current assets, schema 12 init and an in-process API governance smoke. Generated credentials/state and task dependencies/caches were removed. This is a local clone from Git objects, not a new GitHub download, OS-worker restart or backup/restore acceptance.

[Historical 45cd82f local setup verification](https://github.com/shah-hussain-bangash/ai-security-governance/blob/9d3e23c0bba86b81507851ab028b461a3389b082/projects/nexus-ai-control/evidence/dispatch-explanation-45cd82f-2026-12-11/fresh-local-setup.json) installed dependencies in a new task-owned clone/environment, built the UI, initialized schema 12 and passed an in-process governance smoke. Its fourteen build assets match that earlier 45cd82f capture build; those earlier installation measurements remain historical; current setup verification is linked separately, and generated credentials and disposable state were removed after verification. This local source clone is separate from a fresh GitHub download and from OS-worker/recovery acceptance.

## Reproduce the governance and failure checks

After fresh setup, from the repository root:

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt
Set-Location backend
..\.venv\Scripts\python.exe -m pytest tests/test_flagship_purchase_workflow.py tests/test_business_reference.py tests/test_business_connector.py tests/test_business_sandbox.py tests/test_approval_dispatch_membership.py tests/test_execution_completion_fence.py tests/test_execution_operational_evidence.py tests/test_control_plane.py -q
```

Leave `NEXUS_TEST_DATABASE_URL` unset for disposable SQLite fixtures. PostgreSQL tests require explicit disposable-schema authorization. [Browser reproduction and separate loopback TLS scope](docs/FLAGSHIP_PURCHASE_WORKFLOW.md#reproducible-tests). The source-specific CI receipt retains full passes and exact skips; overlapping suites must not be summed into unique business operations.

| Evidence | Observed scope | Limit |
| --- | --- | --- |
| API/receiver | Authenticated roles, eleven dispatch rechecks, persisted receiver effects and audit, duplicate/conflicting keys, lost/ambiguous receipt recovery | In-process synthetic reference; not customer integration |
| HTTPS/browser/process | Separate loopback TLS loss-after-commit; production-built browser and controlled worker replacement; native Windows shutdown | Separate fixtures; not one external end-to-end run or abrupt-crash acceptance |
| PostgreSQL recovery | Fresh fixture restore and expected transactional SQL-conflict rollback plus safety cases | Small disposable PostgreSQL 16 state, not customer cutover/RTO/RPO |
| Local workload — historical 76255f2, not rerun | 32/four workers: 1.456 s, p95 822.523 ms; 64/eight: 3.459 s, p95 1945.204 ms | Single-run, in-process/mock, below approval threshold; host not isolated; not safe capacity |
| Document-backed AI | Six historical actual local-model English–Arabic outputs with frozen source/prompt/response/citation traces, separate canned fixture | Assessed at b676f65, not rerun here; references and quality judgments remain unreviewed |
| External sandbox / production | [Acceptance plan](docs/acceptance/EXTERNAL_SANDBOX_VERIFICATION.md) and [staging record](docs/acceptance/STAGING_ACCEPTANCE_RECORD.md) | Pending approved environment, access and authoritative downstream evidence |

## Release evidence and open decisions

**Vendor observations refreshed — 12 December 2026:** [17 official pages and all 58 assessed default High matches](https://github.com/shah-hussain-bangash/ai-security-governance/blob/45d441ad7a73f141186a35f37aae63159ec387bd/projects/nexus-ai-control/evidence/vendor-refresh-ce64528-2026-12-12/README.md) remain bound to unchanged runtime `ce645280d3252b027fe0e067264292825175ac88` and its 11 December image/scan/SBOM. Matching version strings remain listed vulnerable; no fixed target-Trixie row is reported. Relevant rows/policy are unchanged; 3 raw page hashes changed. This is not a new scan/database/runtime test, configured APT query or independent applicability/risk acceptance. Six current exact-image lookups returned No such image; local filesystem/native reachability checks remain unverified. Both image paths HOLD.

[Fresh image/dependency/source receipts, raw SBOMs/scans and exact skips](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5ef1909389b02c541eccab285a0818db7bacb962/projects/nexus-ai-control/evidence/rejection-explanation-ce64528-2026-12-11/ci-completion.json) distinguish build/config/manifest identifiers and retain scanner/database versions and dates. [Raw comparison](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5ef1909389b02c541eccab285a0818db7bacb962/projects/nexus-ai-control/evidence/rejection-explanation-ce64528-2026-12-11/scan-delta.json) has no added/removed/changed findings versus 7649459, with fresh scans for both images. [Current vendor binding](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5ef1909389b02c541eccab285a0818db7bacb962/projects/nexus-ai-control/evidence/rejection-explanation-ce64528-2026-12-11/vendor-row-binding.json) preserves the dated matrix's retrieval/source/applicability limits; no new vendor/APT query or accepted disposition. [Native/payload bindings](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5ef1909389b02c541eccab285a0818db7bacb962/projects/nexus-ai-control/evidence/rejection-explanation-ce64528-2026-12-11/immutable-artifact-rebinding.json) preserve earlier cryptographic dates and do not establish full compiler/header/source-to-binary provenance. Exact-image local filesystem checks remain skipped after six No-such-image lookups. No project suppression, waiver or finding closure.

Independent English–Arabic reference/answer review stays pending as requested. Six historical actual-model outputs at b676f65 remain distinct from fixture tests and ungraded; no new model/quality result is claimed. [Eight overlapping notice-text contrast checks](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5ef1909389b02c541eccab285a0818db7bacb962/projects/nexus-ai-control/evidence/rejection-explanation-ce64528-2026-12-11/rejection-contrast-validation.json) measure a minimum 7.191:1 in light and 12.047:1 in dark; one probe-only regex-escape warning is retained. This is not full contrast/focus acceptance. Actual screen-reader/device/RTL, native date focus and full keyboard/contrast acceptance remain pending. Historical installation/recovery/load records keep their original sources, dates and measured limits; external real IdP/customer/managed-secret/cloud/production acceptance requires authorized access.

The [roadmap](docs/PRODUCTION_ROADMAP.md) separates implementation from acceptance. The 18-area/216-function design catalogue and preview are design scope, not 216 delivered services. This portfolio demonstrates inspectable decisions and bounded synthetic outcomes, without customer adoption, savings, certification or production-readiness claims. Next release decision: independent security disposition/remediation. Both PRs remain drafts; no merge, primary upgrade or deployment. [Documentation index](docs/README.md).
