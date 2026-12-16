# NEXUS AI Control

**A governed execution control plane for one inspectable procurement workflow.** Authenticated requester → policy → independent approval → durable queue → current-authority dispatch → receiver acknowledgement → audit. An uncertain purchase waits for authoritative lookup of its original operation.

Assessed product **b1446b761433e6b5e4e0bcd75f51127e37aa7c4b**, schema **12** / console **0.16.2**. [Reviewer entry point](docs/RELEASE_CANDIDATE_2026_12_16.md) · [Offline evidence check](https://github.com/shah-hussain-bangash/ai-security-governance/blob/621af67be697d3f630fcdab6eadd3fde49c9652c/projects/nexus-ai-control/evidence/review-entrypoints-b1446b7-2026-12-16/README.md) · [Verified acceptance and exact CI/images](docs/acceptance/RUNTIME_FOCUS_PROCUREMENT_2026_12_16.md) · [Case study](docs/case-study/NEXUS_AI_CONTROL_CASE_STUDY.md). Both images HOLD; draft review, no production acceptance.

[Current bounded AI trace](docs/acceptance/DURABLE_MODEL_TRACE_2026_12_16.md): separately frozen protocol **ede7f48** supplies six actual local-model calls/36 pipeline controls and six separate canned dispatches/35 controls. 18 storage/fault tests pass; actual 29/29 and fixture 27/27 payload/receipt sets reopen consistently. Earlier interrupted evidence remains failed and unchanged. Independent semantic/bilingual review stays pending; product source, CI and images are unchanged.

![Independent review of an exact synthetic purchase](docs/evidence/runtime-focus-b1446b7-captures-2026-12-16/keyboard-route-1440-light-business-review.png)

## One business workflow

Requester → supplier lookup → independent workflow review → purchase policy evaluation → independent exact-purchase approval → queued worker → verified receipt and audit. Dispatch rechecks current requester/reviewer eligibility, request fingerprint, policy, permission/tool version, destination and expiry. Rejected, revoked, changed, expired and cancelled requests cannot reuse approval to dispatch. Earlier completed steps remain inspectable.

FastAPI enforces workspace/environment/document authority; React/TypeScript presents requester, reviewer and operator states. A SQL outbox stores intent, approval, claims and audit; the separate worker fences stale completion. Strict receipts distinguish verified effects from unknown outcomes. Receiver idempotency and authoritative status lookup are adapter-contract obligations; local SQL cannot guarantee universal exactly-once remote purchases. SQLite is the bounded local default; PostgreSQL, OPA and fixed HTTPS Business v1 retain separate scopes. [Architecture](docs/ENTERPRISE_ARCHITECTURE.md) · [walkthrough](docs/FLAGSHIP_PURCHASE_WORKFLOW.md) · [incident runbook](docs/operations/governed-execution-incident-runbook.md).

## Verified change and trade-offs

A real PostgreSQL test exposed reviewer revocation committing after eligibility validation but before dispatch commit. The worker now shares the workspace admission fence used by authenticated human writes through that commit. Revocation before claim blocks execution; revocation arriving while dispatch holds admission waits; revocation after the committed cutoff cannot undo the authorized invocation. This trades same-workspace write concurrency for an explicit authority boundary; representative contention/capacity remains unmeasured. The connector call stays outside the transaction.

[Bounded workspace-admission schedules](docs/acceptance/WORKSPACE_ADMISSION_2026_12_16.md) add six PostgreSQL 16.15 passes: three same-workspace lock/order cases and three different-workspace commits while dispatch is held. One exact synthetic effect/receipt and original approval/audit per case. No representative latency, capacity, fairness or production acceptance; product/runtime inputs unchanged.

The latest change fixes light runtime-dialog keyboard outlines from 1.4172:1 to 6.7016:1 against white, with two permanent browser regressions. [Separate dark-focus observations](docs/acceptance/DARK_FOCUS_PIXELS_2026_12_16.md) now cover 16 selected points with a 10.12:1 minimum rendered cue/original-neighbour ratio; initial 2 measurement-guard failures are retained. Full-gradient/perimeter and human/AT accessibility acceptance remain pending.

| Evidence at b1446b7 | Observed | Boundary |
| --- | --- | --- |
| Hosted CI |11 successful jobs; 88 browser passes; Python 2768/22 skipped each; frontend 219 each |Exact source/skip/receipt records; suites overlap |
| Production UI |14 keyboard +4 controlled stale-command cases; 12 inspected raw captures |Requester/reviewer/operator at 320/1440 light/dark; human/AT acceptance pending |
| Recovery and operations |TLS 8, encrypted 3, restart 2, bursts 2, unknown 1, in-flight 1, fresh setup 8 stages |Actual stored effects/audit; abrupt-loss POST 1/GET 1, one effect; bounded synthetic scopes |
| [Negative TLS lookup recovery](docs/acceptance/TLS_NEGATIVE_LOOKUP_2026_12_16.md) |4 passes,0 failures/errors/skips;missing/mismatched/unavailable/wrong-tenant first result |One POST/two GETs/one stored effect per case;unknown until original receipt verifies |
| [Unmatched-lookup operator UI](docs/acceptance/UNMATCHED_LOOKUP_UI_2026_12_16.md) |4 keyboard passes, 0 failures/errors/skips/warnings; 12 inspected raw captures |Explicit synthetic first lookup; 320/1440 light/dark; human/AT acceptance pending |
| [Signed procurement metadata](docs/acceptance/SIGNED_PROCUREMENT_2026_12_16.md) |1 case passes; valid offline signature and3 expected trust/tamper rejections |Fixture key; metadata only, not full receipt or production trust |
| Fresh images |Default 59 High/6 Unknown; experimental 190 Medium |Both HOLD, all findings OPEN; full severity/tool/date/native/vendor records retained |
| Document-backed AI |6 actual calls/36 controls; separate 6 canned dispatches/35 controls |Source/ACL/metadata checks and scoped usage/latency; independent semantic/bilingual review pending |

[Complete reports, baseline failures, warnings, skips and limits](docs/acceptance/RUNTIME_FOCUS_PROCUREMENT_2026_12_16.md) bind this product source. The 216-function catalogue is design scope, not 216 delivered services. No universal exactly-once execution or production acceptance.

## Document-backed AI boundary

Authorized retrieval returns source-linked document/version/chunk/text metadata. Missing-source requests stop before inference; deleted sources withhold saved answers/citations. The [separately frozen local campaign](docs/acceptance/DURABLE_MODEL_TRACE_2026_12_16.md) has six intact actual traces and six separate canned traces. Actual provider-reported tokens 1063/142; mean HTTP/body 0.826763s and in-process API 0.949180s, with six-call measurement limits. The earlier interrupted campaign remains failed. Developer cases are not independently reviewed references; grounding, citation correctness, model-refusal and language scores remain unmeasured. Independent reference/answer review stays pending by user decision. Model output does not approve purchases or bind citations into purchase fingerprints.

[Prepared independent AI review handoff](docs/evaluation/AI_REVIEW_HANDOFF_2026_12_16.md) supplies reference-only and recorded-answer worksheets for all six existing actual traces,18 pinned file bindings and blank judgment forms. No new model/runtime calls, reviewer appointment, reference labels or quality scores; independent review remains pending by user decision. The derivative aid is separate from measured evidence.

## Run in a fresh workspace

Use Git, Python 3.14 and Node 22/24 on Windows; hosted CI also covers Python 3.12. This draft initializes synthetic schema 12 state in a new directory.

```powershell
git clone https://github.com/shah-hussain-bangash/nexus-ai-control.git nexus-procurement-demo
cd nexus-procurement-demo
git checkout --detach b1446b761433e6b5e4e0bcd75f51127e37aa7c4b
py -3.14 -m venv .venv
npm.cmd run setup
npm.cmd start
```

Use the loopback URL and generated password printed by setup. Demo accounts are synthetic, not real organizational IdP/MFA acceptance. Keep the launcher open; Ctrl+C stops its owned API/worker. No paid model key/customer adapter is needed. For an uncertain purchase, use operator reconciliation; never resubmit to discover the outcome. Refresh saved request rows and close/reopen already-open details after another actor changes a request. A recovered row can leave the Outcome unknown filter; use All outcomes and its reference.

## Release decisions

[Current procurement acceptance gates](docs/PRODUCTION_ACCEPTANCE.md) reconcile production,local-pilot and UI entry points with this source. Fourteen gates remain unaccepted,including both image holds and independent bilingual review by user decision. Generated18-workstream/216-function delivery metadata remains separate from acceptance;historical pages are pinned rather than relabeled. No new runtime/model/browser/CI/build/scan run or signoff.

Maintainer preservation/scope review of [draft PR #120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120) with [security PR #2](https://github.com/shah-hussain-bangash/ai-security-governance/pull/2) is next. The [current release](docs/RELEASE_CANDIDATE_2026_12_16.md) records conditional supersession of PR #115/116/118/119; none merged/closed. Both image adoption holds, supported remediation/native provenance, independent bilingual review, full human accessibility, representative operations/key custody and authorized customer/real-IdP/managed-secret/cloud/production acceptance remain pending.

Testing remains archived with its NEXUS-only proposal in app docs; Cloud/MLOps and System Design drafts stay local. Primary workspace/schema/state/credentials/settings/services are preserved. No primary upgrade, merge, paid resource or deployment. Synthetic local/hosted evidence is not production acceptance. [Roadmap](docs/PRODUCTION_ROADMAP.md) separates source capabilities from acceptance.
