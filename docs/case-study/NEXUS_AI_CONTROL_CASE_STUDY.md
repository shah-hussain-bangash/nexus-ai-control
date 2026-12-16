# NEXUS AI Control: governed procurement case study

Shah Hussain Bangash · Assessed product **803f7fdd43eeca3b5c345f15d3b7f9fc6a8750be**, schema **12** / console **0.16.2** · [Reviewer entry point](../RELEASE_CANDIDATE_2026_12_16.md) · [Pinned evidence and offline verifier](https://github.com/shah-hussain-bangash/ai-security-governance/blob/107b11e2009350eed0a0218ca1614b1931a583e5/projects/nexus-ai-control/evidence/review-entrypoints-803f7fd-2026-12-16/README.md).

The problem is preserving decision authority while executing a purchase and recovering an uncertain remote effect. One authenticated procurement path joins policy evaluation, independent exact-request approval, durable queuing, current-authority dispatch, strict receipt validation and audit. The production-built workflow adds supplier lookup and independent workflow review. Document-backed AI assists authorized questions; it does not approve purchases or automatically bind a citation into a purchase fingerprint.

## Architecture and trade-offs

A SQL outbox keeps intent, approvals, claims and audit inspectable without a broker. The worker validates the current requester/reviewer, policy, permission/tool version, destination, fingerprint and expiry, then commits the authorized claim before the external call. Conditional completion protects a still-current claim from stale callbacks. Receiver idempotency and authoritative original-operation lookup are explicit adapter obligations, not universal exactly-once execution.

```mermaid
sequenceDiagram
    actor Requester
    actor Reviewer
    participant API as Control API
    participant SQL as Intent / approval / audit
    participant Workers as Dispatch / replacement worker
    participant Receiver as Business v1 receiver
    actor Operator
    Requester->>API: Authenticated purchase request
    API->>SQL: Policy-bound immutable intent
    Reviewer->>API: Independent exact-request approval
    API->>SQL: Approved and queued
    Workers->>SQL: Current authority check and dispatch commit
    Workers->>Receiver: POST original operation
    alt Strict receipt returned
        Receiver-->>Workers: Original scoped receipt
        Workers->>SQL: Fenced verified completion
    else Response lost or worker terminated
        Note over Workers, SQL: Unknown outcome or natural claim-lease recovery
        Operator->>API: Reconcile unknown original operation
        API->>Receiver: GET original operation
        Receiver-->>API: Original scoped receipt
        API->>SQL: Verified receipt and reconciliation audit
    end
```

This simplified purchase-component diagram explains the source contract; it is not another runtime measurement. SQLite is a bounded local default; PostgreSQL, OPA, real HTTPS and owned Windows process checks keep separate scopes.

The most recent product fix addresses an actual PostgreSQL race:reviewer revocation could commit after worker eligibility validation but before dispatch commit. The old source retained 1 pass/1 failure. Sharing authenticated workspace admission through that commit fixes the ordering; three PostgreSQL and 25 SQLite cases pass. Revocation before claim blocks, revocation arriving during held precommit waits, and revocation after the committed cutoff cannot undo the invocation. Same-workspace serialization has a contention cost; representative lock-wait/capacity remains unmeasured.

## Evidence a reviewer can inspect

Source-bound CI has 11 successful jobs and retains exact matrix passes/skips, source guards and archive receipts. Fourteen production-built keyboard cases cover requester/reviewer/operator routes; four supplemental controlled stale cancellations require explicit refresh/review and leave zero purchase effects. Initial HTTP 409/private-probe failures stay recorded; the original 409 cause remains unassigned. Eight source/asset-bound screenshots were previously inspected, not recaptured by this consolidation.

![Recovered synthetic purchase with one execution attempt](../evidence/dispatch-cutoff-803f7fd-captures-2026-12-16/keyboard-operator-1440-light-recovered.png)

One abrupt worker-loss case terminates only its owned OS worker after a real synthetic HTTPS receiver commits while holding its response. An unmodified replacement observes the original 60-second lease expiring naturally, then authoritative GET verifies the exact original receipt. Actual receiver traffic is one POST and one GET; one stored purchase/claim, original approval/hash/version and audit IDs remain. Separate graceful launcher restart, duplicate/conflicting keys, competing/stale claims, encrypted copies, bounded bursts and fresh setup retain their own measurement boundaries. This is not power-loss, multi-host/customer or universal exactly-once acceptance.

Six actual installed-local-model outputs and six separate canned fixture dispatches retain authorized retrieval, source-linked document/version/chunk/text metadata, missing-source no-dispatch and deleted-source withholding. Complete synthetic provider/API traces and scoped latency/usage remain inspectable. Independent English–Arabic reference/answer review stays pending by user decision; grounding, citation correctness, model refusal and language scores are not measured or invented.

## Review package and open decisions

The [offline inventory](https://github.com/shah-hussain-bangash/ai-security-governance/blob/107b11e2009350eed0a0218ca1614b1931a583e5/projects/nexus-ai-control/evidence/review-entrypoints-803f7fd-2026-12-16/README.md) checks 213 payload-file hashes across four immutable current-source packets, four original manifest hashes, source/root build inputs, schema/release constants, stack ancestry and original PR #119 test preservation. These are file consistency checks, not 213 tests or independent sign-off. No runtime, model, scan or CI campaign was rerun for this documentation work. [Earlier publication layout](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/d1c74bc22c27c1e1190585ef4f8a22d643fd8be8/docs/case-study/NEXUS_AI_CONTROL_CASE_STUDY.md) remains preserved.

Both default and experimental images remain HOLD, all findings OPEN. The default retains 58 High and 2 Unknown findings; the experimental 184 Medium is not an accepted remediation verdict. Native provenance/applicability, supported fixes, full human accessibility, independent bilingual judgments, representative operations/key custody and authorized customer/real-IdP/managed-secret/cloud/production acceptance remain open. The 216-function catalogue is design scope, not 216 delivered services.

Next decision is maintainer preservation/scope review of draft PR #120 with security PR #2 before conditional older-PR supersession. Primary state/services are preserved. No merge, primary upgrade, paid resource or deployment. Synthetic local/hosted evidence is not production acceptance.
