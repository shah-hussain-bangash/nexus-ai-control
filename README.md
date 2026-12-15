# NEXUS AI Control

**A governed execution control plane for one inspectable procurement workflow.** Authenticated requester → policy evaluation → independent approval → durable queue → current-authority checks → receiver acknowledgement and audit. Uncertain effects wait for authoritative original-operation reconciliation.

Assessed product **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, schema 12/console0.16.2. [All 11 successful hosted jobs](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/49277467252) · [Source, dependencies, images and skips](docs/RELEASE_EVIDENCE_MAP_2026_12_14_APPROVAL_EXPIRY.md) · [Remaining gates](docs/RELEASE_REVIEW_STATUS_2026_12_14_APPROVAL_EXPIRY.md) · [Case study](docs/case-study/NEXUS_AI_CONTROL_CASE_STUDY.md).

![Expired purchase guidance in the production-built UI](docs/evidence/expiry-guidance-6a9e50b-captures-2026-12-14/expired-1440-light-evidence.png)

## One governed workflow

Requester → supplier lookup → independent workflow review → purchase policy evaluation → independent exact-request approval → queued worker → verified acknowledgement and audit. Dispatch rechecks current requester/reviewer eligibility, fingerprint, policy, permission/tool version, destination and expiry. Earlier completed steps remain recorded if later work is rejected/cancelled. Expired approvals now explain that a still-needed purchase requires a new governed request and independent review; old approval decisions and notes are disabled.

A durable SQL outbox keeps intent, approval, claims and audit inspectable. A separate worker fences stale completion. Strict receipt parsing distinguishes verified effects from uncertain responses. Remote deduplication and authoritative original-operation lookup are receiver-contract obligations; SQL state cannot guarantee universal exactly-once external purchases. React/TypeScript exposes requester/reviewer/operator states; FastAPI enforces workspace/environment/document access. SQLite is the bounded local default; PostgreSQL, OPA and fixed HTTPS Business v1 have separate tested scopes. [Architecture](docs/ENTERPRISE_ARCHITECTURE.md) · [Incident runbook](docs/operations/governed-execution-incident-runbook.md).

## Evidence and trade-offs

- [Expiry guidance fix](docs/acceptance/EXPIRED_APPROVAL_GUIDANCE_2026_12_14.md):four final-source local cases plus one overlapping capture repeat pass at 390/1440 light/dark, zero attempts/business calls and one expiry audit per action. Targeted text contrast passes; full accessibility remains pending. The prior blank-panel interpretation is withdrawn after raw pixel comparison. Eight selected captures have a 14-asset receipt; original files are retained unchanged.
- [Hosted regressions and fresh images](docs/RELEASE_EVIDENCE_MAP_2026_12_14_APPROVAL_EXPIRY.md):all 11 jobs pass, including all 12 purchase-control cases; frontend Node 22/24 each 219. Exact Python/PostgreSQL/Windows/browser counts/skips and source guards retained; overlapping suites are not unique operations. Default **{"High": 58, "Low": 14, "Medium": 68, "Negligible": 55}** and experimental **{"Low": 6, "Medium": 187}** remain **HOLD**, all findings OPEN, no suppression/accepted VEX/risk. Each has a new source-bound receipt/SBOM/scan/scanner/database/date. Passing a Critical-only policy does not grant adoption.
- [Current-source HTTPS recovery](docs/acceptance/LOOPBACK_HTTPS_RECOVERY_2026_12_15.md):eight fresh passes with one existing warning. A governed lost-response purchase retains one stored effect and recovers by lookup; duplicate/conflicting receiver keys and six deterministic stale-worker cases have separate scopes. This is local synthetic evidence, not customer or production acceptance.
- [Earlier e2835ac operator warning/recovery](docs/acceptance/OPERATOR_RECONCILIATION_2026_12_14.md),[loopback HTTPS recovery](docs/acceptance/LOOPBACK_HTTPS_RECOVERY_2026_12_14.md),[fixture-only document controls](docs/acceptance/AI_FIXTURE_REPLAY_2026_12_14.md) and [vendor tables](docs/acceptance/DEFAULT_HIGH_VENDOR_REVIEW_2026_12_14.md) keep executed source/scopes. Their images/scans and local campaigns are not reassigned as current-source proof.
- [Current-source encrypted recovery](docs/acceptance/ENCRYPTED_PROCUREMENT_RECOVERY_2026_12_15.md): three fresh passes; approved queue resumes once, revoked reviewer produces no receiver effect and committed unknown recovers GET-only. Wrong-key/no-overwrite and stored effect/audit/source preservation checks pass. Component timings are not production RPO/RTO or arbitrary older-snapshot safety.
- [Current-source local restart](docs/acceptance/SAME_STATE_SERVICE_RESTART_2026_12_15.md): two fresh passes preserve completed purchase and pending approval across orderly launcher stop/start. Four owned process lifetimes stop cleanly; stub frontend/HTTP/MockBusiness scope, not in-flight crash or production recovery.
- [Current-source bounded bursts](docs/acceptance/APPROVED_PURCHASE_BURST_2026_12_15.md): two fresh cases at 8 approved requests/2 worker threads and 16/4. Exact stored effects/audit pass; one committed lost response per batch recovers by lookup without another write. In-process MockTransport timings are not representative capacity/SLO or final-verified throughput.
- [Earlier e15a012 operations](docs/RELEASE_REVIEW_STATUS_2026_12_14.md) retain setup, encrypted recovery, worker/lifecycle, restart and bounded burst observations; not new capacity/SLO/RPO/RTO evidence.
- [Six actual English–Arabic outputs](docs/acceptance/AI_REPLAY_ACCEPTANCE_2026_12_12.md) stay at 1d45433, separate from canned fixtures. Independent reference/answer review stays pending by user decision; no invented labels, quality scores or new model run.

## Run in a fresh local workspace

Use Git, Python 3.14 and Node 22/24 on Windows; CI also covers Python 3.12. This unmerged draft initializes synthetic schema 12 state in a separate directory.

```powershell
git clone https://github.com/shah-hussain-bangash/nexus-ai-control.git nexus-procurement-demo
cd nexus-procurement-demo
git checkout --detach 6a9e50b14fcffe078f38d75bd3813ed90d6a4b44
py -3.14 -m venv .venv
npm.cmd run setup
npm.cmd start
```

Use the loopback URL and generated password printed by setup. Demo accounts are separate synthetic identities, not real organizational IdP/MFA acceptance. Keep the launcher open; Ctrl+C stops its owned API/worker. No paid model key/customer adapter is needed. [Workflow walkthrough](docs/FLAGSHIP_PURCHASE_WORKFLOW.md). [Fresh current-source setup](docs/acceptance/FRESH_LOCAL_SETUP_2026_12_15.md) passes in a separate local clone with new dependencies/build/schema-12 state and an in-process independent-approval smoke. It does not rerun the full browser journey under that new installation; the separate OS-launcher evidence keeps its own scope.

## Release decisions

Maintainer review of [draft PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120) is the next decision. [Current handoff](docs/RELEASE_REVIEW_HANDOFF_2026_12_15.md) pins the coherent 6a9e50b candidate, PR preservation, evidence inventory and conditional older-PR dispositions. The [e2835ac handoff](docs/RELEASE_REVIEW_HANDOFF_2026_12_14.md) remains historical. Both app/security reviews stay drafts. Both image adoption holds, qualified security/supported-remediation/native provenance, full accessibility, independent bilingual, representative operations and authorized customer/IdP/managed-secret/cloud/production gates remain pending.

The 216-function catalogue is design scope, not 216 delivered services; the [generated roadmap](docs/PRODUCTION_ROADMAP.md) separates implementation from acceptance. Testing stays archived with its NEXUS-only proposal in app docs. Cloud/MLOps/System Design drafts remain local. Primary installation/schema/state/settings/credentials/services unchanged. No merge, primary upgrade, paid resource or deployment. Synthetic local/hosted verification is not production acceptance.

[Raw-pixel correction](docs/acceptance/REVIEW_PANEL_PIXEL_CORRECTION_2026_12_14.md): both previously misread panels match their accepted counterparts exactly. Twelve fresh local cases pass; all 36 heading observations contain text pixels. This is an evidence correction, not a product rendering fix or full accessibility acceptance.

## Current-source keyboard campaign — 14 December

[Current-source keyboard workflow and recovery](docs/acceptance/KEYBOARD_WORKFLOW_2026_12_14.md): 14 workflow cases and 4 separate helper controls passed, zero final failures/errors/skips/warnings. Four complete five-checkpoint journeys, six workflow/purchase rejection or pending-cancellation routes, and four separate direct-action operator recovery cases. App-managed focus plus page.keyboard input, static/runtime helper guards, 12 modal checks/12 selected AX snapshots/28 empty datetime focus samples; not human/screen-reader/full accessibility acceptance. Initial 1 pass/1failure retained:use Latest requests by keyboard to refresh saved execution history. No product/build/CI/image/model change; both images HOLD.

## Current-image vendor evidence — 15 December

[15 December current-image vendor review](docs/acceptance/DEFAULT_HIGH_VENDOR_REVIEW_2026_12_15.md) fetched/parsed 17 official tables and joined 58 High matches across 21 binary packages/7 source mappings to 6a9e50b default receipt 7ee1d627… and its frozen 14 December scan/SBOM. All matching version strings remain listed vulnerable; no selected Trixie fixed row. Ten explicit sourceVersion rows,48 binary-version fallbacks,4 util-linux source-name fallbacks. Target rows/policy unchanged versus 14 December e2835ac,12 raw HTML hashes changed. APT/new exact-image execution NOT_RUN; native/supported-remediation review PENDING. No new build/scan, experimental vendor review, suppression/risk acceptance or production acceptance; both images HOLD.

## Coherent current review handoff — 15 December

[Current candidate review handoff](docs/RELEASE_REVIEW_HANDOFF_2026_12_15.md) pins 6a9e50b source/tree/schema/dependencies, distinct image/scan identities, fresh PR/CI metadata and 169 retained file hashes. Three stack heads and canonical PR119 guard/test are preserved; existing current Python 3.14 report binds 2 original plus 11 extended revalidation cases. Current/historical CI remain separate; roadmap matches source with production_ready=false. Recommend older-PR supersession only after maintainer preservation/scope review. Both images HOLD and independent/manual/external gates remain; no new runtime/CI/image/model run, merge or adoption.
