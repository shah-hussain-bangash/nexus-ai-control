# NEXUS AI Control

**A governed execution control plane for one inspectable procurement workflow.** Authenticated requester → policy → independent approval → durable queue → current-authority dispatch → receiver acknowledgement → audit. An uncertain purchase waits for authoritative lookup of its original operation.

Assessed product **803f7fdd43eeca3b5c345f15d3b7f9fc6a8750be**, schema **12** / console **0.16.2**. [Reviewer entry point](docs/RELEASE_CANDIDATE_2026_12_16.md) · [Offline evidence check](https://github.com/shah-hussain-bangash/ai-security-governance/blob/107b11e2009350eed0a0218ca1614b1931a583e5/projects/nexus-ai-control/evidence/review-entrypoints-803f7fd-2026-12-16/README.md) · [Verified acceptance and exact CI/images](docs/acceptance/DISPATCH_CUTOFF_2026_12_16.md) · [Case study](docs/case-study/NEXUS_AI_CONTROL_CASE_STUDY.md). Both images HOLD; draft review, no production acceptance.

![Independent review of an exact synthetic purchase](docs/evidence/dispatch-cutoff-803f7fd-captures-2026-12-16/keyboard-route-1440-light-business-review.png)

## One business workflow

Requester → supplier lookup → independent workflow review → purchase policy evaluation → independent exact-purchase approval → queued worker → verified receipt and audit. Dispatch rechecks current requester/reviewer eligibility, request fingerprint, policy, permission/tool version, destination and expiry. Rejected, revoked, changed, expired and cancelled requests cannot reuse approval to dispatch. Earlier completed steps remain inspectable.

FastAPI enforces workspace/environment/document authority; React/TypeScript presents requester, reviewer and operator states. A SQL outbox stores intent, approval, claims and audit; the separate worker fences stale completion. Strict receipts distinguish verified effects from unknown outcomes. Receiver idempotency and authoritative status lookup are adapter-contract obligations; local SQL cannot guarantee universal exactly-once remote purchases. SQLite is the bounded local default; PostgreSQL, OPA and fixed HTTPS Business v1 retain separate scopes. [Architecture](docs/ENTERPRISE_ARCHITECTURE.md) · [walkthrough](docs/FLAGSHIP_PURCHASE_WORKFLOW.md) · [incident runbook](docs/operations/governed-execution-incident-runbook.md).

## Verified change and trade-offs

A real PostgreSQL test exposed reviewer revocation committing after eligibility validation but before dispatch commit. The worker now shares the workspace admission fence used by authenticated human writes through that commit. Revocation before claim blocks execution; revocation arriving while dispatch holds admission waits; revocation after the committed cutoff cannot undo the authorized invocation. This trades same-workspace write concurrency for an explicit authority boundary; representative contention/capacity remains unmeasured. The connector call stays outside the transaction.

| Evidence at 803f7fd | Observed | Boundary |
| --- | --- | --- |
| Hosted CI |11 successful jobs; Python 3.12/3.14 each 2768 passed/22 skipped; browser 86; frontend 219 each |Exact source/skip/receipt records; suites overlap |
| Dispatch authority |3 fixed PostgreSQL cases and 25 SQLite cases pass; old-source 1 pass / 1 failure retained |Current eligibility fenced through dispatch commit; same-workspace contention trade-off |
| Production-built UI |14 keyboard cases plus 4 supplemental stale-command cases; eight original inspected captures |Controlled schedules and retained failures; full human accessibility pending |
| Receiver and worker recovery |TLS 8, one abrupt worker-loss case and one recorded-unknown graceful restart case |Separate scopes; actual POST 1 / GET 1 and one effect in abrupt-loss case, not universal exactly-once |
| Bounded operations |Encrypted recovery 3, restart 2, approved burst 2, fresh setup 8 command stages |Synthetic/quiesced/in-process scopes and measured limits remain explicit |
| Recorded source-bound images |Default 58 High/68 Medium/14 Low/55 Negligible/2 Unknown; experimental 184 Medium/6 Low |Both HOLD, all findings OPEN; original scanner/DB/date/native limits preserved |
| Document-backed AI |6 actual calls/36 pipeline controls; separate 6 canned dispatches/35 controls |Source/ACL/abstention controls, not independent semantic quality acceptance |

[Complete reports, retained failures, warnings, skips and measurement scope](docs/acceptance/DISPATCH_CUTOFF_2026_12_16.md) bind the same product source. The images were rebuilt/scanned for the assessed source; this consolidation does not rebuild them. Older-source scans remain historical. The earlier blank-panel interpretation remains withdrawn after pixel comparison; no rendering fix is claimed. The 216-function catalogue is design scope, not 216 delivered services.

## Document-backed AI boundary

Authorized retrieval returns document/version/chunk/text hashes and source-linked answers. Missing-source requests stop before inference; deleting a source withholds saved answers/citations. Actual Qwen2.5:3b calls use the existing local service; fixture outputs are separate. Frozen English–Arabic cases are developer-authored, not independently reviewed references. Grounding, citation correctness, model refusal and language quality remain NOT MEASURED; independent review stays pending by user decision. Model output does not approve purchases or automatically bind citations into a purchase fingerprint.

## Run in a fresh workspace

Use Git, Python 3.14 and Node 22/24 on Windows; hosted CI also covers Python 3.12. This draft initializes synthetic schema 12 state in a new directory.

```powershell
git clone https://github.com/shah-hussain-bangash/nexus-ai-control.git nexus-procurement-demo
cd nexus-procurement-demo
git checkout --detach 803f7fdd43eeca3b5c345f15d3b7f9fc6a8750be
py -3.14 -m venv .venv
npm.cmd run setup
npm.cmd start
```

Use the loopback URL and generated password printed by setup. Demo accounts are synthetic, not real organizational IdP/MFA acceptance. Keep the launcher open; Ctrl+C stops its owned API/worker. No paid model key/customer adapter is needed. For an uncertain purchase, use operator reconciliation; never resubmit to discover the outcome. Refresh saved request rows and close/reopen already-open details after another actor changes a request. A recovered row can leave the Outcome unknown filter; use All outcomes and its reference.

## Release decisions

Maintainer preservation/scope review of [draft PR #120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120) with [security PR #2](https://github.com/shah-hussain-bangash/ai-security-governance/pull/2) is next. The [current release](docs/RELEASE_CANDIDATE_2026_12_16.md) records conditional supersession of PR #115/116/118/119; none merged/closed. Both image adoption holds, supported remediation/native provenance, independent bilingual review, full human accessibility, representative operations/key custody and authorized customer/real-IdP/managed-secret/cloud/production acceptance remain pending.

Testing remains archived with its NEXUS-only proposal in app docs; Cloud/MLOps and System Design drafts stay local. Primary workspace/schema/state/credentials/settings/services are preserved. No primary upgrade, merge, paid resource or deployment. Synthetic local/hosted evidence is not production acceptance. [Roadmap](docs/PRODUCTION_ROADMAP.md) separates source capabilities from acceptance.
