# Governed procurement workflow — current candidate

**Current source is803f7fd:** [16 December source-bound release and acceptance](RELEASE_CANDIDATE_2026_12_16.md). This document below retains historical observations at their explicitly executed revisions; older current/assessed wording is not a current-source claim. New dispatch fix, CI/images, UI/operations and six actual model outputs have their own fresh evidence. Both images HOLD and independent review pending.

Assessed product **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, schema 12 / console 0.16.2. [Review status and exact protocol scopes](RELEASE_REVIEW_STATUS_2026_12_14_APPROVAL_EXPIRY.md) · [CI, image and dependency evidence](RELEASE_EVIDENCE_MAP_2026_12_14_APPROVAL_EXPIRY.md). Both images remain HOLD. This is a synthetic portfolio workflow, not customer or production acceptance. [Unmodified prior guide and historical assessments](FLAGSHIP_PURCHASE_WORKFLOW_HISTORY_2026_12_14.md) retain their original revisions, dates and meanings of current.

**Execution-ledger freshness:** saved action rows require **Latest requests** to include new/changed outcomes; refresh returns to page one while retaining applied filters. Opening a row fetches current detail with GET; an already-open detail view is a captured response with no live-update guarantee. Close/reopen it after another actor changes the request. If a recovered request leaves Outcome unknown, use All outcomes and its reference. Never resubmit an uncertain purchase to discover its outcome. [Source review and limits](acceptance/HISTORY_REFRESH_REVIEW_2026_12_15.md) binds five existing browser report cases, not new polling/UI tests or a product fix.

## Run the inspectable business journey

Follow [fresh isolated Windows setup](../README.md#run-in-a-fresh-local-workspace). Keep this checkout separate from existing-account state; never copy operator credentials, settings or databases. Setup initializes disposable schema-12 demo data and prints its generated local password. No paid model key or external customer adapter is needed.

1. Sign in as the demo requester in one browser session. Open **Agent execution → Start durable run → Supervised procurement** and select **Procurement Atlas**. Use supplier **SUP-DEMO-104**, amount **12500.00**, currency **USD** and a synthetic purpose. Submit the run.
2. The natural worker validates input and looks up the supplier. In a separate reviewer session, review and approve the workflow checkpoint. Earlier completed steps remain recorded if later work is rejected or cancelled.
3. The purchase reaches policy evaluation and requires a separate exact-request business approval under **Human approvals**. Review supplier, amount, currency, purpose, policy and request identity before deciding. Requester self-approval is rejected.
4. Independent approval queues execution. Dispatch rechecks current requester/reviewer eligibility, fingerprint, policy version, permission/tool status/version, destination and expiry. UI/API readiness does not prove a worker is consuming the queue.
5. Verified acknowledgement and audit complete the five checkpoints: input, supplier lookup, independent workflow review, governed purchase and output. The synthetic completed UI protocols assert one supplier result, one purchase result, one purchase attempt and two stored MockBusiness calls. Screenshots supplement these assertions; off-frame details and earlier queued notices keep their documented limits.

Typing procurement inputs is deliberate. A document-backed answer can support the requester; model text neither approves a purchase nor automatically binds its cited document to the purchase fingerprint. Local demo accounts do not establish real IdP/MFA or organizational separation of duties.

## Outcomes and recovery

| Outcome | Expected behavior and evidence |
| --- | --- |
| Queued | Approved intent waits for an eligible worker; independent API/worker browser fixtures verify zero purchase attempts while their worker is stopped. The actual coupled nexus.local launcher instead stops its API if its owned worker exits. |
| Rejected or cancelled before dispatch | Earlier supplier evidence remains; the stopped UI routes assert no purchase attempt/result. Cancellation cannot undo an already-sent external effect. |
| Revoked, changed or expired approval | Dispatch denies stale authority, payload, policy, grant, tool or expiry. Exact historical/current case scope appears in raw hosted reports. |
| Uncertain purchase | Preserve the original operation and audit. A response lost after commit is not proof of absence; no automatic purchase-write retry. |
| Recovered | Authorized authoritative original-operation lookup verifies only a matching receipt. Historical encrypted-copy and burst cases assert stored reference receiver effects and GET-only recovery. Missing/mismatched/unavailable lookup remains inconclusive. |
| Same-state local restart | A completed purchase keeps its result/audit without redispatch; a pending approval retains identity/hash and still needs independent review. This is separate from backup restore, uncertain in-flight recovery and production cutover. |

The [Business v1 contract](../contracts/nexus-business-v1.openapi.json) and [reference guide](PHASE1_BUSINESS_REFERENCE.md) define fixed destination, tenant/organization scope, immutable operation-key deduplication, conflicting-key rejection and authoritative lookup. Receiver behavior is a remote-contract obligation; a durable SQL outbox does not make arbitrary external purchases universally exactly once. MockBusiness UI effects, in-process reference receiver effects, loopback TLS and customer acceptance are distinct protocols.

## Reproduce bounded component and browser checks

From the fresh checkout, install its development dependencies into its dedicated environment, then run the existing component checks:

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt
Set-Location backend
..\.venv\Scripts\python.exe -m pytest tests/test_flagship_purchase_workflow.py tests/test_business_reference.py tests/test_business_connector.py tests/test_business_sandbox.py tests/test_execution_completion_fence.py tests/test_execution_operational_evidence.py tests/test_approval_dispatch_membership.py -q
```

These tests use their own synthetic state. The flagship API journey includes eleven dispatch revalidation variants; MockTransport reference fixtures forbid real HTTP, while separate loopback TLS tests use a real local connection. Neither is a customer-approved sandbox. Do not add their counts into a unique-operation or one continuous acceptance total.

For the production-built UI, use the [fresh setup and build](acceptance/FRESH_LOCAL_SETUP_2026_12_14.md), then install browser requirements in that dedicated environment and run the existing browser suite:

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-browser.txt
.\.venv\Scripts\python.exe -m playwright install chromium
Set-Location backend
..\.venv\Scripts\python.exe -m pytest browser_tests -q
```

Browser installation can download local test binaries. Do not point browser fixtures at the primary installation. Original hosted/source-bound reports and separately published local probes remain the evidence for their executed dates; these reproduction instructions are not a claim that commands were rerun during this documentation correction.

[Recovery](acceptance/PROCUREMENT_RECOVERY_ACCEPTANCE.md) · [Worker replacement UI](acceptance/WORKER_REPLACEMENT_2026_12_14.md) · [Same-state restart](acceptance/SAME_STATE_SERVICE_RESTART_2026_12_14.md) · [Bounded purchase bursts](acceptance/APPROVED_PURCHASE_BURST_2026_12_14.md) · [Historical actual-model outputs and pending review](acceptance/AI_REPLAY_ACCEPTANCE_2026_12_12.md) · [Incident runbook](operations/governed-execution-incident-runbook.md).

[Earlier e2835ac direct-action operator recovery and warning check](acceptance/OPERATOR_RECONCILIATION_2026_12_14.md) is separate from the five-checkpoint journey and prior e15a012 lifecycle/recovery/burst records linked above. Those operational records retain their original source/date; they were not rerun by this expiry-guidance change.

Qualified security/native provenance, supported image remediation, independent English–Arabic review, full accessibility and authorized customer/IdP/managed-secret/cloud/production acceptance remain pending. Testing stays archived; only its NEXUS-specific proposal is prepared in application docs. No merge, primary schema upgrade, paid resource or deployment is authorized.

## Expired approvals

An expired approval cannot be decided. If still needed, the requester must submit a new governed request for independent review. Requester evidence and reviewer controls now explain this; terminal notes are disabled. [Exact current-source UI, CI and image scope](acceptance/EXPIRED_APPROVAL_GUIDANCE_2026_12_14.md). Earlier local lifecycle/AI/TLS observations in linked dated records keep their original source; this is not new production acceptance.

## Reading current execution history

In **Execution ledger**, use **Latest requests** to refresh the saved history when following worker progress. A displayed Executing row can be older than the stored outcome. Tab to that control and press Enter; then inspect the current row. Never resubmit an uncertain purchase to refresh its status. [Current keyboard routes and exact observed scope](acceptance/KEYBOARD_WORKFLOW_2026_12_14.md).
