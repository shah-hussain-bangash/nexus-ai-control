# Governed purchase: one bounded portfolio workflow

**Current runtime follow-up — 11 December:** assessed application `b676f65654c2c2e881230622f9043b797e005767` has [all 11 successful jobs](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48721936306), fresh distinct image assessment and [current evidence map](RELEASE_EVIDENCE_MAP_2026_12_11.md). Strict receipt JSON hardening, 62 targeted passes and fresh 24 UI captures are source-bound. Older source/scan/model/load/provenance statements below retain their dated scopes. Adoption HOLD; no external/production acceptance.

> Historical 10 December assessed application `409cf909b45505c3028e57ade63c28e815c6a32c`, schema 12: [all 11 hosted jobs passed](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48555190492). [Observed workflow cases, stored-effect properties and audit trace](https://github.com/shah-hussain-bangash/ai-security-governance/blob/f56500da36e15850644b8383b7653b091543609d/projects/nexus-ai-control/evidence/procurement-409cf90-2026-12-10/procurement-workflow-ci-map.json) bind the current reports; [release map](RELEASE_EVIDENCE_MAP_2026_12_10.md) retains earlier model/load/screenshot scopes and external acceptance gates. No production acceptance.

[Local UI follow-up and three browser outcomes, 7 December2026](WORKSPACE_CLARITY_2026_12_07.md) adds search, outcome filtering, an unknown→reconciled browser journey and failure-state evidence. The original milestone measurements below remain scoped to their original source.

Reviewed7December2026. Baseline4e42cad (schema12), stacked above unmerged PR115/116. Exact tested source, scripts, outcomes and CI are pinned in the [dated evidence](evidence/flagship-purchase-2026-12-07/README.md). No existing-account upgrade, external acceptance or production release.

## Business outcome and limits

A requester proposes one USD12,500 purchase from synthetic supplier SUP-DEMO-104. A separate approver reviews the immutable action. A worker must revalidate authority before calling Business v1. Success requires one matching downstream purchase and an authoritative receipt, with the original operation ID, amount, supplier, currency and purpose. Unknown execution is not success. No second write is sent merely because a response was lost.

The new API journey uses an engineer requester with only `operate`, an approver, and an auditor. The owner provisions the synthetic policy document; engineer/approver can retrieve it, auditor cannot. The engineer cannot change that document's ACL; approver/auditor cannot submit the purchase. Requester self-approval and a wrong fingerprint are rejected. Auth uses actual local login/session/CSRF APIs. No local test credential is a deployment credential.

The requester manually enters the action. Retrieval is permission-filtered supporting evidence, not autonomous planning, generated-answer evaluation or automatic source-document binding to the approval hash. The actual approved payload/policy/expiry/destination are rechecked independently. Source ACL federation and institutional identity remain separate acceptance gates.

## Connector contract

Use [Business v1 OpenAPI](../contracts/nexus-business-v1.openapi.json), the [adapter guide](BUSINESS_CONNECTOR_0_12_0.md) and [reference implementation](PHASE1_BUSINESS_REFERENCE.md); do not invent an ERP-specific integration.

| Contract obligation | Implementation and expected evidence |
| --- | --- |
| Authentication/scope | Server-side bearer secret; fixed HTTPS destination/tenant. Gateway authenticates before accepting organization/tenant headers; credentials must not expand scope. |
| Permitted write | `POST /api/v1/purchase-requests`: only registered purchase:create, authorized grant, validated USD amount/supplier/purpose. One persisted action ID becomes the operation/idempotency key. |
| Review | Independent authorized reviewer; exact canonical payload hash, policy version and expiry. Changed/expired/stale-policy/revoked authority blocks dispatch. |
| Deduplication | Remote tenant+organization+operation key bound atomically to immutable arguments and one effect. Same key/body returns original receipt; changed body conflicts. |
| Outcome verification | Returned operation, tenant, organization and result must match the original envelope. Response code alone is insufficient. |
| Uncertainty/retries | No automatic HTTP write retries. Timeout/connection loss is conservatively unknown. Repeated admission returns the original intent; changed intent conflicts. |
| Reconciliation | Authorized `GET /api/v1/operations/{operation_id}` is read-only. Matching receipt can verify original action.404/missing, mismatched or unavailable lookup remains inconclusive; no new purchase is authorized by absence. |
| Recovery | Persist NEXUS actions/approvals/audit and the downstream effect/receipt separately. Reopening components and polling do not redispatch an unknown operation. Do not claim general exactly-once semantics. |

The contract uses remote organization/tenant scope; its reference gateway does not accept an environment header. NEXUS enforces environment access locally. A future external gateway needs a reviewed environment-to-destination/tenant binding to prevent test/live crossover. Reuse the original reviewed destination through reconciliation.

## Reproducible tests

In a new checkout with Python3.12+ and Node22/24, create a dedicated virtual environment and install `backend/requirements-dev.txt`. Do not read/copy operator `.env`, credentials or databases. From `backend`:

```powershell
python -m pytest tests/test_flagship_purchase_workflow.py tests/test_business_reference.py tests/test_business_connector.py tests/test_business_sandbox.py tests/test_execution_completion_fence.py tests/test_execution_operational_evidence.py tests/test_control_plane.py tests/test_documents.py tests/test_document_environment_context.py -q
```

The new `test_flagship_purchase_workflow.py` has one complete API journey, nine dispatch revalidation variants (expiry, payload, policy, grant, reviewer inactive/permission/membership/missing and self-review) and one connection-loss case. It uses the actual HTTPBusiness protocol adapter with an in-process synthetic reference transport; outbound real HTTP is forbidden. The full journey reopens both persisted stores and recreates API/adapter components, reconciles the original authoritative receipt and checks one purchase, one dispatch attempt, and correlated audit events. Component recreation is not an OS-crash claim. Separate lease/late-worker tests verify competing workers cannot erase reconciliation or replay the effect.

`test_business_sandbox.py` exercises real loopback TLS and a connection closed after commit, with certificate validation enabled. It is not an externally approved sandbox. `test_control_plane.py` and environment/document tests cover scope, approval and dispatch rules; exact case names/skips appear in JUnit. New failure evidence is preserved separately from corrected tests.

For browser/process evidence, from the root:

```powershell
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
python -m pip install -r backend/requirements-browser.txt
python -m playwright install chromium
$env:NEXUS_BROWSER_EVIDENCE_DIR = Join-Path $env:TEMP ('nexus-browser-' + [guid]::NewGuid().ToString('N'))
Set-Location backend
python -m pytest browser_tests/test_governed_purchase.py -q
```

Alternatively set `NEXUS_TEST_CHROMIUM` to a trusted installed Chromium executable. Browser fixtures create ephemeral loopback API/databases/random credentials, stop the owned worker before submission, approve in a separate browser session, then start a different OS worker process and verify exactly one purchase and no browser exceptions. Screenshots contain synthetic records only. API and owned workers are stopped at teardown. The browser uses the built-in synthetic connector; do not present its screenshot as a Business v1 external service or timeout recovery capture.

## Walkthrough for an interviewer or integration client

1. Explain the boundary: a proposal is not authority to buy. Show the request path in README and the contract's scope/idempotency requirements.
2. Run the focused tests. Inspect the engineer/approver/auditor access assertions, exact-request rejection and downstream ledger counts.
3. Show independent browser review: amount, supplier, immutable hash, policy and expiry. Explain the local-password identity scope.
4. Show verified ledger/audit after worker replacement. Then explain the separate after-commit timeout test: unknown, no replay, authoritative lookup, one effect.
5. Show the exact CI/artifact/source record and open security/sandbox gates. Do not attribute unsupported customer savings, model quality or production adoption.

## External acceptance handoff

No approved external sandbox is recorded. To close this gap, obtain an approved HTTPS endpoint, scoped test tenant/credential, named authorization from its owner (not invented here), resource mapping and a safe after-commit response-loss control. Follow [external sandbox verification](acceptance/EXTERNAL_SANDBOX_VERIFICATION.md), preserve authoritative downstream effect counts, scope/expiry/grant-denial evidence and test only synthetic records. Do not disable TLS, allow arbitrary destinations or expose the developer reference gateway publicly.

## Operations and release decision

Use the [incident runbook](operations/governed-execution-incident-runbook.md) for queue/lease/unknown signals. Preserve original operation and audit history; a restart is not authorization to repeat a possible effect. Cancellation of a queued durable workflow prevents future dispatch, while cancellation after uncertain execution does not reverse a purchase; existing durable-run tests retain that boundary. No automatic HTTP write retry is added.

Functional CI, bounded concurrency and synthetic recovery do not close image findings, institutional MFA, live-provider quality, sustained load, immutable evidence/key custody, real-data backup or deployment RPO/RTO. The dated record distinguishes current scans from historical82-High/55-High baselines, exact database dates, unsupported vendor/native build claims, and any blocked local check. Adoption remains HOLD until the relevant gates are resolved by authorized reviewers.
