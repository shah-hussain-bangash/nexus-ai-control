# NEXUS AI Control

[![NEXUS checks](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/workflows/ci.yml)

NEXUS is a control plane for AI agents that request access to enterprise tools and data. It evaluates policy, routes sensitive actions to an independent reviewer, and records the outcome after a worker verifies the result.

The current review source uses database schema 12 and supports governed runtime
environment switching. Preserve your private configuration and database when
updating; older installations may require a backed-up schema upgrade. See the
[current production roadmap](docs/PRODUCTION_ROADMAP.md) for delivered scope and
remaining acceptance work.

**Release** 0.16.2 candidate · database schema 12 · local development and synthetic verification. Deployment acceptance is open.

[Running portal](#running-portal) · [Enterprise architecture](docs/ENTERPRISE_ARCHITECTURE.md) · [Engineering case study](docs/case-study/NEXUS_AI_CONTROL_CASE_STUDY.md) · [Run locally](#run-locally) · [Production roadmap](docs/PRODUCTION_ROADMAP.md)

**Phase 1 connector development:** the [synthetic Business v1 reference gateway](docs/PHASE1_BUSINESS_REFERENCE.md)
provides scoped, persistent operation receipts and a developer example through
`npm run dev:business-reference`. It does not connect or accept a customer system.

**Local pilot on this PC:** follow [local pilot acceptance](docs/LOCAL_PILOT_ACCEPTANCE.md).
Use `npm run pilot:check` for read-only checks and `npm run test:answers:local`
for the small synthetic English/Arabic Ollama exercise. Automated passes do not
grant customer or production acceptance.

## Governed procurement execution — production roadmap

**Approved request to verified receipt.** The eight capabilities below connect the procurement workflow to its governance and operating controls. Existing local and synthetic foundations are linked for review; each area still has production acceptance work.

| Capability | Current foundation | Remaining production work |
| --- | --- | --- |
| [Authorized procurement connector](docs/PHASE1_BUSINESS_REFERENCE.md) | HTTP Business v1 adapter, scoped synthetic reference gateway and operation receipts. | Customer sandbox mapping and acceptance. |
| [Independent approval and policy](docs/ENTERPRISE_ARCHITECTURE.md) | Typed requests, explicit grants, independent review bound to the payload and dispatch revalidation. | Target policy and approval acceptance. |
| [Durable execution and retries](docs/DURABLE_CLAIM_DEADLINES.md) | Persisted steps, bounded claims, idempotency and uncertain-outcome reconciliation. | Customer fault and replay acceptance; ambiguous purchases require reconciliation. |
| [Identity and tenant isolation](docs/IDENTITY_LIFECYCLE_0_16_0.md) | Scoped workspace/environment membership, session revocation and reviewed SSO bindings. | Live IdP/MFA and isolation acceptance. |
| [Model and retrieval controls](docs/DOCUMENT_INFERENCE.md) | Model admission/spending limits and authorization-filtered, version-aware retrieval. | Representative bilingual quality and live provider acceptance. |
| [Audit trail and evidence retention](docs/AUDIT_PAYLOAD_RETENTION.md) | Audit history, optional signed metadata snapshots, explicit retention holds and removal receipts. | Trusted-key custody and immutable off-host archive. |
| [Monitoring and encrypted recovery](infra/pilot/README.md#staging-verification) | Operational thresholds, opt-in monitoring, encrypted backup/recovery exercises and [maintenance scheduling](docs/SCHEDULED_ENCRYPTED_BACKUPS.md). | Live alerts, target schedule acceptance and measured RPO/RTO. |
| [Staged rollout and rollback](docs/acceptance/STAGING_ACCEPTANCE_RECORD.md) | Pilot deployment reference, image checks and staging acceptance procedure. | Target rollout, rollback rehearsal and release sign-off. |

Follow the [eight-capability delivery and acceptance plan](docs/GOVERNED_PROCUREMENT_CAPABILITIES.md) for source/test links, the end-to-end workflow and evidence required for completion. These are roadmap capabilities, not a claim that a customer ERP or production deployment is connected.

**Procurement acceptance tooling:** the [offline record checker](docs/PROCUREMENT_ACCEPTANCE_CHECKER.md) checks 24 operator-recorded cases across these eight areas, with expected revision/environment matching and local evidence-file hashes. It does not grant deployment sign-off.

**Procurement receipt validation:** the HTTP connector now uses [strict UTF-8 JSON decoding](docs/BUSINESS_RESPONSE_VALIDATION.md), rejecting ambiguous receipts while preserving uncertain outcomes for reconciliation.

**Document-backed proposal authority:** [source pins](docs/PROPOSAL_EVIDENCE_ORIGIN.md#source-authority-through-new-action-dispatch) bind a reviewed document-grounded proposal to its action envelope and recheck current evidence before approval and new dispatch. Synthetic tests do not establish native NAWA or customer acceptance.

**Queued file intake controls:** operators can require an independent [ClamAV scan](docs/REQUIRED_MALWARE_SCAN.md) before parsing and publication. [Parser isolation](docs/ISOLATED_EXTRACTION.md) and encrypted maintenance scheduling are opt-in deployment options. Synthetic reference checks support development review; target signature-feed and deployment acceptance remain open.

**Quotation review and evidence:** follow the [synthetic quotation walkthrough](docs/QUOTATION_REVIEW_WALKTHROUGH.md)
to read two sources, enter a mapped basket, compare exact arithmetic, download a
private unsigned snapshot and check that actual browser file through the
[offline comparison verifier](docs/OFFLINE_COMPARISON_VERIFICATION.md).
Arithmetic and scope mismatches withhold ranking. This review creates no saved
comparison, supplier recommendation, workflow, approval or purchase.

**Typed numeral review:** [preview and explicitly apply supported Arabic-Indic digit conversions](docs/TYPED_QUOTATION_NUMERALS.md)
in quotation forms, then renew the source-review confirmation. Grouping, spaces,
mixed digit families and unsupported notation need manual editing. This converts
typed characters; it does not recognize or correct OCR.

## Running portal

Captured on 26 November 2026 from the authenticated React console, FastAPI API and execution worker at [the source revision under review](https://github.com/shah-hussain-bangash/nexus-ai-control/tree/c89707b7812c9d92ee3de93d2c2863921b1955bd). The run used a disposable local database, demo accounts and the synthetic connector.

### Workspace sign-in

![NEXUS AI Control workspace sign-in screen showing empty email and password fields](docs/case-study/assets/nexus-sign-in.webp)

The local workspace sign-in page is the entry point to the authenticated console.

### AI command center

![NEXUS AI Control command center showing the local staging workspace and production acceptance status](docs/case-study/assets/nexus-command-center.webp)

The console shows the selected runtime environment and separates live governance records from deployment acceptance.

### Independent approval

![NEXUS approval dialog showing a synthetic purchase payload, its fingerprint and the reviewer decision form](docs/case-study/assets/nexus-independent-approval.webp)

Policy held the synthetic USD 12,500 request for independent review. A second account inspected the exact request and approved it. The decision is bound to the payload hash, policy version and expiry.

### Verified execution

![NEXUS execution ledger showing a verified result for the reviewed synthetic purchase request](docs/case-study/assets/nexus-verified-execution.webp)

The worker processed the approved request through the synthetic connector and the ledger showed the same request as **Verified**.

## What the platform implements

| Capability | Engineering detail |
| --- | --- |
| Governed tool execution | Explicit grants, typed tool input, reference or OPA policy decisions, revision-bound approval and dispatch revalidation |
| Durable execution and recovery | Queued actions, persisted workflow steps, bounded worker claims, idempotency and reconciliation of uncertain effects |
| Document AI and RAG | Reviewed intake, bounded extraction, English/Arabic search and authorization-filtered hybrid retrieval with versioned source evidence |
| Model gateway and cost controls | Opt-in routes, request and concurrency limits, cost reservations and usage accounting |
| Identity and operations | Scoped workspace/environment membership, audit events, readiness signals and encrypted backup exercises |

The [architecture guide](docs/ENTERPRISE_ARCHITECTURE.md) maps the request path to source code, tests and the evidence needed for a team pilot. The [case study](docs/case-study/NEXUS_AI_CONTROL_CASE_STUDY.md) explains design decisions and their trade-offs.

## Run locally

On Windows with Python and Node.js installed, follow the [Cursor quickstart](CURSOR_QUICKSTART.md) from the repository root.

```cmd
npm run setup
npm start
```

Use the loopback URL and the development password printed by the launcher setup. For an existing install, back up private configuration and the database before upgrading. Check the [schema upgrade notes](docs/PHASE_1_ENVIRONMENT_FOUNDATION.md) first.

### Run the procurement recovery demo

With backend requirements installed, run from the repository root:

```sh
python scripts/run_procurement_recovery_demo.py
```

The [recovery walkthrough](docs/PROCUREMENT_RECOVERY_DEMO.md) simulates a committed purchase followed by a lost response, reopens the receipt store and verifies the original result. A successful run records **one synthetic purchase POST and one purchase**, with no replay. It starts no server and does not establish customer or production acceptance.

## Eight-phase synthetic verification

The [phase validation command](docs/EIGHT_PHASE_SYNTHETIC_VALIDATION.md) runs the version-9 selection of 53 fixed backend regression files across all eight delivery phases and produces observed test counts, timings and JUnit evidence. The selected integration is the synthetic reference system. Consult the [remaining development and acceptance work](docs/REMAINING_DEVELOPMENT_PHASES.md) before claiming completion.

```sh
python scripts/run_phase_validation.py
```

The default command only prints the plan. Execution requires `--run` and a new private `--output-dir`. Passing synthetic tests does not grant customer or production acceptance.

## Verification and release scope

| Evidence | Observed result |
| --- | --- |
| Authenticated browser walkthrough | Submission required independent approval. The second account approved and the worker verified the result. No browser exceptions were observed. |
| [Automated Chromium release check](docs/FLAGSHIP_DEMO_GUIDE.md#automated-browser-release-check) | Verifies separate requester and reviewer sessions, recorded worker execution and exactly one synthetic purchase. |
| [HTTPS connector sandbox](docs/BUSINESS_CONNECTOR_0_12_0.md#loopback-https-acceptance-test) | A synthetic purchase committed once, the connection closed before delivery of the response, and reconciliation verified the original result. |
| Local frontend | 100 tests passed and the Vite production build succeeded. Vite reported an advisory for the main bundle exceeding 500 kB minified. |
| [GitHub Actions for the captured revision](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/45760501365) | Backend, PostgreSQL, Windows launcher, frontend and OPA jobs succeeded. |

The [staging verification guide](infra/pilot/README.md#staging-verification) includes the read-only HTTPS preflight and the evidence needed for MFA, secret rotation, alerts and recovery.

The [local pilot runbook](docs/LOCAL_PILOT_ACCEPTANCE.md) has the repeatable checks and acceptance criteria. The [generated production roadmap](docs/PRODUCTION_ROADMAP.md) tracks 1 implemented workstream awaiting acceptance and 17 partial workstreams. The 18-area, 216-function catalog represents design previews. Customer workflow validation, independent bilingual answer evaluation, deployment security and measured recovery remain release gates.

### Remaining release verification

- [Pilot image vulnerability triage](docs/acceptance/IMAGE_VULNERABILITY_TRIAGE.md)
- [Staging acceptance record](docs/acceptance/STAGING_ACCEPTANCE_RECORD.md)
- [External sandbox verification](docs/acceptance/EXTERNAL_SANDBOX_VERIFICATION.md)

<details>
<summary>Implementation guides and verification references</summary>

- [Architecture decision record for pre-dispatch revalidation](docs/ADR-DISPATCH-REVALIDATION.md)
- [Worker completion claims and late-result handling](docs/EXECUTION_COMPLETION_CLAIMS.md)
- [Persisted timed workflow checkpoints](docs/TIMED_WORKFLOW_CHECKPOINTS.md)
- [Current reviewer access revalidation at dispatch](docs/DISPATCH_REVIEWER_ACCESS.md)
- [Current tool contract revalidation at dispatch](docs/DISPATCH_TOOL_CONTRACT.md)
- [Implemented source and verification](docs/IMPLEMENTATION_REPORT.md)
- [Durable run evidence snapshots](docs/DURABLE_RUN_EVIDENCE.md)
- [Workflow attention filter](docs/DURABLE_RUN_ATTENTION.md)
- [One-time durable workflow start](docs/DURABLE_SCHEDULED_START.md)
- [Bounded supplier allowlist condition](docs/DURABLE_SUPPLIER_CONDITION.md)
- [Offline workflow report verification](docs/OFFLINE_RUN_EVIDENCE.md)
- [All production gaps and ordered next work](docs/PRODUCTION_GAPS_0_16_0.md)
- [Every planned function and connected boundary](docs/FUNCTION_IMPLEMENTATION_MAP_0_16_0.csv)
- [Local hybrid retrieval](docs/HYBRID_RETRIEVAL_0_16_0.md)
- [Local neural embedding foundation](docs/LOCAL_NEURAL_EMBEDDING_FOUNDATION.md)
- [Authorized local neural search](docs/AUTHORIZED_LOCAL_NEURAL_SEARCH.md)
- [Owner-managed model-route spending limits](docs/MODEL_SPENDING_LIMITS.md) — enforced admission ceilings and unresolved-reservation accounting.
- [Owner-entered billing statement comparison](docs/BILLING_STATEMENT_COMPARISON.md) — selected-call discrepancies without ledger changes.
- [Larger-corpus index collections](docs/INDEX_BUILD_COLLECTIONS.md) — queue up to 256 passages across bounded snapshots.
- [Optional local model reranking](docs/LOCAL_MODEL_RERANKING.md) — reorder existing passages with a pinned local model.
- [Checkpointed background index builds](docs/BACKGROUND_INDEX_BUILDS.md) — queue, pause/resume, cancel and publish bounded snapshots.
- [Bounded multi-index search](docs/MULTI_INDEX_SEARCH.md) — one query embedding across up to eight saved snapshots.
- [Saved indexed-review comparison](docs/INDEXED_REVIEW_COMPARISON.md) — matching-query metrics without rerunning a model.
- [Saved indexed-search quality reviews](docs/INDEXED_SEARCH_QUALITY_REVIEWS.md) — reviewer labels and measurements without model execution.
- [Stored neural index runtime](docs/RUNTIME_NEURAL_INDEXES.md) — build, query and recover scoped snapshots.
- [Persistent vector storage foundation](docs/PERSISTENT_VECTOR_STORAGE.md) — schema 12; separate migration required before applying this source.
- [Combined local-pilot integration review](docs/PILOT_INTEGRATION_REVIEW.md)
- [One result per document](docs/RETRIEVAL_SOURCE_DIVERSITY.md)
- [Read-only identical indexed-text review](docs/DOCUMENT_COPY_REVIEW.md)
- [One result per document in keyword search](docs/LEXICAL_SOURCE_DIVERSITY.md)
- [Saved quality checks for document-diverse search](docs/RETRIEVAL_DIVERSITY_EVALUATION.md)
- [Hybrid completion and concurrent source changes](docs/HYBRID_COMPLETION_ORDERING.md)
- [Local ranking response validation](docs/RANKING_RESPONSE_VALIDATION.md)
- [Disposable synthetic retrieval test](docs/SYNTHETIC_RETRIEVAL_DRILL.md) — `npm run test:retrieval`
- [Offline English and Arabic answer review](docs/SYNTHETIC_ANSWER_EVALUATION.md) — synthetic fixtures, citation checks and response-bound reviewer labels
- [Combined synthetic knowledge test](docs/SYNTHETIC_KNOWLEDGE_DRILL.md) — `npm run test:knowledge`
- [Synthetic file-ingestion test](docs/SYNTHETIC_INGESTION_DRILL.md) — `npm run test:ingestion`
- [File-worker completion deadlines](docs/INGESTION_COMPLETION_DEADLINES.md)
- [Extraction response validation](docs/EXTRACTION_RESPONSE_VALIDATION.md)
- [Members, roles and sessions](docs/IDENTITY_LIFECYCLE_0_16_0.md)
- [Paused agent-review expiry](docs/PAUSED_REVIEW_EXPIRY.md)
- [Durable worker claim deadlines](docs/DURABLE_CLAIM_DEADLINES.md)
- [Synthetic agent-workflow test](docs/SYNTHETIC_AGENT_DRILL.md) — `npm run test:agents`
- [Synthetic inference-control test](docs/SYNTHETIC_INFERENCE_DRILL.md) — `npm run test:inference`
- [Local Ollama connection](docs/LOCAL_OLLAMA.md) — opt-in local models without a provider API key
- [Document-backed model answers](docs/DOCUMENT_INFERENCE.md) — opt-in source excerpts with current access/version checks
- [Synthetic backup-safeguard test](docs/SYNTHETIC_BACKUP_DRILL.md) — `npm run test:backup`
- [Offline backup inspection](docs/OFFLINE_BACKUP_INSPECTION.md) — inspect backups without loading application settings
- [Streaming backup checksums](docs/BACKUP_STREAMING_CHECKSUMS.md) — verify payloads using bounded reads
- [Maintenance preview](docs/MAINTENANCE_PREVIEW.md) — preview cleanup without initializing or upgrading a database
- [Request rejection events](docs/REQUEST_REJECTION_EVENTS.md) — correlate oversized-request errors in structured logs
- [Offline recovery evidence checker](docs/OFFLINE_RECOVERY_EVIDENCE.md) — inspect a provided version-2 evidence pack without running NEXUS
- [All synthetic drills in one command](docs/SYNTHETIC_SUITE.md) — `npm run test:synthetic`
- [Synthetic recovered-application test](docs/SYNTHETIC_RECOVERY_DRILL.md) — `npm run test:recovery`
- [Disposable Docker recovery and restart](docs/DISPOSABLE_DOCKER_RECOVERY.md) — `npm run test:docker-recovery` from a clean checkout
- [Current UI baseline](docs/UI_BASELINE_0_16_0.json)
- [Historical machine-readable verification](docs/VERIFICATION.json)

</details>

The agreed design inventory remains 18 areas / 216 function previews. Design records, walkthrough roles/environments and exported review markers do not activate backend integrations. The isolated demo-preview harness blocks runtime writes; frontend and backend contain the authenticated application.

**Full enterprise production readiness is not claimed.** The current roadmap has 1 implemented workstream awaiting acceptance and 17 partial workstreams, with deployment acceptance still open. Read the current roadmap before rollout. No real customer, IdP, cloud or provider account was changed by this release.

Local Operations alert thresholds and manual check receipts: [guide](docs/LOCAL_OPERATIONAL_ALERTS.md).

Optional signed audit metadata and offline trusted-key verification: [guide](docs/SIGNED_AUDIT_EVIDENCE.md).

Owner-managed holds and explicit expired signed-audit payload retention: [guide](docs/AUDIT_PAYLOAD_RETENTION.md).

Optional mounted credential files and redacted source status: [guide](docs/MOUNTED_SECRET_INPUTS.md).

Reviewed existing-member SSO bindings and pilot prebinding: [guide](docs/REVIEWED_IDENTITY_BINDINGS.md).

Bounded CSV intake, review and publication: [guide](docs/CSV_INTAKE.md).

Owner-managed admission pauses for recorded unknown model outcomes: [guide](docs/MODEL_UNCERTAINTY_CONTROLS.md).

Operator-defined monthly model cost groups and ledger attribution: [guide](docs/MODEL_COST_GROUPS.md).

Table-only workbook intake: [XLSX stored-value extraction and review](docs/XLSX_INTAKE.md).

Optional periodic checks: [Operational monitor configuration and worker](docs/OPERATIONAL_MONITOR.md).

Stored answers: [Reviewed inference answer retention](docs/INFERENCE_ANSWER_RETENTION.md).

Alert delivery: [Explicit signed HTTPS alert webhook](docs/ALERT_WEBHOOK_DELIVERY.md).

Periodic routing: [Owner-reviewed automatic alert queue and dispatcher](docs/AUTOMATIC_ALERT_ROUTING.md).

Delivery investigations: [Owner-reported uncertain-outcome reviews](docs/NOTIFICATION_OUTCOME_REVIEWS.md).

Recorded performance: [Inference completion and duration objectives](docs/INFERENCE_SERVICE_OBJECTIVES.md).

Runtime lifecycle: [Background-work pause and retirement guards](docs/ENVIRONMENT_BACKGROUND_WORK_GUARDS.md).
