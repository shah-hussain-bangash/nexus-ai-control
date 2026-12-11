# NEXUS AI Control: governed procurement case study

**Controlled worker replacement — same runtime 7649459:** [Four additional local UI cases](https://github.com/shah-hussain-bangash/ai-security-governance/blob/139ee44b86b705680faa6397ded147267813aee0/projects/nexus-ai-control/evidence/default-worker-replacement-7649459-2026-12-11/README.md) pass: after supplier lookup and independent approval, the purchase stays queued with zero attempts while the worker is stopped; a distinct replacement completes all five checkpoints with one purchase attempt/result and correlated audit. These cover replacement before dispatch, not an in-flight crash or uncertain-effect recovery. Twenty-four captures and three selected visual reviews retain viewport limits. Existing 60 hosted browser cases and image assessments are unchanged; both image holds and independent gates remain open.

**Additional default-UI verification — unchanged runtime 7649459:** [Eight local cases](https://github.com/shah-hussain-bangash/ai-security-governance/blob/9d6eb92a7f0eaa5f23c401cf3e83e1e4e6a4cb59/projects/nexus-ai-control/evidence/default-supervised-7649459-ui-2026-12-11/README.md) now cover form creation, supplier lookup, separate workflow/business approvals, natural execution by the OS worker, and cancellation while purchase approval is pending. Completion records one supplier result and one purchase; cancellation records the supplier lookup and no purchase. These supplement the existing 60-case hosted report; no new runtime, CI or image assessment. Initial selector timeouts and the corrected semantic probe are retained. Independent/external acceptance and both image holds remain open.

Shah Hussain Bangash · [Application draft PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120)

NEXUS controls one synthetic USD 12,500 purchase from authenticated requester to policy decision, independent exact-request approval, queued execution, receiver acknowledgement and correlated audit evidence. Its central problem is preserving authority while recovering an uncertain business effect without blindly repeating a purchase.

**Assessed application `76494590b6fcb68de83003d1f895b21a9e9e1c8a`, schema 12, console 0.16.2.** [All eleven hosted jobs passed](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48773652230); [source/image/report identities](../RELEASE_EVIDENCE_MAP_2026_12_11_DURABLE_CANCELLATION.md) distinguish runtime from later documentation. This is a bounded portfolio demonstration, not customer adoption or production acceptance. [Fresh Windows setup commands and dated verification scope](../../README.md#run-in-a-fresh-local-workspace).

## Authority and failure boundary

The requester enters the action manually. Authorized retrieval supplies supporting evidence; the model neither plans nor approves the purchase, and retrieved document text is not automatically part of the approval hash. Requester, independent reviewer and auditor use separate authority. The worker rechecks current requester/reviewer eligibility, scoped tool validation/version, environment/grant, agent generation, policy, payload, destination and expiry at a persisted cutoff. Rejection and durable agent-run cancellation have distinct timing boundaries. Console purchase cancellation remains outside those durable-run tests. An already sent external operation cannot be undone by a later authorization change.

The latest fix keeps durable-run uncertainty guidance readable: a light-theme override produced 1.975:1 contrast; a scoped rule now measures 12.286:1 in both tested themes and widths. Twelve new cases cover queued, pending-approval and uncertain purchase cancellation at 390/1440px. Cancelling future work preserves a committed purchase; authoritative reconciliation verifies that original operation without another call. [Reproducer, before/final reports and exact scope](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5d12c0a9a7cdd538f514919053a0359c89f62710/projects/nexus-ai-control/evidence/durable-cancellation-7649459-2026-12-11/local-validation.json). Prior dispatch-explanation, supplier-layout and strict-receipt fixes remain preserved. API-admitted three-step synthetic fixtures use independent business approval and UI cancellation/reconciliation, existing in-process worker functions and fixture-only next_poll changes. They inspect MockBusiness calls/results rows, not an external purchase table; full UI creation, the default supplier/workflow-review sequence, OS restart and console-purchase cancellation are outside these cases.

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

[Full architecture](../ENTERPRISE_ARCHITECTURE.md) · [Workflow source assertion map](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5d12c0a9a7cdd538f514919053a0359c89f62710/projects/nexus-ai-control/evidence/durable-cancellation-7649459-2026-12-11/procurement-workflow-ci-map.json) · [Incident runbook](../operations/governed-execution-incident-runbook.md).

## Observed outcomes and limits

Both Python versions and PostgreSQL retain the two registration cases and fifteen retained strict-receipt cases. Exact full-suite counts/skips are in the [release map](../RELEASE_EVIDENCE_MAP_2026_12_11_DURABLE_CANCELLATION.md); suites overlap. Separate loopback TLS, durable-component recovery, competing/stale claims, native Windows shutdown and controlled browser worker replacement keep their own scopes. The fresh PostgreSQL report covers a small fixture restore and expected SQL-conflict rollback; not deployed customer cutover or measured RPO/RTO.

![Default supervised procurement form](../evidence/default-supervised-7649459-ui-captures-2026-12-11/complete-390-light-create.png)

![Independent workflow review](../evidence/default-supervised-7649459-ui-captures-2026-12-11/complete-1440-dark-workflow-review.png)

![Completed five-checkpoint supervised run](../evidence/default-supervised-7649459-ui-captures-2026-12-11/complete-1440-light-final.png)

Thirty-six additional captures show eight passing default-UI cases on the same runtime, using the existing production build/dependencies. Four selected views were inspected; some content continues beyond the viewport. Creation, supplier lookup, independent workflow/business review and natural OS-worker completion or pending-purchase cancellation are observed without direct API fixture admission, in-process worker calls or forced clock/poll changes. Stored MockBusiness supplier/purchase results and audit are asserted separately. These local cases supplement, rather than enlarge, the 60-case hosted report. Earlier three-step uncertainty/cancellation evidence retains its own narrower scope. No new default-workflow lost-response, OS restart/crash, real IdP, external receiver or screen-reader/device/RTL acceptance is claimed.

Historical 76255f2 workload points, not rerun for this UI change, measured 32 actions/four workers in 1.456 s (e2e p95 822.523 ms), and 64/eight in 3.459 s (p95 1945.204 ms). Timed/sampling errors were zero; cleanup and separate uncertainty/expired-claim probes passed. Purchases were below review threshold; setup/auth/fault probes were outside timing, host was not isolated, and work used admission then queue hold/drain. No representative network/reviewer latency, causal scaling or safe capacity limit is established.

Historical six-case actual local-model English–Arabic traces retain source/prompt/response/citation bindings at b676f65, distinct from canned fixtures. They were not rerun for this fix. References and answer judgments remain unreviewed, with no grounding/refusal/citation/language quality score. Qualified independent review remains pending as requested.

## Release decision

Both images were rebuilt/scanned for this source. Default has 58 High findings; experimental 188 Medium/6 Low. Fresh scans retain the recorded 11 December database; matched records are unchanged versus 45cd82f. Prior vendor-status snapshots keep their own dates. No finding is suppressed, waived or accepted. Fresh identity/path/size/hash matches link 66 selected native files to prior wheel bytes (50 to earlier publisher verification) and eight catalog payloads to earlier signed archives, with the original verification dates/limits retained. This is not new online signature verification or compiler/header/build provenance. No supported drop-in upgrade or independent applicability acceptance is claimed.

**Adoption HOLD:** independent security/native review and supported remediation, qualified bilingual/accessibility review, and authorized external sandbox/IdP/managed-secret/cloud/representative operations/production acceptance remain pending. The 216-function catalogue is design scope; the roadmap separates implementation from acceptance. No savings, customer adoption, employment delivery or certification is asserted. Both PRs stay drafts; no main merge, primary upgrade, paid resource or deployment.
