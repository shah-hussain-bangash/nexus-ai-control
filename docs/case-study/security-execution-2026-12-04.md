# Keeping governed execution dependable after an uncertain effect

Review milestone: 4 December 2026. Proposed changes are on a review branch, not merged or deployed. The existing-account workspace remains separate on original c89707b/schema11. Baseline application main is1497dbc from approved PR114. Exact revisions, image identities, commands and scoped results are in [the engineering receipt](../evidence/focused-2026-12-04/receipt.json).

## Problem and security decisions

An external purchase can succeed even when its response times out. Idempotency and durable rows help, but do not make an arbitrary connector exactly-once. We reproduced a second race: an old worker could return after lease recovery/reconciliation and overwrite the action's state or erase its reconciled proof. Six deterministic two-worker interleavings failed on the baseline, covering late success, timeout and rejection, before and after reconciliation.

The proposed worker uses a conditional completion update bound to the still-executing attempt and lease, with an unexpired deadline. An expired/changed claim cannot replace recovered state. A safe `execution.late_result_ignored` event preserves the fact of the late response without retaining arbitrary upstream content. Lease recovery itself uses a conditional update, avoiding a stale scan overwriting a newer result. Unknown effects still require authoritative lookup; a lease is not a remote rollback.

Post-review mutation tests verify effect count and audit events for expired approval, altered payload, stale policy, revoked grant and inactive requester. Existing suites additionally exercise independent review, workspace/environment boundaries, cancellation before dispatch and after uncertain execution, retries and competing workers. The final local selection passed363 tests with2 explicit Windows/platform privilege skips, including native lifecycle, schema/recovery and connector coverage. During the workload exercise, Windows exposed a synthetic SQLite connection leak. Three resource-lifecycle cases reproduced it; internal connector operations now close their owned connections explicitly. A workload pass is written only after disposable cleanup succeeds.

## Image findings: compare identities, not badges

The original CI image was not retained locally. Its artifact checksum, image/SBOM identities and original Grype0.122.1/Syft1.57.2 scan were recovered. A new-database rescan of that exact inventory still reports82 High matches, all Debian packages; this is an inventory rescan rather than a new scan of the unavailable image.

The actual local rebuild used an older cached Python/OpenSSL base and reported3 Critical/116 High. The proposed Dockerfile pins the selected Python3.12.16 and builder image identities, installs available Debian updates, then inventories the output. The patched image reports0 Critical/89 High with the same scanner/database and passed21 constrained API/runtime checks on Python3.12.16/OpenSSL3.5.10. This is not a reduction from the historical82: these are different image identities. Remaining matches include88 Debian package/advisory matches and one binary-detected gzip match; Python application dependencies had no High/Critical matches in these scans.

Each reported match retains its package, installed version, advisory, vendor observations, fix information, applicability reasoning and unresolved disposition in [the triage record](../evidence/focused-2026-12-04/IMAGE_TRIAGE.md) and its [machine-readable findings](../evidence/focused-2026-12-04/finding-triage.json). Debian's current tracker lists some fixes that the scanner still marks wont-fix. Those discrepancies remain visible; no custom suppression or organizational risk acceptance was added. CI now fails on Critical findings, reports lower severities, retains failed image evidence and records scanner/database and SBOM/scan hashes. Passing that gate is not production approval.

## Bounded measurements and failure handling

Single-run Windows/Python3.14.8, in-process API and disposable SQLite measurements:

| Actions / consumers | Throughput, actions/s | End-to-end p99, ms | Queue-wait p99, ms | Sampled peak RSS | Claimed per consumer |
| --- | ---: | ---: | ---: | ---: | --- |
| 32 / 1 | 25.485 | 753.671 | 743.774 | 107454464 bytes | 32 |
| 32 / 4 | 24.668 | 795.032 | 783.710 | 109314048 bytes | 11,6,7,8 |
| 64 / 4 | 29.610 | 1247.834 | 1236.230 | 109752320 bytes | 42,15,6,1 |

Measured action error rate was zero in each successful phase. Separate fault probes produced two intentional failures, an effect followed by timeout and successful no-replay reconciliation, and an expired claim left unknown without a new effect. CPU/process sampling, queue age and full p50/p95/p99 values are in each receipt. Work is deliberately queued before consumption, so residence times include the backlog and150ms hold. Setup/auth and fault probes are excluded from throughput timing. No confidence interval, sustained capacity, network latency or production SLO is claimed. SQLite contention/claim skew and host paging pressure limit interpretation; four consumers did not improve the32-action run. Host out-of-memory and the initial cleanup failure are retained as failed attempts, not hidden passes.

New scoped signals expose expired executing claims, executing age, recent failures and ignored late completions. The [incident runbook](../operations/governed-execution-incident-runbook.md) separates detection, safe investigation, reconciliation and evidence preservation. Readiness remains distinct from worker liveness or alert delivery.

## Contract and remaining decisions

The [reference purchase contract](../connectors/reference-purchase-contract.md) uses existing synthetic/loopback HTTPS fixtures to verify scoped credentials, strict requests, idempotency, authoritative results and reconciliation. No customer system was contacted. A [NAWA reviewed-evidence v0.1 proposal](../connectors/nawa-evidence-contract-v0.1.md) specifies source/version/hash, access and withdrawal fields, but trust/canonicalization and project-maintainer agreement remain open; the applications are not integrated.

Remaining work includes89 High dispositions, independent security/exploitability assessment, sustained network/deployment loads, worker heartbeat/alert acceptance, real connector/identity/AI-quality acceptance and actual-account backup/cutover authority. Cloud deployment and institutional risk acceptance remain outside this milestone. [Reproducible demonstration](security-execution-demo.md).
