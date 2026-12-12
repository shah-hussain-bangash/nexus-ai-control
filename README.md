# NEXUS AI Control

**A governed execution control plane for one inspectable procurement workflow.** An authenticated requester submits a synthetic USD 12,500 purchase; an independent reviewer approves the workflow and exact request, then a worker rechecks current authority before dispatch. Lost or ambiguous acknowledgement stays uncertain until authoritative lookup verifies the original effect.

Assessed application **1d4543386d4da6818c2dd55799a99fab01c95cd4**, schema 12, console 0.16.2. [All eleven CI jobs passed](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48935705744) · [Source, images, native facts and gates](docs/RELEASE_EVIDENCE_MAP_2026_12_12_IMAGE_APPLICABILITY.md) · [Case study](docs/case-study/NEXUS_AI_CONTROL_CASE_STUDY.md) · [Draft PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120).

The latest engineering change collects evidence from the exact default image before CI cleanup removes it: installed package/source versions, bounded file hashes, startup-loaded libraries, SQLite features and probe context. Image/SBOM/source identities and owned cleanup are guarded. [Collected facts and limitations](https://github.com/shah-hussain-bangash/ai-security-governance/blob/d28f2a432c3aeedcb430fe8c536a8928fefe50b2/projects/nexus-ai-control/evidence/image-applicability-1d45433-2026-12-12/runtime-facts-review.json). These support independent security review; they do not accept vulnerabilities or establish production posture. Application runtime/Dockerfile/dependency definitions are unchanged from ce64528.

## One verified procurement workflow

Requester creation → supplier lookup → independent workflow review → purchase policy evaluation → independent exact-request business approval → queued natural worker execution → stored acknowledgement and audit. Four current local UI completions record one supplier and one purchase result, two mock calls, one purchase attempt and correlated audit. Two current rejection samples retain the supplier lookup and no purchase attempts/results; hosted CI covers all 8 rejection width/theme combinations. SQL is read-only observation of actual MockBusiness stores, not external customer purchases. No API fixture admission, forced clocks/polls or in-process worker calls in these default-UI cases.

![Completed five-checkpoint procurement](docs/evidence/image-applicability-1d45433-completion-captures-2026-12-12/complete-1440-dark-final.png)

![Clear rejected-action explanation](docs/evidence/image-applicability-1d45433-rejection-samples-captures-2026-12-12/reject_purchase-1440-dark-final.png)

[20 completion captures](docs/evidence/image-applicability-1d45433-completion-captures-2026-12-12/receipt.json) and [9 rejection samples](docs/evidence/image-applicability-1d45433-rejection-samples-captures-2026-12-12/receipt.json) share source/tree/assets; four selected visual reviews record viewport limits. Prior rejection, dispatch, receipt and uncertainty fixes remain covered. Browser 68 passes; local 6 UI cases overlap hosted fixtures and must not be added into unique-operation totals. [Walkthrough](docs/FLAGSHIP_PURCHASE_WORKFLOW.md).

Four additional local cases at unchanged assessed source `1d4543386d4da6818c2dd55799a99fab01c95cd4` now cover creation, workflow-review and exact-purchase business-review dialogs: 576 Tab/Shift+Tab observations, Escape/focus return and 56 selected Chromium AX role/name matches (16 required-state observations). Zero failures/errors/skips; read-only stored mock effects/audit pass. Existing production assets/dependencies reused; no new runtime, build, hosted CI or image scan. Actual screen-reader/full accessibility and native date/time visual-focus acceptance remain pending. [Acceptance scope and pending manual checks](docs/acceptance/PROCUREMENT_ACCESSIBILITY_ACCEPTANCE.md) · [Source/report binding](https://github.com/shah-hussain-bangash/ai-security-governance/blob/3950fb0183d96a454f85ef9c4d5ad8bfebd2d73c/projects/nexus-ai-control/evidence/procurement-keyboard-semantics-1d45433-2026-12-12/validation.json) · [20 additional capture hashes](docs/evidence/procurement-keyboard-semantics-1d45433-2026-12-12/receipt.json). These captures supplement the earlier 29 at the same source; suites and captures retain separate receipts. Both images remain HOLD.

Three additional local purchase-specific encrypted recovery cases pass at unchanged assessed source `1d4543386d4da6818c2dd55799a99fab01c95cd4`: approved queue continuation, restored-reviewer revocation blocking before dispatch, and GET-only reconciliation of a previously committed unknown outcome. Actual receiver arguments/receipt/rows and original audit continuity are asserted; wrong-key/no-overwrite checks pass. [Measured component times and explicit acceptance limits](docs/acceptance/PROCUREMENT_RECOVERY_ACCEPTANCE.md) · [Source-bound probe and reports](https://github.com/shah-hussain-bangash/ai-security-governance/blob/46c3017a495a35886a4b4c538b97b648c37f5758/projects/nexus-ai-control/evidence/procurement-encrypted-recovery-1d45433-2026-12-12/README.md). No new runtime/CI/image assessment or production RPO/RTO claim; both images remain HOLD.

**Adoption HOLD.** Fresh default 58 High/68 Medium/12 Low/55 Negligible; experimental 188 Medium/6 Low. Current facts do not suppress or accept findings. Independent security/native, bilingual/accessibility and authorized external/production acceptance remain open.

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

[Historical ce64528 fresh local setup](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5ef1909389b02c541eccab285a0818db7bacb962/projects/nexus-ai-control/evidence/rejection-explanation-ce64528-2026-12-11/fresh-local-setup.json) passed a new local source clone/venv, documented dependency installation, production build with 14 assets at that source (equal to the current build), schema 12 init and an in-process API governance smoke. Generated credentials/state and task dependencies/caches were removed. This is a local clone from Git objects, not a new GitHub download, OS-worker restart or backup/restore acceptance.

[Historical 45cd82f local setup verification](https://github.com/shah-hussain-bangash/ai-security-governance/blob/9d3e23c0bba86b81507851ab028b461a3389b082/projects/nexus-ai-control/evidence/dispatch-explanation-45cd82f-2026-12-11/fresh-local-setup.json) installed dependencies in a new task-owned clone/environment, built the UI, initialized schema 12 and passed an in-process governance smoke. Its fourteen build assets match that earlier 45cd82f capture build; those earlier installation measurements remain historical; the later ce64528 setup verification remains historical, and generated credentials and disposable state were removed after verification. This local source clone is separate from a fresh GitHub download and from OS-worker/recovery acceptance.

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

[Fresh source/image/dependency receipts and exact skips](https://github.com/shah-hussain-bangash/ai-security-governance/blob/d28f2a432c3aeedcb430fe8c536a8928fefe50b2/projects/nexus-ai-control/evidence/image-applicability-1d45433-2026-12-12/ci-completion.json) retain separate build/config/manifest identities, scanner/database dates and raw reports. The default exact-image report covers 21 package records, 274 selected file entries (250 resolved paths), 56 startup libraries and SQLite FTS5 enabled. libc6 selection is capped; nonroot/capability/NoNewPrivs observations describe the constrained CI profile, not deployment guarantees. Presence/features do not prove exploitability, absence of vulnerable functions or effective native build inputs.

Experimental GCC packages changed version in the rebuild; 18 old-version scan rows became 18 new-version rows, without a total reduction. [Official vendor comparison and three proposed discrepancy reviews](https://github.com/shah-hussain-bangash/ai-security-governance/blob/d28f2a432c3aeedcb430fe8c536a8928fefe50b2/projects/nexus-ai-control/evidence/image-applicability-1d45433-2026-12-12/experimental-gcc-discrepancy-proposal.json) remain unaccepted. Default vendor/source-version correlation and selected experimental wheel/archive byte bindings retain their own limits and original cryptographic dates. No default switch, suppression, waiver or finding closure.

The [roadmap](docs/PRODUCTION_ROADMAP.md) separates implementation from acceptance. The 18-area/216-function catalogue is design scope, not 216 delivered services. Earlier model/load/setup/keyboard/contrast records retain original sources/dates and measurement limits; no new model score, load SLO, full accessibility, real IdP/customer/managed-secret/cloud or production acceptance. Independent English–Arabic review stays pending as requested. Next decision is qualified independent security disposition and supported remediation. Both PRs remain drafts; no merge, primary upgrade or deployment. [Documentation index](docs/README.md).
