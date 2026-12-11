# NEXUS AI Control

**Controlled worker replacement — same runtime 7649459:** [Four additional local UI cases](https://github.com/shah-hussain-bangash/ai-security-governance/blob/139ee44b86b705680faa6397ded147267813aee0/projects/nexus-ai-control/evidence/default-worker-replacement-7649459-2026-12-11/README.md) pass: after supplier lookup and independent approval, the purchase stays queued with zero attempts while the worker is stopped; a distinct replacement completes all five checkpoints with one purchase attempt/result and correlated audit. These cover replacement before dispatch, not an in-flight crash or uncertain-effect recovery. Twenty-four captures and three selected visual reviews retain viewport limits. Existing 60 hosted browser cases and image assessments are unchanged; both image holds and independent gates remain open.

**Additional default-UI verification — unchanged runtime 7649459:** [Eight local cases](https://github.com/shah-hussain-bangash/ai-security-governance/blob/9d6eb92a7f0eaa5f23c401cf3e83e1e4e6a4cb59/projects/nexus-ai-control/evidence/default-supervised-7649459-ui-2026-12-11/README.md) now cover form creation, supplier lookup, separate workflow/business approvals, natural execution by the OS worker, and cancellation while purchase approval is pending. Completion records one supplier result and one purchase; cancellation records the supplier lookup and no purchase. These supplement the existing 60-case hosted report; no new runtime, CI or image assessment. Initial selector timeouts and the corrected semantic probe are retained. Independent/external acceptance and both image holds remain open.

**A governed execution control plane for one inspectable procurement workflow.** An authenticated requester submits a synthetic USD 12,500 purchase, an independent reviewer approves the exact request, and a worker rechecks authority before dispatch. If the receiver commits but the response is lost or ambiguous, the operation stays uncertain until authoritative lookup verifies the original effect.

Assessed application **`76494590b6fcb68de83003d1f895b21a9e9e1c8a`**, schema 12, console 0.16.2. [All eleven CI jobs passed](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48773652230) · [Exact revisions, images, reports and open gates](docs/RELEASE_EVIDENCE_MAP_2026_12_11_DURABLE_CANCELLATION.md) · [Case study](docs/case-study/NEXUS_AI_CONTROL_CASE_STUDY.md) · [Draft PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120).

The latest fix keeps durable-run uncertainty guidance readable: a light-theme override produced 1.975:1 contrast; a scoped rule now measures 12.286:1 in both tested themes and widths. Twelve new cases cover queued, pending-approval and uncertain purchase cancellation at 390/1440px. Cancelling future work preserves a committed purchase; authoritative reconciliation verifies that original operation without another call. [Reproducer, before/final reports and exact scope](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5d12c0a9a7cdd538f514919053a0359c89f62710/projects/nexus-ai-control/evidence/durable-cancellation-7649459-2026-12-11/local-validation.json). Prior dispatch-explanation, supplier-layout and strict-receipt fixes remain preserved.

**Adoption HOLD.** The rebuilt default image has 58 High findings; the experimental image has 188 Medium / 6 Low. Independent security/native review and supported remediation, qualified English–Arabic/accessibility review, and authorized external acceptance remain pending. CI and synthetic evidence are not production acceptance.

## One business outcome

1. An authorized requester retrieves the procurement document and submits a typed purchase for `SUP-DEMO-104`, USD `12500.00`, with a clearly synthetic purpose.
2. Policy requires independent review. The requester cannot self-approve; the reviewer inspects the canonical fingerprint, policy version and expiry in a separate session.
3. A durable SQL action queues execution. The worker checks current requester/reviewer eligibility, environment, grant, agent generation, registered tool status/version, payload, policy, destination and approval expiry at its persisted dispatch cutoff.
4. The Business v1 adapter verifies operation/tenant/organization and the original requested effect. A timeout or ambiguous receipt remains unknown; authoritative lookup may reconcile it without another automatic purchase request.
5. The ledger correlates approval, dispatch, receipt and recovery audit events. Tests inspect the receiver's stored effects as well as API responses.

Rejection, changed payload/policy/tool registration, revoked access/grants and expired approval block dispatch in the covered cases. Production-built UI cases cover durable-run cancellation, including preserving an already committed purchase; console-purchase cancellation remains outside that scope. Stale/competing claims retain distinct timing boundaries. No universal exactly-once execution is claimed. Revocation after the dispatch cutoff cannot undo an already sent effect. [Walkthrough and contract](docs/FLAGSHIP_PURCHASE_WORKFLOW.md) · [Current assertion map](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5d12c0a9a7cdd538f514919053a0359c89f62710/projects/nexus-ai-control/evidence/durable-cancellation-7649459-2026-12-11/procurement-workflow-ci-map.json).

![Default supervised procurement form](docs/evidence/default-supervised-7649459-ui-captures-2026-12-11/complete-390-light-create.png)

![Independent workflow review](docs/evidence/default-supervised-7649459-ui-captures-2026-12-11/complete-1440-dark-workflow-review.png)

These additional images show the default supervised workflow on unchanged source 7649459. [Receipt and 36 sanitized captures](docs/evidence/default-supervised-7649459-ui-captures-2026-12-11/receipt.json): eight local cases passed at 390/1440px in both themes, with four selected visual reviews. The requester creates the five-step run through the form, a separate account reviews its workflow and purchase, and the separate worker advances naturally. Read-only SQL confirms stored mock results/audit; the probe makes no API fixture admission, direct worker calls or forced clock/poll writes. The earlier 28 cancellation captures retain their separate API-admitted uncertain-case scope. Actual screen-reader/device/RTL and external receiver acceptance remain pending.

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
git checkout --detach 76494590b6fcb68de83003d1f895b21a9e9e1c8a
py -3.14 -m venv .venv
npm.cmd run setup
npm.cmd start
```

Use the loopback URL and generated password printed by setup. `owner@nexus.local`, `reviewer@nexus.local` and `auditor@nexus.local` are separate local demo accounts; keep credentials private. Setup writes the new checkout's `backend/.env` and local data. Keep the launcher terminal open; Ctrl+C stops its owned API/worker. Use the console's **Run governed action → Procurement Atlas → Purchase requests**, then review in a separate browser session. No paid key or live model/customer adapter is needed. [Windows setup, ports and lifecycle](CURSOR_QUICKSTART.md). Do not run demonstration setup over an existing-account installation.

[Historical 45cd82f local setup verification](https://github.com/shah-hussain-bangash/ai-security-governance/blob/9d3e23c0bba86b81507851ab028b461a3389b082/projects/nexus-ai-control/evidence/dispatch-explanation-45cd82f-2026-12-11/fresh-local-setup.json) installed dependencies in a new task-owned clone/environment, built the UI, initialized schema 12 and passed an in-process governance smoke. Its fourteen build assets match that earlier 45cd82f capture build; installation was not rerun for this CSS-only runtime change, and generated credentials and disposable state were removed after verification. This local source clone is separate from a fresh GitHub download and from OS-worker/recovery acceptance.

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

[Fresh image receipts, SBOMs and raw scans](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5d12c0a9a7cdd538f514919053a0359c89f62710/projects/nexus-ai-control/evidence/durable-cancellation-7649459-2026-12-11/ci-completion.json) record distinct build/config/manifest/repository identifiers, Syft/Grype versions and the 11 December scanner database. Passing the Critical-only gate does not accept High or Medium findings. The raw [scan delta](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5d12c0a9a7cdd538f514919053a0359c89f62710/projects/nexus-ai-control/evidence/durable-cancellation-7649459-2026-12-11/scan-delta.json) has no added, removed or changed matched records relative to 45cd82f; both raw scans were freshly produced. No project suppression, waiver or finding closure occurred. [Explicit current vendor-row binding](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5d12c0a9a7cdd538f514919053a0359c89f62710/projects/nexus-ai-control/evidence/durable-cancellation-7649459-2026-12-11/vendor-row-binding.json) retains the earlier matrix's retrieval dates and source; no new vendor/APT query or applicability acceptance. [Current triage](docs/acceptance/IMAGE_VULNERABILITY_TRIAGE.md).

The experimental image's 66 selected native RECORD comparisons and 39 encrypted synthetic recovery checks are fresh measurements. [Explicit byte-identity correlations](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5d12c0a9a7cdd538f514919053a0359c89f62710/projects/nexus-ai-control/evidence/durable-cancellation-7649459-2026-12-11/immutable-artifact-rebinding.json) link 66 files to prior wheel bytes (50 to earlier expected-publisher verification; 16 index-only) and eight catalog payloads to four earlier signed archives. Prior verification dates/trust limits remain; signatures were not reverified online and no old scan is transferred. Exact compiler/header/build provenance and independent applicability remain pending. [Historical six-case actual-model trace](https://github.com/shah-hussain-bangash/ai-security-governance/blob/133598f22d282058e478d4f81e0a9be163bf5816/projects/nexus-ai-control/evidence/answer-trace-b676f65-2026-12-11/README.md) remains ungraded; qualified English–Arabic review stays pending as requested.

The [roadmap](docs/PRODUCTION_ROADMAP.md) distinguishes implementation from acceptance. The 18-area/216-function catalogue and demo preview are design scope, not 216 delivered services. This project demonstrates inspectable engineering decisions and bounded synthetic outcomes, without claims of customer adoption, savings, certification or production readiness. [Documentation index](docs/README.md).
