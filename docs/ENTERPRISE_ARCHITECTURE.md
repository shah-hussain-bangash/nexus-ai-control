# NEXUS AI Control enterprise architecture

[Integrated procurement candidate](PROCUREMENT_RELEASE_CANDIDATE_2026_12_10.md) at `1b8ea07` additionally rechecks current reviewer eligibility at the persisted dispatch cutoff. Revocation after that cutoff cannot undo an already sent effect; hosted/database/deployment acceptance remains separate.

[Current consolidated review — 10 December 2026](CURRENT_REVIEW_2026_12_10.md) binds the latest UI and the historical full-backend scope, current package and remaining acceptance gates. This document retains its original milestone scope.

[Overview aggregation follow-up](OVERVIEW_AGGREGATION.md) moves all-history totals and seven UTC chart buckets into SQL, with only six recent action records materialized. Authenticated scope remains explicit and context-bound. It adds no schema/index, expiry writer or worker; aggregate scans and PostgreSQL/load acceptance remain open.

[Explicit reference lookup follow-up](HISTORY_REFERENCE_LOOKUP.md) adds request-ID equality/prefix predicates separately from broad text search, using existing ID indexes with no runtime schema/index migration. Scope and cursor binding still apply; the client requires server confirmation and exposes full references for collisions. New measurements and evidence have their own source scope; historical results below are preserved. PostgreSQL/hosted CI and deployment acceptance remain pending.

[7 December local UI follow-up](WORKSPACE_CLARITY_2026_12_07.md) preserves the runtime and schema boundaries below. The subsequent [action-history milestone](ACTION_HISTORY.md) adds a scoped, read-only server query and keyset pages for the ledger; the overview retains the legacy recent100-action view. Evidence rendering reads persisted event types/status; it cannot convert an uncertain connector effect into verification.

The [approval-history follow-up](APPROVAL_HISTORY.md) adds bounded review pages and shares the existing expiry transition with the legacy list. Deadline-aware filters do not require a prior visit; returned overdue pending reviews are conditionally expired with a version increment and audit event in the page transaction. This GET is not strictly read-only. The console no longer downloads the legacy full approval list, and pending counts use a SQL aggregate. No new table, worker service or connector behavior is introduced.

[Local query-plan evidence](HISTORY_QUERY_EVALUATION.md) separates the cost of ordering a first page from broad substring search. Scope/order indexes improved first-page reads in disposable SQLite fixtures, while broad searches remained costly. Those experimental indexes are not in runtime metadata/migrations. PostgreSQL, write-cost and deployment-load decisions remain open.

**Current local verification:** 0.16.2 candidate, schema 12, tested at `9cecca64a4619d7e176dcd23df4d63d9ac533e90`; [integrated retest](INTEGRATED_RETEST_2026_12_07.md). The recorded combined-review base is PR118 checkout `624c4108751a5996d9b862e213bf625ebe1294a1`; this is not a fresh remote-main, merge or hosted integration-tree claim. The existing-account c89707b/schema 11 workspace is separate and unchanged. The local Windows launcher now owns its worker interpreter handle directly while preserving the venv; API/SQL/worker authority boundaries stay as documented below. PostgreSQL, representative native/security/external/deployment acceptance remain open. See the [purchase workflow](FLAGSHIP_PURCHASE_WORKFLOW.md), [case study](case-study/NEXUS_AI_CONTROL_CASE_STUDY.md) and [generated roadmap](PRODUCTION_ROADMAP.md) for their detailed scopes.

## Runtime and trust boundaries

| Boundary | Current implementation | Deployment dependency |
| --- | --- | --- |
| Browser → API | [React/TypeScript console](../frontend/src/main.tsx) and [FastAPI](../backend/nexus/app.py). The server checks the authenticated actor, organization, current environment and permissions. | HTTPS, approved ingress and identity lifecycle fit the target environment. Local sign-in is for development. |
| Request → policy | [Action service](../backend/nexus/service.py) validates the tool contract, arguments, grants and policy before accepting work. The [policy adapter](../backend/nexus/policy.py) supports reference evaluation or OPA. | Policy ownership, change review and integration tests for the selected action. |
| API → durable state → worker | [SQLAlchemy models](../backend/nexus/db.py) persist actions, approvals and audit events. The [worker](../backend/nexus/worker.py) claims action rows and rechecks authority before dispatch. | Managed PostgreSQL, capacity planning, monitored worker health and proven backup/restore. |
| Worker → business system | A [synthetic connector](../backend/nexus/mock_connector.py) uses a separate SQLite store locally. The [HTTP adapter](../backend/nexus/business_connector.py) uses an operator-configured destination and checks returned evidence against the request. | Approved sandbox, reviewed [business contract](../contracts/nexus-business-v1.openapi.json), credential custody and enforced network egress. |
| Documents → retrieval | [Intake](../backend/nexus/ingestion.py), bounded extraction, reviewed publication and [local hybrid retrieval](../backend/nexus/hybrid.py) keep source access and latest versions relevant to retrieval. | Approved storage and retention, independent English/Arabic evaluation and parser isolation in the deployment environment. |
| Inference → model route | [Inference controls](../backend/nexus/inference.py) apply input checks, admission limits and cost accounting for configured routes. | Explicit provider and data approval, verified quotas, spending limits and service failure handling. |

The repository's [Compose example](../compose.yaml) runs separate API and worker services with PostgreSQL and OPA for synthetic development. The [pilot infrastructure reference](../infra/README.md) documents stronger deployment controls. The default local launcher uses SQLite, the reference policy engine, a synthetic business connector and disabled live inference.

## Governed purchase reference flow

```mermaid
sequenceDiagram
    participant O as Requester
    participant A as FastAPI and policy
    participant R as Independent reviewer
    participant W as Execution worker
    participant B as Business connector
    O->>A: Submit tool input and idempotency key
    A-->>O: Approval required
    R->>A: Decide on exact payload hash and revision
    A-->>R: Decision recorded
    W->>W: Claim action from the shared database
    Note over A,W: Worker rechecks grant, policy, approval and destination
    W->>B: Dispatch the approved action
    B-->>W: Return business result
    W->>W: Persist outcome and audit evidence
```

If policy denies the request, it never reaches dispatch. If the external effect is ambiguous, the [control plane](../backend/nexus/app.py) preserves the uncertainty for reconciliation. An idempotency key protects repeats of the same intent. End-to-end duplicate prevention also depends on the destination respecting its contract.

The bounded demonstration retrieves a synthetic procurement policy through the document ACL before submission. The requesting person manually enters the purchase; no autonomous model planning or automatic claim that the retrieved text is bound to the action is implied. The Business v1 adapter uses a synthetic reference service for component-reopen/uncertain-outcome tests, and a separate real loopback TLS endpoint tests connection loss after commit. Browser evidence uses the built-in synthetic ledger and a restarted OS worker process. These three evidence scopes are distinct; none is external customer acceptance.

## Software engineering evidence

| Control | Review entry point | What the evidence covers |
| --- | --- | --- |
| Independent review and time-of-dispatch checks | [Control plane tests](../backend/tests/test_control_plane.py) | Requester separation, stale or modified payload rejection, grant revocation, expiry, idempotency and ambiguous-result reconciliation |
| Durable workflow state | [Durable workflow tests](../backend/tests/test_durable.py) and [claim deadlines](DURABLE_CLAIM_DEADLINES.md) | Persisted progress, review gates and conservative claim recovery |
| Trust in current document access | [Hybrid completion ordering](HYBRID_COMPLETION_ORDERING.md) and [document environment tests](../backend/tests/test_document_environment_context.py) | Source access changes, version checks and scoped document operations |
| Deployable code and regression checks | [GitHub Actions](../.github/workflows/ci.yml) and [integration guide](INTEGRATION_TESTS.md) | Backend, Windows launcher, frontend, OPA and PostgreSQL jobs with different dependencies and coverage |
| Backup and recovery | [SQLite recovery procedure](ISOLATED_SQLITE_RECOVERY.md) and [PostgreSQL CI rehearsal](CI_POSTGRESQL_RECOVERY.md) | Scoped recovery exercises. Deployment restore time and data-loss tolerances must be measured on the target topology. |

## Acceptance for a bounded team pilot

Start with one approved, reversible workflow in a dedicated sandbox. Assign the responsibilities below and agree the thresholds before collecting evidence. Use the [local pilot procedure](LOCAL_PILOT_ACCEPTANCE.md) for the existing single-operator setup.

| Gate | Suggested accountable team | Evidence required to close |
| --- | --- | --- |
| 1. Identity, secrets and network | Platform and security | Verified MFA and offboarding, cross-environment access tests, credential rotation, enforceable egress and TLS evidence |
| 2. Business execution and reconciliation | Workflow owner and engineering | Positive and negative authorization cases, replay testing against the sandbox, and proof that a lost response can be reconciled without a duplicate effect |
| 3. Bilingual grounding and document controls | AI evaluation and data governance | Reviewed English/Arabic corpus, agreed scoring thresholds, cited-answer and abstention tests, access revocation and deletion verification |
| 4. Reliability and recovery | Operations | Measured SLOs, alert delivery, representative load and failure tests, and an isolated restore drill against agreed RPO/RTO |
| 5. Release decision | Release owner and independent reviewers | Recorded security and accessibility review, rollback rehearsal, open findings and an explicit decision for the intended users and data |

The pilot and production acceptance artifacts belong with the intended environment and source revision. See [production acceptance](PRODUCTION_ACCEPTANCE.md) for the broader criteria.
