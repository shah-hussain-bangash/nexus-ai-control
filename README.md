# NEXUS AI Control

**A governed execution control plane for one inspectable procurement workflow.** Authenticated request → policy → independent approval → durable queue → current-authority dispatch → receiver acknowledgement and audit. An uncertain purchase waits for authoritative original-operation lookup.

Assessed product **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, schema **12** / console **0.16.2**. [Review handoff](docs/RELEASE_REVIEW_HANDOFF_2026_12_15.md) · [Source/CI/images](docs/RELEASE_EVIDENCE_MAP_2026_12_14_APPROVAL_EXPIRY.md) · [Case study](docs/case-study/NEXUS_AI_CONTROL_CASE_STUDY.md). Draft review, both images **HOLD**, no production acceptance.

![Expired purchase guidance in the production-built UI](docs/evidence/expiry-guidance-6a9e50b-captures-2026-12-14/expired-1440-light-evidence.png)

## Workflow and architecture decisions

Requester → supplier lookup → independent workflow review → purchase policy evaluation → independent exact-request approval → queued worker → verified receipt and audit. Dispatch rechecks current requester/reviewer eligibility, fingerprint, policy, permission/tool version, destination and expiry. Denied, cancelled and expired work cannot use a previous approval to execute; completed earlier steps remain inspectable. A still-needed expired purchase needs a new governed request and independent review.

FastAPI enforces workspace/environment/document authority; React/TypeScript presents requester, reviewer and operator states. A SQL outbox persists intent, approvals, claims and audit, while a separate worker fences stale completion. Strict receipts distinguish verified effects from unknown outcomes. Receiver deduplication and authoritative lookup are explicit adapter-contract obligations; local SQL cannot guarantee universal exactly-once external purchases. SQLite is the bounded local default; PostgreSQL, OPA and fixed HTTPS Business v1 have separate tested scopes. [Architecture](docs/ENTERPRISE_ARCHITECTURE.md) · [Workflow walkthrough](docs/FLAGSHIP_PURCHASE_WORKFLOW.md) · [Incident runbook](docs/operations/governed-execution-incident-runbook.md).

## Verified evidence and limits

| Evidence | What was observed | Limit |
| --- | --- | --- |
| [Hosted CI](docs/RELEASE_EVIDENCE_MAP_2026_12_14_APPROVAL_EXPIRY.md) | 11 successful jobs, including browser 86 and frontend 219 per Node version | Retained reports/source guards; suites overlap and skip reasons remain visible |
| [Keyboard journeys](docs/acceptance/KEYBOARD_WORKFLOW_2026_12_14.md) and [expiry guidance](docs/acceptance/EXPIRED_APPROVAL_GUIDANCE_2026_12_14.md) | Complete/stopped/recovered routes and terminal-state guidance in production-built UI | Automated prerequisites, not human/screen-reader/full accessibility acceptance |
| [HTTPS recovery](docs/acceptance/LOOPBACK_HTTPS_RECOVERY_2026_12_15.md) | Eight passes; governed commit/lost-response recovers one stored purchase by lookup with audit continuity | Duplicate/conflict and six stale-worker cases are separate. [Two SQLite reconciliation-ordering cases](docs/acceptance/RECONCILIATION_SERIALIZATION_2026_12_16.md) preserve receipt/audit; two initial scheduler failures retained, no race fix claimed |
| [Encrypted copies](docs/acceptance/ENCRYPTED_PROCUREMENT_RECOVERY_2026_12_15.md) and [local restart](docs/acceptance/SAME_STATE_SERVICE_RESTART_2026_12_15.md) | Three copy-recovery cases and two same-state launcher cases pass | MockTransport copy recovery versus local HTTP/stub-UI restart; no arbitrary snapshot/cutover/in-flight crash proof |
| [Bounded bursts](docs/acceptance/APPROVED_PURCHASE_BURST_2026_12_15.md) | Two cases: 8 approved requests/2 worker threads and 16/4, exact stored effects/receipts/audit | In-process MockTransport; queue-drain and reconciliation phases separated, not production capacity/SLO |
| [Fresh setup](docs/acceptance/FRESH_LOCAL_SETUP_2026_12_15.md) | Eight command stages pass; new dependency tree/build/schema 12 init, independent-approval smoke; 14 assets match | Local source clone, not fresh GitHub download or full browser rerun; not eight pytest cases |
| [Image/vendor review](docs/acceptance/DEFAULT_HIGH_VENDOR_REVIEW_2026_12_16.md) | Default 58 High/68 Medium/14 Low/55 Negligible; experimental 187 Medium/6 Low | Both HOLD/all findings OPEN; 16 December vendor rows show no selected Trixie fix. Docker reachable; recorded default image identities not found in active context, APT/exact-image checks unperformed |

[The consolidated inventory](https://github.com/shah-hussain-bangash/ai-security-governance/tree/c26e36c39bea1a2261492db83cdd22b5a55fef12/projects/nexus-ai-control/evidence/review-entrypoints-6a9e50b-2026-12-15) verifies 213 selected file hashes across ten pinned packets, including 13 historical handoff hashes. It is unsigned consistency evidence, not 213 tests or independent acceptance. Detailed failures/skips/warnings and measurement scopes remain in the linked records. The earlier blank-panel interpretation is [withdrawn after saved-pixel comparison](docs/acceptance/REVIEW_PANEL_PIXEL_CORRECTION_2026_12_14.md); no rendering or wait fix is claimed. Current-source screenshots retain their asset receipts; none was recaptured by this documentation edit.

## Document-backed AI evaluation

[Six actual English–Arabic outputs](docs/acceptance/AI_REPLAY_ACCEPTANCE_2026_12_12.md) retain source 1d45433, separate from [fixture-only retrieval/source/provider controls](docs/acceptance/AI_FIXTURE_REPLAY_2026_12_14.md) at e2835ac. Authorized retrieval, source-linked output and application abstention have scoped evidence; semantic grounding, refusal, citation correctness and language quality are not independently graded. Qualified reference/answer review stays pending by user decision. No invented labels or quality scores, and no new model run in this consolidation.

## Run in a fresh local workspace

Use Git, Python 3.14 and Node 22/24 on Windows; hosted CI also covers Python 3.12. This unmerged draft initializes synthetic schema 12 state in a new directory.

```powershell
git clone https://github.com/shah-hussain-bangash/nexus-ai-control.git nexus-procurement-demo
cd nexus-procurement-demo
git checkout --detach 6a9e50b14fcffe078f38d75bd3813ed90d6a4b44
py -3.14 -m venv .venv
npm.cmd run setup
npm.cmd start
```

Use the loopback URL and generated password printed by setup. Demo accounts are synthetic, not real organizational IdP/MFA acceptance. Keep the launcher open; Ctrl+C stops its owned API/worker. No paid model key/customer adapter is needed. The fresh-install smoke and separate OS-launcher restart have their own recorded environments; equal frontend assets do not mean the full UI was rerun under the new backend installation. For an uncertain purchase, use operator reconciliation. Latest requests refreshes saved rows and retains filters; opening a row fetches current detail. Close/reopen already-open details after another actor changes the request. A recovered row can leave Outcome unknown: use All outcomes and its reference. Never resubmit to discover an outcome. [Freshness contract and source-review limits](docs/acceptance/HISTORY_REFRESH_REVIEW_2026_12_15.md).

## Release decisions

Maintainer preservation/scope review of [draft PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120), with [security evidence PR2](https://github.com/shah-hussain-bangash/ai-security-governance/pull/2), is the next decision. The handoff records conditional disposition of overlapping PR115/116/118/119. Nothing has been merged or closed. [Open gates](docs/RELEASE_REVIEW_STATUS_2026_12_14_APPROVAL_EXPIRY.md) include both image adoption holds, supported remediation/native security review, independent bilingual review, full human accessibility, representative operations/key custody and authorized customer/real-IdP/managed-secret/cloud/production acceptance.

[Exact-image handoff limit and proposal](docs/operations/IMAGE_HANDOFF_REVIEW_2026_12_16.md): the selected CI artifacts retain reports rather than runnable image layers. The locally missing recorded image cannot be reconstructed from those reports; a new build requires fresh image evidence. A bounded opt-in archive proposal is documented for maintainer/quota review and is not enabled.

The 216-function catalogue is design scope, not 216 delivered services. [Roadmap](docs/PRODUCTION_ROADMAP.md) separates implementation from acceptance. Testing stays archived with its NEXUS-only proposal in app docs; Cloud/MLOps and System Design drafts stay local. Primary installation/schema/state/settings/credentials/services are preserved. No primary upgrade, paid resource or deployment. Synthetic local/hosted evidence is not production acceptance.
