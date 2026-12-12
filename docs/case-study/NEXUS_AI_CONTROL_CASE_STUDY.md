# NEXUS AI Control: governed procurement case study

Shah Hussain Bangash · [Draft application PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120)

The problem is preserving decision authority while executing a purchase and recovering an uncertain remote effect. A typed synthetic USD 12,500 purchase crosses authenticated requester, policy, independent exact-request approval, queued worker, receiver acknowledgement and audit boundaries. Model output neither approves the purchase nor automatically enters its approval fingerprint.

Assessed application **7d9b010ccf1f366c03af475cf9291d08a00dfe60**, schema 12, console 0.16.2. [All eleven CI jobs](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48946709803) · [Source/image/skip evidence](../RELEASE_EVIDENCE_MAP_2026_12_12_PROCUREMENT_REFLOW.md) · [Raw packet](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5d44c15716dfa23848a285c042627f99d0fa3b85/projects/nexus-ai-control/evidence/procurement-reflow-7d9b010-2026-12-12/README.md). Hosted checkout e226bd7d9f16a07a907b707f507bb01cfdc35dc3 has the same tree as the assessed source; later documentation commits are not newly tested images.

## Business behavior and architecture

The default UI creates five checkpoints: input validation, supplier lookup, independent workflow review, governed purchase and output. The exact purchase separately requires business approval. Worker dispatch rechecks current requester/reviewer eligibility, fingerprint, policy, scoped permission/tool version, destination and expiry. Revocation after the dispatch cutoff cannot undo a sent effect.

FastAPI records a small durable SQL outbox and audit; a separate worker claims work and fences stale completion. React/TypeScript exposes requester, reviewer and operator states. SQLite is the bounded local default; PostgreSQL/OPA/fixed HTTPS Business v1 adapter have separately tested scopes. Receiver-side idempotency and authoritative lookup are obligations of the remote contract. A lost or ambiguous response remains uncertain and is not automatically posted again; no universal exactly-once guarantee.

## Current usability fix and observed verification

The 320px test exposed two defects: the supplier checkbox's full-width text-input styling added 4px form overflow, and purchase-review buttons forced a 280px dialog to 310px scroll width. Scoped checkbox sizing plus wrapping/shrinkable review layout removes both. Four checkbox keyboard/reflow cases and four added 320px rejection combinations are now in the 76-case hosted browser suite. Policy/action logic and backend runtime stay unchanged.

Four local checkbox controls, two complete 320px journeys, four 390/1440px completions and four 320px rejections pass: 14 final cases. The completed workflows verify separate reviewer, exact payload, five completed checkpoints, one supplier result, one purchase attempt/result and two actual stored mock calls/audit. Rejections retain supplier lookup and no purchase attempt/result. Natural OS workers and read-only SQL are used; no forced clocks, direct admission API fixtures or worker-function calls in these journeys. Source-built CI images are separately assessed, not the rendered local screenshot artifact.

![Current complete procurement](../evidence/procurement-reflow-7d9b010-completion-captures-2026-12-12/complete-1440-dark-final.png)

Two 320px three-dialog checks record 288 Tab/Shift+Tab events, six layouts, 28 selected AX role/name matches and 14 native focus samples. Current 58 captures have source/asset receipts; six selected final views retain scroll limits. Actual zoom/device/screen-reader, full visual focus/contrast and independent accessibility acceptance remain pending. Five failed preparation/control reports and a passing precursor are retained, including the label-locator correction; they are not erased or summed into final passes.

## Fresh security evidence and remaining decisions

Default image retains 58 High/68 Medium/12 Low/55 Negligible findings. Experimental image has 187 Medium/6 Low with the 12 December database: package identities unchanged, two tar match removals and one Perl addition. Vendor tar fixed strings match already-recorded versions; added Perl CVE has vendor CVSS 7.5 while raw scanner severity is Medium. Three GCC vendor/scanner proposals still match the current raw scan and remain unaccepted. No suppression, accepted VEX, waiver or finding closure. Both image paths HOLD.

Fresh default package/file/startup facts and selected experimental native-byte correlations retain bounded coverage and original cryptographic dates. Presence, version strings, imported paths or probe-imposed privileges do not establish API reachability, effective compiler/header inputs, deploy-time posture or independent risk acceptance. [Complete identities and limits](../RELEASE_EVIDENCE_MAP_2026_12_12_PROCUREMENT_REFLOW.md).

The earlier 1d45433 model/recovery/workload evidence remains source-bound: six actual English–Arabic outputs with unfilled independent review worksheets; three encrypted purchase-copy cases; bounded approved bursts at 8/2 and 16/4. Backend/build byte compatibility is documented, but those measurements were not rerun for this whole candidate and do not establish representative quality, latency/capacity, old-snapshot safety, cutover or RPO/RTO.

Qualified security/native review and supported remediation; independent English–Arabic references/answers; full accessibility; and authorized customer sandbox/real IdP/managed-secret/cloud/production acceptance remain pending. The 216-function catalogue is design scope, not 216 delivered services. Earlier PR 115/116/118 ancestry and separate PR 119 guard/test port are preserved; recommend superseding older overlaps after review, not merging now. Testing stays archived with the NEXUS-only proposal here; Cloud/MLOps and System Design drafts remain local. No main/primary upgrade, paid resource or deployment. Synthetic acceptance is not production acceptance.

## Additional keyboard-input completion evidence — 12 December 2026

[Two current-source routes from local sign-in/navigation through both approvals and completion](../acceptance/COMPLETE_KEYBOARD_ROUTE_2026_12_12.md) pass in light/dark at 320px. Product source `7d9b010ccf1f366c03af475cf9291d08a00dfe60`, existing CI/images and their dates remain unchanged. The initial one-pass/one-failure probe and 16 new captures retain explicit readiness/visual limitations; no full human keyboard, screen-reader, independent or production acceptance. Earlier measurements and receipts retain their original publication hashes.

## Outcome visibility follow-up — 12 December 2026

[Outcome-capture diagnosis](../acceptance/OUTCOME_VIEW_DIAGNOSIS_2026_12_12.md): two unchanged-source light/dark journeys reproduce transient scroll geometry and show succeeded/checkpoint 5 of 5 after settled keyboard framing. Six diagnostic views retain the original failure and corrected observation. This corrects the evidence method, not a confirmed product defect; prior captures remain unchanged and full accessibility stays pending.

## Keyboard stopping routes and open native selection — 12 December 2026

[Six keyboard type-ahead stop routes](../acceptance/KEYBOARD_STOP_ACCEPTANCE_2026_12_12.md) pass at 320px in light/dark: workflow rejection, exact-purchase rejection and pending cancellation each preserve supplier lookup and produce no purchase attempt/result. Initial 3-pass/1-failure preparation and two unexecuted cases remain; recurring **UI-KEYBOARD-AGENT-HOME-001 is OPEN**, despite prior option-readiness waits. Type-ahead is a tested route, not a Home/Arrow fix or full keyboard acceptance. Product source/CI/images are unchanged; both images HOLD.
