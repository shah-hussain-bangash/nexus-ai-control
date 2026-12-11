# NEXUS AI Control: governed procurement case study

Shah Hussain Bangash · [Application draft PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120)

NEXUS controls one synthetic USD 12,500 purchase from authenticated requester to policy decision, independent exact-request approval, queued execution, receiver acknowledgement and correlated audit evidence. Its central problem is preserving authority while recovering an uncertain business effect without blindly repeating a purchase.

**Assessed application `45cd82fb84bc89be106fe7d50cce985b7876d763`, schema 12, console 0.16.2.** [All eleven hosted jobs passed](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48766001321); [source/image/report identities](../RELEASE_EVIDENCE_MAP_2026_12_11_DISPATCH_EXPLANATION.md) distinguish runtime from later documentation. This is a bounded portfolio demonstration, not customer adoption or production acceptance. [Exact-source fresh Windows setup](../../README.md#run-in-a-fresh-local-workspace).

## Authority and failure boundary

The requester enters the action manually. Authorized retrieval supplies supporting evidence; the model neither plans nor approves the purchase, and retrieved document text is not automatically part of the approval hash. Requester, independent reviewer and auditor use separate authority. The worker rechecks current requester/reviewer eligibility, scoped tool validation/version, environment/grant, agent generation, policy, payload, destination and expiry at a persisted cutoff. Rejection and durable agent-run cancellation have distinct timing boundaries. Console purchase cancellation remains outside those durable-run tests. An already sent external operation cannot be undone by a later authorization change.

The latest usability fix explains why a purchase is blocked before dispatch. Two pre-fix browser assertions found that the dialog omitted the worker's recorded reason; no unauthorized call occurred. Twelve new cases cover rejection, fixture-forced expiry and reviewer revocation across two widths/themes, stored action/approval/audit records, zero mock calls and readable explanations. [Measured regression scope](https://github.com/shah-hussain-bangash/ai-security-governance/blob/9d3e23c0bba86b81507851ab028b461a3389b082/projects/nexus-ai-control/evidence/dispatch-explanation-45cd82f-2026-12-11/local-validation.json). The earlier narrow-supplier fix remains covered.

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

[Full architecture](../ENTERPRISE_ARCHITECTURE.md) · [Workflow source assertion map](https://github.com/shah-hussain-bangash/ai-security-governance/blob/9d3e23c0bba86b81507851ab028b461a3389b082/projects/nexus-ai-control/evidence/dispatch-explanation-45cd82f-2026-12-11/procurement-workflow-ci-map.json) · [Incident runbook](../operations/governed-execution-incident-runbook.md).

## Observed outcomes and limits

Both Python versions and PostgreSQL retain the two registration cases and fifteen retained strict-receipt cases. Exact full-suite counts/skips are in the [release map](../RELEASE_EVIDENCE_MAP_2026_12_11_DISPATCH_EXPLANATION.md); suites overlap. Separate loopback TLS, durable-component recovery, competing/stale claims, native Windows shutdown and controlled browser worker replacement keep their own scopes. The fresh PostgreSQL report covers a small fixture restore and expected SQL-conflict rollback; not deployed customer cutover or measured RPO/RTO.

![Blocked synthetic purchase explanation](../evidence/dispatch-explanation-45cd82f-captures-2026-12-11/reviewer_revoked-390-light-evidence.png)

![Expired independent-review controls](../evidence/dispatch-explanation-45cd82f-captures-2026-12-11/expired-390-dark-review.png)

![Reconciled operation after an uncertain response](../evidence/dispatch-explanation-45cd82f-captures-2026-12-11/verified-action-timeout_after_commit.png)

Forty sanitized captures follow a fresh production UI build at this source using existing dependencies. Fifteen selected capture checks passed and overlap the 48-case hosted browser suite. Three selected final images were visually inspected; minimum measured explanation text contrast is 6.653:1. Expiry/user-active changes are fixture-only, with controlled worker replacement before dispatch. Actual screen-reader/device/RTL acceptance stays pending.

Historical 76255f2 workload points, not rerun for this UI change, measured 32 actions/four workers in 1.456 s (e2e p95 822.523 ms), and 64/eight in 3.459 s (p95 1945.204 ms). Timed/sampling errors were zero; cleanup and separate uncertainty/expired-claim probes passed. Purchases were below review threshold; setup/auth/fault probes were outside timing, host was not isolated, and work used admission then queue hold/drain. No representative network/reviewer latency, causal scaling or safe capacity limit is established.

Historical six-case actual local-model English–Arabic traces retain source/prompt/response/citation bindings at b676f65, distinct from canned fixtures. They were not rerun for this fix. References and answer judgments remain unreviewed, with no grounding/refusal/citation/language quality score. Qualified independent review remains pending as requested.

## Release decision

Both images were rebuilt/scanned for this source. Default has 58 High findings; experimental 188 Medium/6 Low. Fresh scans retain the recorded 11 December database; matched records are unchanged versus 76255f2. Prior vendor-status snapshots keep their own dates. No finding is suppressed, waived or accepted. Fresh identity/path/size/hash matches link 66 selected native files to prior wheel bytes (50 to earlier publisher verification) and eight catalog payloads to earlier signed archives, with the original verification dates/limits retained. This is not new online signature verification or compiler/header/build provenance. No supported drop-in upgrade or independent applicability acceptance is claimed.

**Adoption HOLD:** independent security/native review and supported remediation, qualified bilingual/accessibility review, and authorized external sandbox/IdP/managed-secret/cloud/representative operations/production acceptance remain pending. The 216-function catalogue is design scope; the roadmap separates implementation from acceptance. No savings, customer adoption, employment delivery or certification is asserted. Both PRs stay drafts; no main merge, primary upgrade, paid resource or deployment.
