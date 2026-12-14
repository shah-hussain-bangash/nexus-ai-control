# NEXUS AI Control

**A governed execution control plane for one inspectable procurement workflow.** An authenticated requester submits a synthetic USD 12,500 purchase. Independent approvals lead to queued execution, current-authority checks, receiver acknowledgement and audit. An uncertain purchase waits for authoritative reconciliation.

Assessed product source **e15a012bf47a52e615ccb10ca7828acea7be7f2e**, schema 12 / console 0.16.2. [Eleven successful CI jobs](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/49219699893) · [Exact source, dependencies, images and skips](docs/RELEASE_EVIDENCE_MAP_2026_12_14_RUNTIME_CLOSE.md) · [Case study](docs/case-study/NEXUS_AI_CONTROL_CASE_STUDY.md) · [Draft PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120).

![Current synthetic procurement completion](docs/evidence/runtime-close-e15a012-captures-2026-12-14/keyboard-route-1440-dark-final.png)

## One complete workflow

Requester → supplier lookup → independent workflow review → purchase policy evaluation → independent exact-request approval → queued worker → verified acknowledgement and audit. Dispatch rechecks current requester/reviewer eligibility, request fingerprint, policy, permission/tool version, destination and expiry. Earlier completed steps remain recorded if later work is rejected or cancelled.

A small durable SQL outbox keeps intent, approval, execution claims and audit inspectable. A separate worker claims queued work and fences stale completion. Strict receipt parsing distinguishes a verified effect from an uncertain response. Receiver-side deduplication and authoritative original-operation lookup are obligations of the remote contract; SQL state cannot make arbitrary external purchases universally exactly once.

React/TypeScript exposes requester, reviewer and operator states; FastAPI enforces organization/environment/document access. SQLite is the local default. PostgreSQL, OPA and a fixed HTTPS Business v1 adapter have separate tested boundaries. The broker-free outbox reduces local operational complexity without proving multi-host capacity or independent process supervision. [Architecture](docs/ENTERPRISE_ARCHITECTURE.md) · [Incident runbook](docs/operations/governed-execution-incident-runbook.md).

```mermaid
flowchart LR
  U[Authenticated requester] --> S[Supplier lookup]
  S --> W[Independent workflow review]
  W --> P[Purchase policy]
  P --> A[Independent exact-request approval]
  A --> Q[(Durable queue and audit)]
  Q --> E[Worker claim and authority recheck]
  E --> R[Receiver acknowledgement]
  R --> Q
  E --> X[Uncertain effect: authoritative lookup]
  X --> R
```

## Verified evidence and limits

| Area | Observed at this source | Boundary |
| --- | --- | --- |
| Hosted checks | 11 successful jobs; 82 browser cases, including two new close-icon checks | Exact suite counts/skips and source guards are in the release map; suites overlap |
| Production-built local UI | Four completed procurement routes and six rejection/cancellation routes; separate reviewer, exact payload, stored results and audit | Synthetic MockBusiness, not an independent customer ERP; pre-dispatch cancellation cannot undo uncertain effects |
| Native controls and contrast | Four Home/Arrow light/dark cases and two light-theme close-icon cases pass | Contrast measures icon stroke in initial/hover/focused states at 320/1440; dark gradients, focus-ring contrast and full accessibility remain pending |
| [Recovery](docs/acceptance/PROCUREMENT_RECOVERY_ACCEPTANCE.md) | Three current-source encrypted-copy cases pass: approved queue, restored reviewer revocation and GET-only committed-unknown recovery; hosted receiver/PostgreSQL/image checks retain separate scopes | No universal exactly-once, arbitrary older-snapshot safety or production RPO/RTO |
| Document-backed AI | Earlier 1d45433: six actual English–Arabic model outputs with source/citation traces; authorized retrieval and abstention controls | No new model run here; independent reference/answer review remains pending, with no invented quality score |

[Six current-source screenshots and asset receipt](docs/evidence/runtime-close-e15a012-captures-2026-12-14/receipt.json) cover two close-icon views and four final procurement views, all individually inspected. Narrow footer/lower checkpoints and desktop topbar/run-card edges are outside selected frames. The queued notice records earlier admission; current run status is succeeded. Stored-effect proof comes from assertions, not a screenshot of every checkpoint. Earlier cf1 screenshots and review notes remain historical.

The close icon inherited a pale dark-theme colour on a white dialog: measured 1.27:1 in initial/focused states. Scoped light foreground/hover styles now measure 10.86:1 initial/focused and 9.72:1 hover. The earlier agent default fix also remains: deliberate Home/empty selections stay empty instead of being silently defaulted again. Sixteen final local cases pass with zero failures/errors/skips; failed preparation/baseline/intermediate runs are retained separately. Production build and 219 frontend tests pass; the existing >500kB chunk warning remains. [Measurements and acceptance boundaries](docs/RELEASE_EVIDENCE_MAP_2026_12_14_RUNTIME_CLOSE.md).

[Four controlled worker-replacement UI cases](docs/acceptance/WORKER_REPLACEMENT_2026_12_14.md) also pass at this source: an approved purchase stays queued with zero attempts while the fixture-owned worker is stopped; a distinct replacement then completes all five checkpoints with one purchase attempt and matching stored results/audit. This pre-dispatch replacement is separate from encrypted-copy/unknown-effect recovery and full launcher/service restart. These cases overlap earlier/hosted tests and are not unique-operation or production-acceptance totals.

[Two native Windows shutdown cases](docs/acceptance/NATIVE_WINDOWS_SHUTDOWN_2026_12_14.md) pass after a verified supplier read: Ctrl+C stops the new owned launcher/API/worker console family in normal and inherited-ignore cases, with no held survivors and a closed loopback port. Stub frontend, controlled private console and existing dependencies; this is separate from purchase UI, full service restart, in-flight recovery and production acceptance.

[Two worker-exit supervisor checks](docs/acceptance/WORKER_EXIT_SUPERVISION_2026_12_14.md) pass: injected worker exit 0/23 after a verified supplier read makes the real local launcher stop its API, emit a diagnostic and exit 1, with no held survivors and no repeated supplier call. This coupled launcher differs from the earlier UI fixture, which starts API and worker independently and leaves review/queue UI available while its worker is paused. Stub-frontend fault observations do not establish in-flight recovery, instantaneous admission fencing or production supervision.

[Two same-state local service restart cases](docs/acceptance/SAME_STATE_SERVICE_RESTART_2026_12_14.md) pass at e15a012: a completed purchase keeps its result and audit IDs without redispatch; a pending approval retains its identity/hash/audit and still requires an independent reviewer. Both end verified with one attempt and one stored MockBusiness call. Four owned launcher lifetimes exit 130 with closed ports and no held survivors. Stub frontend and API purchase, existing test dependencies; no in-flight/uncertain external purchase, backup restore, production cutover or SLO acceptance. No new product/CI/image/model changes; both image holds and independent review gates remain.

[Current-source bounded purchase bursts](docs/acceptance/APPROVED_PURCHASE_BURST_2026_12_14.md) verify 24 independently approved synthetic receiver purchases, including GET-only reconciliation after one committed lost response per batch. Local component timings and operator uncertainty signals are recorded; they do not establish production capacity or an SLO.

## Fresh images remain on hold

Default: **58 High / 14 Low / 68 Medium / 55 Negligible**. Experimental: **6 Low / 187 Medium**. Both were rebuilt and scanned for this source with their own digests, scanner/database versions and dates. No older scan is transferred as proof. Both image paths remain **HOLD**, with no suppression, accepted VEX/risk or finding closure. Qualified supported remediation and native applicability/build-provenance review remain pending. Earlier vendor, SQLite host-path and publisher evidence keeps its original source/date/trust limits. [Current scan evidence](docs/RELEASE_EVIDENCE_MAP_2026_12_14_RUNTIME_CLOSE.md).

## Run in a fresh local workspace

Use a new directory with Git, Python 3.14 and Node 22 or 24 on Windows. Hosted CI also covers Python 3.12. This unmerged draft creates a new schema 12 synthetic workspace; keep it separate from an existing-account installation.

```powershell
git clone https://github.com/shah-hussain-bangash/nexus-ai-control.git nexus-procurement-demo
cd nexus-procurement-demo
git checkout --detach e15a012bf47a52e615ccb10ca7828acea7be7f2e
py -3.14 -m venv .venv
npm.cmd run setup
npm.cmd start
```

Use the loopback URL and generated password printed by setup. Local requester/reviewer/auditor accounts are separate demo identities; keep credentials private. Setup writes this checkout's backend/.env and local data. Keep the launcher terminal open; Ctrl+C stops its owned API/worker. Use **Agent execution → Start durable run → Supervised procurement → Procurement Atlas → SUP-DEMO-104**, USD 12,500.00 and a synthetic purpose. In a separate reviewer session approve the workflow checkpoint, then the exact purchase under Human approvals. No paid model key or customer adapter is needed. [Setup and lifecycle](CURSOR_QUICKSTART.md) · [Workflow and reproduction](docs/FLAGSHIP_PURCHASE_WORKFLOW.md).

[A fresh disposable Windows setup](docs/acceptance/FRESH_LOCAL_SETUP_2026_12_14.md) now passes at this exact source: dependency installation, production build, schema-12 init and independent-approval API smoke. Pip check passes and npm audit reports zero findings at its recorded scope. All 14 frontend assets match the earlier build. The source clone was local, not a GitHub network download; earlier full UI cases retain their separate backend installation and were not rerun by this setup smoke.

## Release decisions

Qualified security/native review and supported remediation, independent English–Arabic reference/answer review, full manual accessibility and authorized customer sandbox/real IdP/managed-secret/cloud/production acceptance remain pending. Actual AI measurements retain 1d45433 and independent review remains pending. The frozen 8/2 and 16/4 purchase bursts were separately rerun at e15a012; their bounded component timings are not representative capacity or SLO evidence. Three encrypted-copy recovery cases were separately rerun at the current source; their host-component limits are linked above. [AI scope](docs/acceptance/AI_REPLAY_ACCEPTANCE_2026_12_12.md).

The [roadmap](docs/PRODUCTION_ROADMAP.md) separates implementation from acceptance. The 216-function catalogue is design scope, not 216 delivered services. Review the coherent candidate before superseding older overlapping PRs; both application/security PRs remain drafts. Testing stays archived with its NEXUS-only proposal in application docs; other-project drafts stay local. No merge, primary schema upgrade, paid resource or deployment. Synthetic local/hosted checks are not production acceptance. [Review status and remaining gates](docs/RELEASE_REVIEW_STATUS_2026_12_14.md) · [Documentation index](docs/README.md).
