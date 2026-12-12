# NEXUS AI Control

**A governed execution control plane for an inspectable procurement workflow.** An authenticated requester submits a synthetic USD 12,500 purchase. Independent workflow and exact-request business approvals lead to queued execution, current-authority checks, acknowledgement and audit. An uncertain purchase waits for authoritative reconciliation.

Assessed application **1d4543386d4da6818c2dd55799a99fab01c95cd4**, schema 12, console 0.16.2. [All eleven CI jobs passed](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48935705744) · [Source/image/dependency evidence](docs/RELEASE_EVIDENCE_MAP_2026_12_12_IMAGE_APPLICABILITY.md) · [Case study](docs/case-study/NEXUS_AI_CONTROL_CASE_STUDY.md) · [Draft PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120).

## One procurement workflow

Requester → supplier lookup → independent workflow review → purchase policy evaluation → independent exact-request approval → queued worker → verified acknowledgement and audit. The worker rechecks current reviewer/requester authority, fingerprint, policy, permission/tool version, destination and expiry. Earlier completed steps remain recorded when later work is rejected or cancelled.

![Completed five-checkpoint procurement](docs/evidence/image-applicability-1d45433-completion-captures-2026-12-12/complete-1440-dark-final.png)

A separate document workflow answers from authorized excerpts and withholds saved answers after source deletion. Its current six actual English–Arabic outputs are retained for independent review. Model text does not approve purchases or automatically become part of the approval fingerprint. [AI replay and ungraded outputs](docs/acceptance/AI_REPLAY_ACCEPTANCE_2026_12_12.md).

**Adoption HOLD.** Default image: 58 High/68 Medium/12 Low/55 Negligible. Experimental image: 188 Medium/6 Low. No image switch, suppression or accepted risk. Qualified security/native, independent bilingual, full accessibility and authorized external/production acceptance remain open.

## Verified evidence and its limits

| Area | Observed | Boundary |
| --- | --- | --- |
| [Procurement UI](docs/FLAGSHIP_PURCHASE_WORKFLOW.md) | Four current default completions and two rejection samples; stored mock effects/audit asserted; 68 hosted browser cases include all eight default rejection variants | Separate fixtures overlap; local synthetic receiver/storage, not customer purchases |
| [Keyboard and browser semantics](docs/acceptance/PROCUREMENT_ACCESSIBILITY_ACCEPTANCE.md) | Four cases, all three dialogs, 576 Tab observations and 56 selected AX role/name matches; 20 additional captures | Actual screen reader, full focus/contrast/device/RTL acceptance pending |
| [Encrypted purchase recovery](docs/acceptance/PROCUREMENT_RECOVERY_ACCEPTANCE.md) | Three cases: queued continuation, revoked reviewer blocks, committed-unknown restores with GET-only reconciliation; actual receiver rows/audit preserved | In-process API/synchronous worker, no deployed cutover/RPO/RTO |
| [Approved-action bursts](docs/acceptance/APPROVED_PURCHASE_BURST_2026_12_12.md) | Two cases: 8 independently approved purchases/2 worker threads and 16/4; exact receiver rows/audit and one GET reconciliation per lost response | Local component observations; one unknown at end of worker phase; no representative capacity/SLO claim |
| [Document-backed AI](docs/acceptance/AI_REPLAY_ACCEPTANCE_2026_12_12.md) | Six actual local-model outputs/36 pipeline controls; separate fixture 35; original query/source/citation/provider/API traces | Grounding, citation correctness, refusal and language judgments remain ungraded |
| [Images and native facts](docs/RELEASE_EVIDENCE_MAP_2026_12_12_IMAGE_APPLICABILITY.md) | Fresh source 1d45433 scans; bounded default-image package/file/startup facts; three experimental vendor discrepancy proposals | Both images HOLD; presence/byte matches do not establish exploitability or complete native build provenance |

The first [29 current workflow captures](docs/evidence/image-applicability-1d45433-completion-captures-2026-12-12/receipt.json) comprise 20 completions plus [nine rejection samples](docs/evidence/image-applicability-1d45433-rejection-samples-captures-2026-12-12/receipt.json); [20 keyboard captures](docs/evidence/procurement-keyboard-semantics-1d45433-2026-12-12/receipt.json) have a separate receipt. Only specifically recorded selected visual reviews are claimed. CI suites and local cases must not be summed into unique operations.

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
git checkout --detach 1d4543386d4da6818c2dd55799a99fab01c95cd4
py -3.14 -m venv .venv
npm.cmd run setup
npm.cmd start
```

Use the loopback URL and generated password printed by setup. `owner@nexus.local`, `reviewer@nexus.local` and `auditor@nexus.local` are separate local demo accounts; keep credentials private. Setup writes the new checkout's `backend/.env` and local data. Keep the launcher terminal open; Ctrl+C stops its owned API/worker. Use **Agent execution → Start durable run → Supervised procurement → Procurement Atlas → SUP-DEMO-104**, enter USD 12,500.00 and a synthetic purpose, then create the run. In a separate reviewer browser session, approve the workflow checkpoint and then the exact purchase under Human approvals. No paid key or live model/customer adapter is needed. [Windows setup, ports and lifecycle](CURSOR_QUICKSTART.md). Do not run demonstration setup over an existing-account installation.

The earlier ce64528 [fresh local setup](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5ef1909389b02c541eccab285a0818db7bacb962/projects/nexus-ai-control/evidence/rejection-explanation-ce64528-2026-12-11/fresh-local-setup.json) remains historical. Current runtime/setup definitions are unchanged and 14 current build assets match; a new current-source install or GitHub download is not claimed.

## Reproduce the governance and failure checks

After fresh setup, from the repository root:

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt
Set-Location backend
..\.venv\Scripts\python.exe -m pytest tests/test_flagship_purchase_workflow.py tests/test_business_reference.py tests/test_business_connector.py tests/test_business_sandbox.py tests/test_approval_dispatch_membership.py tests/test_execution_completion_fence.py tests/test_execution_operational_evidence.py tests/test_control_plane.py -q
```

Leave `NEXUS_TEST_DATABASE_URL` unset for disposable SQLite fixtures. PostgreSQL tests require explicit disposable-schema authorization. [Browser reproduction and separate loopback TLS scope](docs/FLAGSHIP_PURCHASE_WORKFLOW.md#reproducible-tests). The source-specific CI receipt retains full passes and exact skips; overlapping suites must not be summed into unique business operations.

## Release decisions

The current actual model run reports 1063 prompt/142 generated tokens; provider HTTP/body mean 1.061853s/max 5.336891s and in-process inference API mean 1.166220s/max 5.520210s. These are six sequential local observations with different timer boundaries, not representative latency, provider billing or quality scores. One Arabic-requested answer contains the Latin word excerpts. All independent reference/answer labels remain pending. [Measurement and review scope](https://github.com/shah-hussain-bangash/ai-security-governance/blob/ebb47d47df0894c33c04312de003ee5b5282a086/projects/nexus-ai-control/evidence/answer-trace-1d45433-2026-12-12/measurement-summary.json).

Receiver idempotency and authoritative status lookup are external contract obligations. The evidence does not claim universal exactly-once execution, arbitrary older-snapshot safety or production recovery. Earlier load/setup/contrast/OS-restart records retain their own dates, sources and limits. No new CI/image scan or product change accompanied the current AI replay.

The [roadmap](docs/PRODUCTION_ROADMAP.md) separates implementation from acceptance. The 216-function design catalogue is not 216 delivered services. Review source-bound security findings and supported remediation before image adoption; obtain qualified independent AI/accessibility review and authorized customer/real IdP/managed-secret/cloud acceptance before a pilot. Both PRs remain drafts. Testing stays archived; its NEXUS-only proposal is in application docs. No merge, primary schema upgrade or deployment. [Documentation index](docs/README.md).
