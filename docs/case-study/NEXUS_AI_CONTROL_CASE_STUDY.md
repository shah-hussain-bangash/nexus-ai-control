# NEXUS AI Control: governed procurement case study

Shah Hussain Bangash · [Application draft PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120)

NEXUS controls one synthetic USD 12,500 purchase from authenticated requester to policy decision, independent exact-request approval, queued execution, receiver acknowledgement and correlated audit evidence. Its central problem is preserving authority while recovering an uncertain business effect without blindly repeating a purchase.

**Assessed application `76255f28b16475fdd494cb01539d8ca243ada7ce`, schema 12, console 0.16.2.** [All eleven hosted jobs passed](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48755729891); [source/image/report identities](../RELEASE_EVIDENCE_MAP_2026_12_11_SUPPLIER_LAYOUT.md) distinguish runtime from later documentation. This is a bounded portfolio demonstration, not customer adoption or production acceptance. [Exact-source fresh Windows setup](../../README.md#run-in-a-fresh-local-workspace).

## Authority and failure boundary

The requester enters the action manually. Authorized retrieval supplies supporting evidence; the model neither plans nor approves the purchase, and retrieved document text is not automatically part of the approval hash. Requester, independent reviewer and auditor use separate authority. The worker rechecks current requester/reviewer eligibility, scoped tool validation/version, environment/grant, agent generation, policy, payload, destination and expiry at a persisted cutoff. Rejection, cancellation and post-cutoff revocation have distinct timing boundaries; an already sent external operation cannot be undone by a local authorization change.

The latest usability fix addresses a clipped native supplier value on narrow screens. Only the procurement supplier/amount grid now stacks at <=650px. Two old 390px geometry cases failed in both themes; eight width/theme cases pass after the fix, preserving keyboard selection and no horizontal overflow. A complete 390px requester/reviewer journey still produces one verified synthetic purchase after independent approval and controlled worker replacement. [Measured regression scope](https://github.com/shah-hussain-bangash/ai-security-governance/blob/f3266d55aa380bd5d6375da1ddb73dfc1c922a1d/projects/nexus-ai-control/evidence/supplier-layout-76255f2-2026-12-11/local-validation.json).

The earlier tool-registration dispatch fix remains unchanged: the worker requires current scoped validation/version. Eleven dispatch-revalidation variants still inspect zero receiver effects, blocked audit and no started event when authority changes. Current full CI retains the two tool-registration and fifteen strict-receipt cases. No public tool-management exploit or complete device/accessibility acceptance is inferred.

The Business v1 adapter accepts only unambiguous bounded JSON receipts matching the original operation, organization, tenant and effect. A committed purchase with an invalid/lost acknowledgement stays unknown; worker polls do not automatically resend it. Authoritative lookup may later reconcile the original operation. Tests inspect one stored effect and correlated audit rather than treating a response code as purchase proof. Receiver-side idempotency is a separate contract; no universal exactly-once guarantee follows.

## Architecture decisions

| Choice | Why it helps | Trade-off |
| --- | --- | --- |
| Durable SQL action as an outbox | Intent, approval, claim and audit remain inspectable across component reopen | Small bounded design; no broker or distributed worker-heartbeat/capacity claim |
| Separate worker and current-authority cutoff | Review is bound to the exact request and dispatch checks current state | Changes after committed cutoff cannot undo a sent effect |
| Fixed versioned Business v1 receiver | Explicit scope, deduplication and authoritative status obligations | Requires independent acceptance for any customer mapping/endpoint |
| Unknown state rather than automatic write retry | Preserves a possible committed effect without silently duplicating it | Operator investigation/reconciliation may be required |
| Source/image/evidence identities kept separate | CI, scans and screenshots can be checked against the revision actually measured | Later documents and historical AI/provenance results cannot stand in for new runtime assessment |

[Full architecture](../ENTERPRISE_ARCHITECTURE.md) · [Workflow source assertion map](https://github.com/shah-hussain-bangash/ai-security-governance/blob/f3266d55aa380bd5d6375da1ddb73dfc1c922a1d/projects/nexus-ai-control/evidence/supplier-layout-76255f2-2026-12-11/procurement-workflow-ci-map.json) · [Incident runbook](../operations/governed-execution-incident-runbook.md).

## Observed outcomes and limits

Both Python versions and PostgreSQL pass the two new registration cases and fifteen retained strict-receipt cases. Exact full-suite counts/skips are in the [release map](../RELEASE_EVIDENCE_MAP_2026_12_11_SUPPLIER_LAYOUT.md); suites overlap. Separate loopback TLS, durable-component recovery, competing/stale claims, native Windows shutdown and controlled browser worker replacement keep their own scopes. The fresh PostgreSQL report covers a small fixture restore and expected SQL-conflict rollback; not deployed customer cutover or measured RPO/RTO.

![Independent synthetic purchase review](../evidence/supplier-layout-76255f2-captures-2026-12-11/narrow-independent-review.png)

![Narrow purchase dialog](../evidence/supplier-layout-76255f2-captures-2026-12-11/purchase-value-light-390.png)

![Reconciled operation after an uncertain response](../evidence/supplier-layout-76255f2-captures-2026-12-11/verified-action-timeout_after_commit.png)

Thirty-nine sanitized captures follow a fresh production UI build at this source, using existing dependencies. Twenty selected capture checks passed and overlap hosted browser coverage. Four selected images were visually inspected. The inspected 320/390px synthetic references are now complete; the prior clipping item is closed within tested cases. Actual screen-reader/device/RTL acceptance stays pending.

Two single-run in-process/mock workload points measured 32 actions/four workers in 1.456 s (e2e p95 822.523 ms), and 64/eight in 3.459 s (p95 1945.204 ms). Timed/sampling errors were zero; cleanup and separate uncertainty/expired-claim probes passed. Purchases were below review threshold; setup/auth/fault probes were outside timing, host was not isolated, and work used admission then queue hold/drain. No representative network/reviewer latency, causal scaling or safe capacity limit is established.

Historical six-case actual local-model English–Arabic traces retain source/prompt/response/citation bindings at b676f65, distinct from canned fixtures. They were not rerun for this fix. References and answer judgments remain unreviewed, with no grounding/refusal/citation/language quality score. Qualified independent review remains pending as requested.

## Release decision

Both images were rebuilt/scanned for this source. Default has 58 High findings; experimental 188 Medium/6 Low. Fresh scans retain the recorded 11 December database; matched records are unchanged versus b9570b0. Prior vendor-status snapshots keep their own dates. No finding is suppressed, waived or accepted. Fresh identity/path/size/hash matches link 66 selected native files to prior wheel bytes (50 to earlier publisher verification) and eight catalog payloads to earlier signed archives, with the original verification dates/limits retained. This is not new online signature verification or compiler/header/build provenance. No supported drop-in upgrade or independent applicability acceptance is claimed.

**Adoption HOLD:** independent security/native review and supported remediation, qualified bilingual/accessibility review, and authorized external sandbox/IdP/managed-secret/cloud/representative operations/production acceptance remain pending. The 216-function catalogue is design scope; the roadmap separates implementation from acceptance. No savings, customer adoption, employment delivery or certification is asserted. Both PRs stay drafts; no main merge, primary upgrade, paid resource or deployment.
