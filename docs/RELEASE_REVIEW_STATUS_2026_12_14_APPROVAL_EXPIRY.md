# Current procurement candidate review status

Assessed product **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, tree **64aa045abbedf0624efa37441db7382c0135002f**, schema 12/console0.16.2. [Source/CI/images](RELEASE_EVIDENCE_MAP_2026_12_14_APPROVAL_EXPIRY.md) · [Expiry UI acceptance scope](acceptance/EXPIRED_APPROVAL_GUIDANCE_2026_12_14.md) · [Prior e2835ac ledger](RELEASE_REVIEW_STATUS_2026_12_14_OPERATOR_WARNING.md).

All 11 hosted jobs succeed; exact raw report counts/skips, source guards and 7 archive hashes are in the map. Four final-source local expiry cases and one overlapping capture repeat pass;219 frontend/build pass. Initial missing-copy regression 1 failed; intermediate 12 passes are separate from final-source results. Expired requests have 0 attempts/calls and 1 expiry audit. Guidance/disabled-note defect is fixed under this scope; full usability/accessibility acceptance is not closed.

| Gate | Status |
| --- | --- |
| Coherent candidate review | PENDING: review PR120 before conditional older-PR supersession; no merge/close |
| Default image | HOLD: {"High": 58, "Low": 14, "Medium": 68, "Negligible": 55}; all findings OPEN |
| Experimental image | HOLD: {"Low": 6, "Medium": 187}; separate candidate, not accepted replacement |
| Supported fixes/native provenance | PENDING: [15 December current-image vendor review](acceptance/DEFAULT_HIGH_VENDOR_REVIEW_2026_12_15.md) identifies no selected Trixie fixed row; configured APT/new image execution NOT_RUN and independent source/compiler/header/applicability still pending |
| Prior blank-panel report | WITHDRAWN AS UNSUPPORTED: saved full panel pixels match accepted counterparts exactly; [correction](acceptance/REVIEW_PANEL_PIXEL_CORRECTION_2026_12_14.md). No product defect/wait fix demonstrated; full accessibility still pending |
| Full accessibility | PENDING:actual screen-reader/full keyboard/focus/device/RTL/zoom and full contrast review; targeted text checks are bounded |
| Independent English–Arabic review | PENDING by user decision; historical actual outputs stay at 1d45433, no new calls/labels/quality scores |
| Representative operations | PENDING:old e15a012 setup/backup/restart/bursts retain source/scopes; not new representative capacity/SLO/RPO/RTO |
| Customer/real IdP/managed-secret/cloud/production | PENDING / NOT_PERFORMED:separate access and authorization required |

Both draft reviews and main branches remain unmerged; primary state/schema/settings/credentials/services preserved. Testing stays archived with NEXUS-only local proposal; other-project drafts remain local. The 216-function catalogue is design scope. No suppression/risk acceptance, primary upgrade, paid resource or deployment. Synthetic local/hosted acceptance is not production acceptance.

## Current-source keyboard campaign — 14 December

[Current-source keyboard workflow and recovery](acceptance/KEYBOARD_WORKFLOW_2026_12_14.md): 14 workflow cases and 4 separate helper controls passed, zero final failures/errors/skips/warnings. Four complete five-checkpoint journeys, six workflow/purchase rejection or pending-cancellation routes, and four separate direct-action operator recovery cases. App-managed focus plus page.keyboard input, static/runtime helper guards, 12 modal checks/12 selected AX snapshots/28 empty datetime focus samples; not human/screen-reader/full accessibility acceptance. Initial 1 pass/1failure retained:use Latest requests by keyboard to refresh saved execution history. No product/build/CI/image/model change; both images HOLD.

## Current-image vendor evidence — 15 December

[15 December current-image vendor review](acceptance/DEFAULT_HIGH_VENDOR_REVIEW_2026_12_15.md) fetched/parsed 17 official tables and joined 58 High matches across 21 binary packages/7 source mappings to 6a9e50b default receipt 7ee1d627… and its frozen 14 December scan/SBOM. All matching version strings remain listed vulnerable; no selected Trixie fixed row. Ten explicit sourceVersion rows,48 binary-version fallbacks,4 util-linux source-name fallbacks. Target rows/policy unchanged versus 14 December e2835ac,12 raw HTML hashes changed. APT/new exact-image execution NOT_RUN; native/supported-remediation review PENDING. No new build/scan, experimental vendor review, suppression/risk acceptance or production acceptance; both images HOLD.

## Coherent current review handoff — 15 December

[Current candidate review handoff](RELEASE_REVIEW_HANDOFF_2026_12_15.md) pins 6a9e50b source/tree/schema/dependencies, distinct image/scan identities, fresh PR/CI metadata and 169 retained file hashes. Three stack heads and canonical PR119 guard/test are preserved; existing current Python 3.14 report binds 2 original plus 11 extended revalidation cases. Current/historical CI remain separate; roadmap matches source with production_ready=false. Recommend older-PR supersession only after maintainer preservation/scope review. Both images HOLD and independent/manual/external gates remain; no new runtime/CI/image/model run, merge or adoption.

## Current-source HTTPS recovery replay — 15 December

Fresh unchanged-protocol replay at **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**: [eight cases passed](acceptance/LOOPBACK_HTTPS_RECOVERY_2026_12_15.md), zero failures/errors/skips, one existing TestClient warning. Governed authenticated real loopback HTTPS purchase commits then loses its response; reconciliation uses POST1/GET1 and preserves one stored receiver effect, original receipt, fingerprint and audit IDs. Separate receiver-key protocol intentionally sends POST3/GET1; six separate in-process stale-worker cases force a disposable lease expiry and fence late success/timeout/rejection. Suite **5.744s** / runner **7.802s** includes fixtures/teardown, not wire latency, capacity/SLO or a performance comparison. Ephemeral keys/state removed. No product/dependency change, new CI/image/scan/model/OS restart or customer/production acceptance; both image holds and independent gates remain.

## Current-source encrypted-copy recovery — 15 December

[Three fresh encrypted-copy procurement cases](acceptance/ENCRYPTED_PROCUREMENT_RECOVERY_2026_12_15.md) passed at **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, zero failures/errors/skips and one existing TestClient warning. Approved queue resumes to one stored purchase; restored reviewer revocation blocks with zero adapter calls/effects; committed unknown uses GET only with original receiver rows unchanged. Wrong-key/no-destination, no-overwrite, exact receipt/arguments, original audit IDs and source/archive preservation are asserted. Suite **3.929s** / runner **5.484s** includes fixture overhead; per-phase timings are component observations, not downtime/capacity/SLO/RPO/RTO. Disposable encrypted archives, plaintext copies/databases and key state removed. Separate in-process API/MockTransport/synchronous-worker scope, not OS restart, real TLS, arbitrary older-snapshot safety, key custody or customer/production acceptance. No product/dependency/new CI/image/model change; both image holds and independent gates remain.

## Current-source same-state local restart — 15 December

[Two fresh same-state local launcher restart cases](acceptance/SAME_STATE_SERVICE_RESTART_2026_12_15.md) passed at **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, zero failures/errors/skips and one existing TestClient warning. A completed purchase retains its exact MockBusiness result and full action audit without redispatch; pending approval retains ID/version/hash/audit and still denies self-approval before independent review yields one purchase. Four hidden owned console lifetimes each hold four process identities, observe zero held survivors/closed ports and launcher exit 130. Suite **21.100s** / runner **21.830s** includes fixtures/polling/teardown, not downtime/capacity/SLO/RPO/RTO. Same disposable SQLite/settings, stub frontend and real loopback HTTP; no backup/restore, abrupt/in-flight crash, independent external receiver, production-built UI or production acceptance. Fixtures removed; no product/dependency/new CI/image/model change. Both image holds and independent gates remain.

## Current-source bounded approved-purchase burst — 15 December

[Two fresh frozen bounded burst cases](acceptance/APPROVED_PURCHASE_BURST_2026_12_15.md) passed at **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, zero failures/errors/skips and one existing TestClient warning. 8 approved requests/2 worker threads and 16/4 yield 24 exact stored synthetic purchases/receipts with one attempt/POST per action and audit assertions. Each batch commits one lost-response purchase and recovers by one GET, without another write. Worker phases **0.170272s / 0.405022s** end with one outcome unknown, not final-verified throughput; separate reconciliation **18.491ms / 34.270ms**. Suite **2.865s** / runner **3.620s** includes fixtures. Serial API admission/review then in-process worker threads/MockTransport, not real network/OS workers, arrival-rate/soak/resource-ceiling, representative capacity/SLO/RPO/RTO or production acceptance. Fixtures removed; no product/dependency/new CI/image/model change. Both image holds and independent gates remain.
