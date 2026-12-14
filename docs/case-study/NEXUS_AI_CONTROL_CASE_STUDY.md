# NEXUS AI Control: governed procurement case study

Shah Hussain Bangash · [Draft application PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120)

The problem is preserving decision authority while executing a purchase and recovering an uncertain remote effect. A typed synthetic USD 12,500 purchase crosses authenticated requester, policy, independent exact-request approval, queued worker, receiver acknowledgement and audit boundaries. Model output neither approves the purchase nor automatically enters its approval fingerprint.

Assessed application **cf1ff882b316232a6066233a75f8246ba6114fcc**, schema 12, console 0.16.2. [All eleven CI jobs](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48953173575) · [Source/image/skip evidence](../RELEASE_EVIDENCE_MAP_2026_12_12_NATIVE_AGENT_FIX.md) · [Raw packet](https://github.com/shah-hussain-bangash/ai-security-governance/blob/a5fe5f6813e1f6e16eb9189742ffe8e0af29c997/projects/nexus-ai-control/evidence/native-agent-fix-cf1ff88-2026-12-12/README.md). Hosted checkout 081c8d89ff3374911e0c7f1cf5be3c84b3cde5ac has the same tree as the assessed source; later documentation commits are not newly tested images.

## Business behavior and architecture

The default UI creates five checkpoints: input validation, supplier lookup, independent workflow review, governed purchase and output. The exact purchase separately requires business approval. Worker dispatch rechecks current requester/reviewer eligibility, fingerprint, policy, scoped permission/tool version, destination and expiry. Revocation after the dispatch cutoff cannot undo a sent effect.

FastAPI records a small durable SQL outbox and audit; a separate worker claims work and fences stale completion. React/TypeScript exposes requester, reviewer and operator states. SQLite is the bounded local default; PostgreSQL/OPA/fixed HTTPS Business v1 adapter have separately tested scopes. Receiver-side idempotency and authoritative lookup are obligations of the remote contract. A lost or ambiguous response remains uncertain and is not automatically posted again; no universal exactly-once guarantee.

## Current usability fix and observed checks

Native Home chose the empty requesting-agent placeholder, but the app's default effect silently selected the first agent again. A matching standalone select kept empty. The candidate applies the default once, preserving deliberate later choices and existing required/disabled-submit behavior. Two themes/eight settled observations reproduce and then remove the app reset. Four new 320/1440 light/dark regressions join 80 hosted browser passes. The prior checkbox/reviewer reflow fixes remain.

All eleven CI jobs pass at the exact tree. Local production-built checks pass 16 cases: four native controls, two diagnostics, six Home/Arrow stops and four Home/Arrow completions. Separate requester/reviewer keyboard sessions, natural OS workers and read-only SQL verify exact synthetic payload, completed checkpoints, stored effects and audit. Completed routes store one supplier and one purchase result; stopping routes retain supplier lookup and make no purchase attempt/result. These cases overlap, not unique operation totals or production acceptance.

Twenty current captures share a 14-asset receipt; fifteen dated visual reviews plus [five supplementary static observations](../acceptance/CAPTURE_REVIEW_2026_12_14.md) now cover this selected set. Viewport limits remain; original receipts are unchanged and no qualified accessibility acceptance is inferred. Before-source diagnostic data, a failing regression and an intermediate disabled-button test mistake remain. Targeted implementation is verified, while full human/native-picker/zoom/device/screen-reader/focus/contrast acceptance remains pending. [Complete source and measurement boundaries](../RELEASE_EVIDENCE_MAP_2026_12_12_NATIVE_AGENT_FIX.md).

![Current procurement completion](../evidence/native-agent-fix-cf1ff88-captures-2026-12-12/keyboard-route-1440-dark-final.png)

## Fresh security evidence and remaining decisions

Default image retains 58 High/68 Medium/12 Low/55 Negligible findings. Experimental image has 187 Medium/6 Low with the 12 December database: package identities unchanged, two tar match removals and one Perl addition. Vendor tar fixed strings match already-recorded versions; added Perl CVE has vendor CVSS 7.5 while raw scanner severity is Medium. Three GCC vendor/scanner proposals still match the current raw scan and remain unaccepted. No suppression, accepted VEX, waiver or finding closure. Both image paths HOLD.

Fresh default package/file/startup facts and selected experimental native-byte correlations retain bounded coverage and original cryptographic dates. Presence, version strings, imported paths or probe-imposed privileges do not establish API reachability, effective compiler/header inputs, deploy-time posture or independent risk acceptance. [Complete identities and limits](../RELEASE_EVIDENCE_MAP_2026_12_12_NATIVE_AGENT_FIX.md).

The earlier 1d45433 model/recovery/workload evidence remains source-bound: six actual English–Arabic outputs with unfilled independent review worksheets; three encrypted purchase-copy cases; bounded approved bursts at 8/2 and 16/4. Backend/build byte compatibility is documented, but those measurements were not rerun for this whole candidate and do not establish representative quality, latency/capacity, old-snapshot safety, cutover or RPO/RTO.

Qualified security/native review and supported remediation; independent English–Arabic references/answers; full accessibility; and authorized customer sandbox/real IdP/managed-secret/cloud/production acceptance remain pending. The 216-function catalogue is design scope, not 216 delivered services. Earlier PR 115/116/118 ancestry and separate PR 119 guard/test port are preserved; recommend superseding older overlaps after review, not merging now. Testing stays archived with the NEXUS-only proposal here; Cloud/MLOps and System Design drafts remain local. No main/primary upgrade, paid resource or deployment. Synthetic acceptance is not production acceptance.

## SQLite path follow-up — 12 December 2026

[SQLite path review](../acceptance/SQLITE_PATH_REVIEW_2026_12_12.md) binds three existing High matches to fresh official vendor rows and unchanged assessed source `cf1ff882b316232a6066233a75f8246ba6114fcc`. Two benign host observations pass on SQLite 3.50.4; the image uses 3.46.1 and Docker permission denial blocks exact-image tracing. Static source inventory/negative host indicators are not native unreachability, supported remediation or VEX/risk acceptance. All three matches remain OPEN; both image holds remain. Initial preflight/test failures and unexecuted/blocked scopes are retained.
