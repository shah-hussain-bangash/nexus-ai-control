# NEXUS AI Control: governed procurement case study

Shah Hussain Bangash · Assessed product **b1446b761433e6b5e4e0bcd75f51127e37aa7c4b**, schema **12** / console **0.16.2** · [Reviewer entry](../RELEASE_CANDIDATE_2026_12_16.md) · [Pinned evidence](https://github.com/shah-hussain-bangash/ai-security-governance/blob/621af67be697d3f630fcdab6eadd3fde49c9652c/projects/nexus-ai-control/evidence/review-entrypoints-b1446b7-2026-12-16/README.md).

[Current bounded AI trace](../acceptance/DURABLE_MODEL_TRACE_2026_12_16.md): separately frozen protocol **ede7f48** supplies six actual local-model calls/36 pipeline controls and six separate canned dispatches/35 controls. 18 storage/fault tests pass; actual 29/29 and fixture 27/27 payload/receipt sets reopen consistently. Earlier interrupted evidence remains failed and unchanged. Independent semantic/bilingual review stays pending; product source, CI and images are unchanged.

The problem is preserving decision authority while executing a purchase and recovering an uncertain remote effect. One authenticated procurement path joins policy, independent exact-request approval, durable queuing, current-authority dispatch, strict receipts and audit. The UI adds supplier lookup and independent workflow review. Authorized document-backed AI assists questions; it does not approve purchases or bind citations into purchase fingerprints.

[Negative authoritative TLS lookup recovery](../acceptance/TLS_NEGATIVE_LOOKUP_2026_12_16.md) adds four frozen passes: missing, mismatched, unavailable and wrong-tenant replies preserve unknown before a later valid GET verifies the original receipt. One POST/two GETs/one stored effect and claim per case; selected actual synthetic receiver/audit records retained. No product patch or production acceptance.

[Unmatched-lookup operator UI](../acceptance/UNMATCHED_LOOKUP_UI_2026_12_16.md) adds four guarded keyboard passes at 320/1440 in light/dark: HTTP200/matchedfalse retains unknown, warning, uncertain audit tone and enabled reconciliation; a later lookup verifies the original receipt. Explicit API-side synthetic lookup fixture, separate from real TLS. Twelve raw screenshots inspected; no product change or human/AT/production acceptance.

[Prepared independent AI review handoff](../evaluation/AI_REVIEW_HANDOFF_2026_12_16.md) supplies reference-only and recorded-answer worksheets for all six existing actual traces,18 pinned file bindings and blank judgment forms. No new model/runtime calls, reviewer appointment, reference labels or quality scores; independent review remains pending by user decision. The derivative aid is separate from measured evidence.

[Recovered procurement signed-metadata check](../acceptance/SIGNED_PROCUREMENT_2026_12_16.md):one frozen case passes with one existing warning,one TLS receiver effect/claim and authorized receipt lookup. Explicit fixture-key offline verification succeeds;tampered/wrong-key/wrong-scope controls reject. Only metadata is signed,not receipt contents/fingerprints;organizational trust,key custody,immutability and production gates remain pending.

## Architecture and trade-offs

A SQL outbox preserves intent, approval, claims and audit without a broker. The worker rechecks current requester/reviewer, policy, permission/tool version, destination, fingerprint and expiry through dispatch commit. Workspace admission serializes authenticated writes through that boundary; external invocation stays outside the transaction. Revocation before cutoff blocks; post-commit revocation cannot undo the authorized call. This resolves the earlier reproduced PostgreSQL ordering defect while trading same-workspace concurrency for a clear authority boundary. Representative contention remains unmeasured.

[Bounded workspace-admission schedules](../acceptance/WORKSPACE_ADMISSION_2026_12_16.md) add six PostgreSQL 16.15 passes: three same-workspace lock/order cases and three different-workspace commits while dispatch is held. One exact synthetic effect/receipt and original approval/audit per case. No representative latency, capacity, fairness or production acceptance; product/runtime inputs unchanged. Receiver idempotency and authoritative lookup are explicit adapter obligations, not universal exactly-once execution.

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

The diagram explains the purchase component, not another runtime measurement. SQLite is the bounded local default; PostgreSQL, OPA, real HTTPS and owned Windows process checks keep separate scopes.

## What the evidence supports

The latest product change fixes an actual light runtime-dialog keyboard outline contrast defect: 1.4172 to 6.7016 against white at 320/1440, with two permanent browser regressions and preserved baseline failures. [Selected dark-focus pixel observations](../acceptance/DARK_FOCUS_PIXELS_2026_12_16.md) are now recorded; full-gradient/perimeter and human/AT accessibility acceptance remain pending. Two initial measurement-guard failures stay retained, not product defects. New exact-source CI has11 successful jobs/88 browser passes. Fourteen production-build keyboard and four controlled stale-command cases pass; 12 inspected raw screenshots bind the same source/assets.

![Recovered synthetic purchase with one execution attempt](../evidence/runtime-focus-b1446b7-captures-2026-12-16/keyboard-operator-1440-light-recovered.png)

One abrupt owned-worker loss after synthetic HTTPS receiver commit recovers by natural 60s claim expiry and authorized original-operation GET. Actual traffic isPOST 1/GET 1, one stored purchase/claim, original approval/hash/version and audit IDs. Separate duplicate/conflicting-key, stale-worker, TLS, encrypted-copy, graceful restart, bounded burst and fresh-install records retain their limits. These are local/hosted synthetic measurements, not power-loss, multi-host/customer, capacity/SLO/RTO or production acceptance.

The [separately frozen local-model campaign](../acceptance/DURABLE_MODEL_TRACE_2026_12_16.md) retains six actual outputs/36 pipeline controls and six separate canned outputs/35 controls. Complete provider/API/citation/checkpoint bindings and scoped usage/latency reopen consistently. The earlier interrupted capture remains failed, not repaired or relabeled. These verify authority and source metadata, not independent semantic grounding, citation entailment, refusal or language quality. Qualified reference/answer review remains pending by user decision.

## Review and unresolved decisions

[Exact CI/images, failures, skips, warnings, timings and offline checks](https://github.com/shah-hussain-bangash/ai-security-governance/blob/621af67be697d3f630fcdab6eadd3fde49c9652c/projects/nexus-ai-control/evidence/review-entrypoints-b1446b7-2026-12-16/README.md) are reviewable. Default 59 High/6 Unknown and experimental 190 Medium remain OPEN/HOLD; full severities/source/digest/scanner/database/date and24 vendor pages are retained. Supported remediation, native/compiler/header applicability, full human accessibility, representative operations/key custody and authorized customer/real-IdP/managed-secret/cloud/production acceptance remain pending. The 216-function catalogue is design scope, not 216 delivered services.

Next decision is maintainer preservation/scope review of draftPR #120 with securityPR #2 before conditional older-PR supersession. No merge, primary upgrade, paid resource or deployment. Primary workspace/state/services/credentials/settings are preserved. Testing stays archived with its NEXUS proposal in app docs; Cloud/MLOps and System Design stay local. Synthetic evidence is not production acceptance.

[Current procurement acceptance gates](../PRODUCTION_ACCEPTANCE.md) reconcile production,local-pilot and UI entry points with this source. Fourteen gates remain unaccepted,including both image holds and independent bilingual review by user decision. Generated18-workstream/216-function delivery metadata remains separate from acceptance;historical pages are pinned rather than relabeled. No new runtime/model/browser/CI/build/scan run or signoff.
