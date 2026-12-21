# Governed procurement execution: eight-capability delivery plan

**Goal:** approved request to verified receipt.

This plan maps the supplied NEXUS AI Control production roadmap to the repository's existing implementation and remaining acceptance work. Reviewed on 17 December 2026 against main revision `1497dbc58aa9e571400b753679ba149e14e9ec54`. This documentation update introduces no runtime features or new test results. The [generated production roadmap](PRODUCTION_ROADMAP.md) remains the source of workstream states; this eight-capability view does not replace or recalculate it.

## Procurement workflow

1. An authenticated requester selects the permitted workspace, environment and tool.
2. NEXUS validates typed input, the actor's grant, the configured destination and the policy decision.
3. Sensitive requests wait for an independent reviewer. The decision is bound to the exact payload, policy revision and expiry.
4. The worker claims persisted work and revalidates authority before dispatch.
5. The authorized connector submits the approved intent with its scoped operation identity.
6. NEXUS checks the result against the request. When the effect is uncertain, it retains that uncertainty and queries the authoritative operation receipt before considering further action.
7. A verified result and audit history support review. Retention, monitoring, recovery and release procedures govern the deployment around this path.

The current developer gateway uses synthetic suppliers and purchases. A verified synthetic receipt demonstrates that reference flow; a real procurement outcome requires acceptance against the selected customer's system.

## Capability map

| Capability | Source and verification entry points | Remaining acceptance |
| --- | --- | --- |
| Authorized procurement connector | [HTTP adapter](../backend/nexus/business_connector.py), [Business v1 contract](../contracts/nexus-business-v1.openapi.json), [reference gateway](../backend/nexus/business_reference.py), [reference tests](../backend/tests/test_business_reference.py) | Select the customer sandbox; review supplier/purchase field mapping, tenant-bound credentials, TLS and egress. Record scoped authorization, concurrent replay, changed-payload rejection, persistent receipt and lost-response reconciliation results. |
| Independent approval and policy | [Action service](../backend/nexus/service.py), [policy adapter](../backend/nexus/policy.py), [worker](../backend/nexus/worker.py), [control-plane tests](../backend/tests/test_control_plane.py) | Approve the target policy and reviewer roles. Demonstrate requester/reviewer separation, payload-change and expiry rejection, revoked grants and policy changes at dispatch. |
| Durable execution and retries | [Durable engine](../backend/nexus/durable.py), [worker](../backend/nexus/worker.py), [durable tests](../backend/tests/test_durable.py), [claim deadline tests](../backend/tests/test_durable_claim_deadlines.py) | Exercise process interruption, lease recovery and duplicate delivery against the sandbox. Agree bounded retry behavior for known-safe failures. Require authoritative reconciliation for ambiguous external effects; do not infer exactly-once execution from a local idempotency key. |
| Identity and tenant isolation | [Identity lifecycle](IDENTITY_LIFECYCLE_0_16_0.md), [reviewed SSO bindings](REVIEWED_IDENTITY_BINDINGS.md), [membership tests](../backend/tests/test_environment_membership.py), [core context tests](../backend/tests/test_core_environment_context.py) | Verify the deployed IdP, required MFA, provisioning/offboarding and session revocation. Record cross-workspace/environment denials across the API, workers, retrieval, receipts and exports. Scoped application checks alone do not prove deployment-wide tenant isolation. |
| Model and retrieval controls | [Inference controls](../backend/nexus/inference.py), [hybrid retrieval](../backend/nexus/hybrid.py), [spending limits](MODEL_SPENDING_LIMITS.md), [document inference tests](../backend/tests/test_inference_documents.py) | Approve provider/data routes and budgets. Evaluate representative Arabic/English grounding, citation accuracy, abstention and poisoning cases. Verify access/version changes, capacity limits, provider failures and cost reconciliation. |
| Audit trail and evidence retention | [Signed audit guide](SIGNED_AUDIT_EVIDENCE.md), [retention controls](AUDIT_PAYLOAD_RETENTION.md), [signature tests](../backend/tests/test_signed_audit.py), [retention tests](../backend/tests/test_audit_retention.py) | Establish separately trusted public keys, custody and rotation; approve retention/hold rules and immutable off-host storage. Signed snapshots cover selected metadata and do not prove complete or historically immutable logs. |
| Monitoring and encrypted recovery | [Operational monitor](OPERATIONAL_MONITOR.md), [encrypted backup implementation](../backend/nexus/encrypted_backup.py), [encrypted backup tests](../backend/tests/test_encrypted_backup.py), [PostgreSQL rehearsal](CI_POSTGRESQL_RECOVERY.md) | Supervise monitor/dispatcher processes, verify external collection and alert delivery, schedule encrypted backups and rehearse an isolated application/database restore. Measure achieved RPO/RTO against agreed targets. |
| Staged rollout and rollback | [Pilot deployment](../infra/pilot/README.md), [production acceptance](PRODUCTION_ACCEPTANCE.md), [staging record](acceptance/STAGING_ACCEPTANCE_RECORD.md), [CI workflow](../.github/workflows/ci.yml) | Record the immutable image, expected schema, dependency findings and target configuration. Rehearse rollout and rollback with compatible configuration/data recovery; a previous container image alone does not reverse a database migration or external purchase. Obtain a dated release decision. |

The linked tests are review entry points, not results from this documentation change. Historical CI and drill evidence must retain its original source revision and scope.

## Delivery order and completion evidence

| Stage | Delivery focus | Evidence required to close |
| --- | --- | --- |
| 1. Authorized sandbox | Customer connector mapping, credentials, scoped identity and policy ownership | Reviewed contract, named owners, redacted authorization and isolation receipts |
| 2. Governed execution | Independent approval, durable dispatch and reconciliation | Exact approved/requested payload match, one intended sandbox effect, authoritative receipt and interrupted-run recovery |
| 3. AI and evidence | Provider/retrieval acceptance and audit custody/retention | Reviewed bilingual evaluation, cost/failure records, trusted-key verification and retention/hold exercise |
| 4. Operations | External monitoring, encrypted backup scheduling and restore | Alert delivery receipt, isolated restore checks and measured RPO/RTO |
| 5. Release | Staging rollout, security/load review and rollback | Source/image/schema identifiers, rollout/rollback evidence, open findings and dated sign-off |

For each stage record the test window, accountable owner, source revision, environment, expected outcome, observed outcome, redacted evidence reference and reviewer decision. Keep credentials, customer data and private deployment identifiers outside the public repository. Mark acceptance pending until the target-specific evidence is reviewed.

Use the existing [external sandbox verification](acceptance/EXTERNAL_SANDBOX_VERIFICATION.md) and [staging acceptance record](acceptance/STAGING_ACCEPTANCE_RECORD.md) to collect results. Deployment details such as expected schema must match the actual selected release.

## Current release boundary

All eight areas have existing foundations or deployment references. Customer procurement integration, representative AI quality, deployed identity/network controls, immutable evidence custody, measured recovery and target rollout/rollback remain acceptance work. This plan does not activate integrations, change readiness flags or declare production completion.

## Offline evidence record tooling

Use the [procurement acceptance checker](PROCUREMENT_ACCEPTANCE_CHECKER.md) to validate the 24-case operator manifest and its local evidence-file hashes against an expected revision and environment. Pending and failed checks remain incomplete. This tool checks records and file consistency; target-specific tests, identity verification and reviewer sign-off remain separate.

## Procurement connector response validation

The [strict receipt decoder](BUSINESS_RESPONSE_VALIDATION.md) rejects duplicate JSON keys, non-UTF-8 bodies, nonfinite numbers, excessive nesting and repeated/missing media headers. Invalid receipts preserve uncertain outcomes without automatic replay. This source increment does not close customer connector acceptance.

## Runnable recovery demonstration

Run the [procurement recovery demo](PROCUREMENT_RECOVERY_DEMO.md) to exercise a committed-response timeout, persistent reference-store reopening and authoritative operation lookup without another purchase POST. This synthetic connector demonstration supports review of the existing recovery foundation; it does not close worker, customer or deployment acceptance.

## Current tool contract at dispatch

The worker now [revalidates the scoped registry tool](DISPATCH_TOOL_CONTRACT.md) before connector I/O. Changed status, version, kind or request/registry identity blocks dispatch with an audit event. Existing grant, policy, payload and independent approval checks still apply. This source change adds no customer acceptance or production sign-off.

## Current reviewer access at dispatch

Approval-required work now [rechecks its independent reviewer's current access](DISPATCH_REVIEWER_ACCESS.md), including active account, approval permission, environment membership and approval/request identity binding. Revocation before the dispatch cutoff blocks execution with an audit event and no connector call. Policy-allowed requests retain their existing approval requirements.

## Durable worker completion claims

The [completion claim checks](EXECUTION_COMPLETION_CLAIMS.md) prevent stale worker results from overwriting newer state and preserve unknown outcomes when the original lease expires. Conditional recovery/completion updates bind the action status, attempt and lease, with audit events and no automatic purchase replay. Deployment/customer recovery acceptance remains open.

## Eight-phase synthetic reference verification

The [phase validation runner](EIGHT_PHASE_SYNTHETIC_VALIDATION.md) executes selected existing regression coverage for all eight delivery phases with measured outcomes and source checkpoints. The [remaining phase register](REMAINING_DEVELOPMENT_PHASES.md) keeps missing software and target-specific acceptance explicit. Synthetic passes do not complete the whole roadmap.

## Bounded timed checkpoints

[Timed workflow checkpoints](TIMED_WORKFLOW_CHECKPOINTS.md) persist a one-time deadline inside the existing durable engine, honor pause/resume/cancel and recovery, and preserve approval-bound action dispatch. This adds bounded waiting; general graph/parallel planning and customer acceptance remain open.
