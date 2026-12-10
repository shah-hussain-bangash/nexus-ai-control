# NEXUS AI Control — testing inventory and historical evidence

## Current procurement UI — 10 December 2026 (local draft)

Source `41d8cc0580d4c5c979affde80019ffb9557bd1b2` passed 219 frontend/build and 23 browser scenarios. Light purchase labels previously measured 1.21:1; scoped color fix passes 4.5:1 threshold for all field labels at 1440/390 in both themes. Final captures retained. Submission retry/navigation regressions also pass. See `docs/PROCUREMENT_FORM_READABILITY.md`. Backend historical 2,722/31 at 1b8ea07 unchanged, not rerun. Exact-tree CI/image/independent/external acceptance pending, adoption HOLD. No publication, merge, primary upgrade or deployment. Testing remains archived; other project drafts unchanged.


## Submission recovery — 10 December 2026 (local draft)

UI source `a08a15983609b552a1a3644f54fcc9cc05885549` passed 219 frontend checks/build and 19 browser scenarios. Real disposable API acknowledgement loss followed by unchanged retry returns the same key/body/ID: one action, one approval, one policy and approval-required audit event each, zero receiver effects. Native validation blocks invalid input. Held-refresh regression preserves newer navigation. Guidance explains memory-only retry state and edited payload risk. This is admission recovery, not a downstream purchase or production acceptance. See `docs/PROCUREMENT_SUBMISSION_RECOVERY.md`. Backend full 2,722/31 remains historical at 1b8ea07. Current CI/image/independent/external gates remain open; adoption HOLD. No publication, merge, primary upgrade or deployment; testing stays archived and other project drafts unchanged.


## Dialog header follow-up — 10 December 2026 (local draft)

UI source `bdfd66ce1187b45eb388f44760ce28fc7266a980` resolves transparent sticky evidence headers with scoped opaque theme backgrounds and readable light-theme labels/close icon. 219 frontend checks/build and 17 browser scenarios passed. New cases cover both themes at 1440/390 widths, real denied-action evidence, opacity, contrast, sticky geometry, keyboard close/focus return, no overflow/page errors/downstream effects. Baseline four opacity failures and first focused close-focus failure are retained; final setup waits for navigation focus without removing assertions. Backend runtime/tests/dependencies/workflows unchanged from 1b8ea07 full 2,722 passes/31 skips, not rerun here. See `docs/CONSOLE_DIALOG_HEADER.md`.

No new image/CI/security/model-quality/production acceptance, external write, merge, primary upgrade or deployment. Earlier restrictions remain pending. Testing stays archived; Cloud/MLOps/System Design drafts remain local and unchanged.


## Integrated procurement candidate — 10 December 2026 (local draft)

Candidate `1b8ea07dda765fe624620be0d5f3fc0a37369643`, schema 12, preserves PR115/116/118 and ports PR119 reviewer eligibility at dispatch. 2,722 backend passes/31 skips, 219 frontend checks/build and 13 browser cases passed on source-bound scopes. Original unsuccessful disk/memory runs remain in the record. Actual reference receiver rows/audit cover committed-response loss, deduplication/conflict, authoritative reconciliation and stale claims without blind replay. Current reviewer activity, role, membership and independence are checked at the persisted cutoff; later revocation cannot undo an effect.

Four actual local qwen2.5:3b answers use frozen public developer English/Arabic fixtures, exact source metadata and narrow controls, with measured latency/provider usage; independent quality/citation/refusal review is pending. Mock controls remain separate. 34 backup and 39 isolated encrypted recovery checks and a 32-action/4-worker bounded SQLite workload passed, without a production/capacity/RPO-RTO claim. Keyboard/focus/contrast/narrow checks do not establish real screen-reader or whole accessibility acceptance.

No final image/digest/scan under Docker engine denial. Historical PR118 CI/image results keep their exact old tree and feed scopes; no suppression, severity edit, risk waiver or native provenance acceptance. Exact integration-tree hosted CI, supported vendor/native inputs, qualified bilingual review, customer sandbox, real identity/managed secrets/cloud/load/recovery and earlier unnamed restricted checks remain open. See `docs/PROCUREMENT_RELEASE_CANDIDATE_2026_12_10.md` and its raw receipt.

Prepared against remote `28d2f419546468062041ec2dbb4e8e32ce30ff95` and NEXUS README blob `ca6dac00491c19f49c7b07eb03e333455a401ef8`. Local only; testing stays archived, no external write/PR edit/merge/deployment/primary upgrade. Other project/root ordering and Cloud/MLOps/System Design drafts remain unchanged.


<!-- NEXUS_FOCUSED_20261204_START -->
## Focused security/execution testing — 4 December 2026

Original project: [NEXUS AI Control](https://github.com/shah-hussain-bangash/nexus-ai-control). This is **unmerged review work** in [draft PR115](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/115), head `96374b81b5c35bdd57066e01c32e55b0393cfc86`, based on merged1497dbc. Local runtime/test source75eec0c has the identical final backend tree `e690808eb24467df4d62a506c2b96177a5fc1b15`; later changes are workflow evidence retention and documentation. [Exact-head hosted CI](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47297647077) completed successfully for all ten current jobs after a Windows-only retry; the first two-second sign-in timeout after readiness is retained below. No merge is authorized. Earlier milestone results below retain their original revision/scope.

### Automated tests and verification

| Test / type | What it verifies | Location and reproducible command |
| --- | --- | --- |
| Six late-completion threaded regression cases | A synthetic effect commits, a second worker expires the first claim, then success/timeout/rejection arrives before/after reconciliation. Assert recovered state/proof, one effect/attempt, lease-expiry/ignored-result/reconciliation audit counts and no restart replay. All six corrected baseline cases failed before the fix. | `backend/tests/test_execution_completion_fence.py`; from isolated backend: `python -m pytest tests/test_execution_completion_fence.py -q` |
| Five post-review authorization cases | Expiry, changed payload, stale policy, revoked grant and inactive requester prevent connector effects and record a blocked audit event without dispatch. | `backend/tests/test_execution_operational_evidence.py::test_post_review_change_blocks_effect_and_records_audit`; `python -m pytest tests/test_execution_operational_evidence.py -q` |
| Failure/expired-claim signal integration | Real synthetic failures/timeout and controlled timestamps produce scoped queue/executing age, expired-claim and recent-failure metrics; another workspace sees no records; global metrics omit workspace/record labels. | `backend/tests/test_execution_operational_evidence.py::test_failed_stalled_and_uncertain_work_have_scoped_operational_signals` |
| Three database-resource cases | Retained real SQLite connection references must be closed for normal, timeout-after-commit and pre-commit rejection. Baseline failed3/3; fixed connector releases owned resources. | `backend/tests/test_mock_connector_resources.py`; `python -m pytest tests/test_mock_connector_resources.py -q` |
| Existing security/lifecycle/contract/recovery selection | Sessions, roles, environment/workspace isolation, independent review/hash/policy/expiry/dispatch binding, duplicate/competing/unknown/retry/cancellation behavior, populated migrations, native Windows shutdown and synthetic recovery. Reference/loopback HTTPS cases verify scoped credentials, request validation, authoritative results and reconciliation, not a customer system. | The26-file command below; test names and scopes remain available at the reviewed source. |
| Constrained image acceptance |21 checks: non-root runtime, ready schema12/built UI, password/session login, rejected self-review, independent approval, one synthetic effect/audit, timeout, restart, auditor rejection and reconciliation without another effect. Uses in-process normal API inside the actual image, not deployed HTTP/TLS acceptance. | `scripts/verify_governed_image.py`; `python scripts/verify_governed_image.py --image <actual-image> --output <new-json>` |
| Bounded workload and fault probes | Latency percentiles/throughput/queue age, CPU/RSS sampling, claim distribution, effect/audit counts, timeout/reconciliation and expired-claim no-replay behavior. Explicit cleanup must succeed before the pass receipt is written. | `scripts/measure_governed_workload.py`; `python scripts/measure_governed_workload.py --run --actions 32 --workers 4 --output <new-json>` |

Final local selection: **363 passed,2 skipped,0 failures/errors**,365 collected, with exact skip names/reasons retained in the receipt. Windows/Python3.14.8, PyJWT2.14.0, cryptography50.0.2; image checks separately use Python3.12.16/OpenSSL3.5.10 and image dependencies. Do not add overlapping/matrix cases into a unique coverage total. New cases strengthen effect/audit assertions rather than equating HTTP status with correctness.

From `backend`, using the existing development dependencies and a fresh owned temporary directory:

```powershell
python -m pytest -q -p no:cacheprovider tests/test_control_plane.py tests/test_session_context.py tests/test_runtime_context.py tests/test_core_environment_context.py tests/test_membership.py tests/test_environment_membership.py tests/test_operations.py tests/test_runtime_operations.py tests/test_runtime_signals.py tests/test_durable.py tests/test_durable_attention.py tests/test_function_plans.py tests/test_proposal_origin.py tests/test_plan_proposals.py tests/test_local_runtime.py tests/test_windows_local_shutdown.py tests/test_isolated_recovery_copy.py tests/test_recovery_drill.py tests/test_request_key_migration.py tests/test_maintenance_schema_guard.py tests/test_business_connector.py tests/test_business_reference.py tests/test_business_sandbox.py tests/test_execution_completion_fence.py tests/test_execution_operational_evidence.py tests/test_mock_connector_resources.py --basetemp <fresh-owned-temp> --junitxml <new-report>
```

No PostgreSQL test URL was selected for the local SQLite run. Native Windows Ctrl+C assertions passed locally; POSIX-only and unavailable symlink-privilege cases remain explicit skips. Hosted matrices separately cover Python3.12/3.14, Node22/24, PostgreSQL and Windows; current hosted outcomes remain separate from local results.

### Bounded performance and image results

| Synthetic actions / consumers | Throughput actions/s | E2E p50/p95/p99 ms | Queue-wait p99 ms | Peak sampled process RSS bytes | Errors in measured successful phase |
| --- | ---: | --- | ---: | ---: | ---: |
|32 /1|25.485|686.566 /747.213 /753.671|743.774|107454464|0|
|32 /4|24.668|715.147 /793.212 /795.032|783.710|109314048|0|
|64 /4|29.610|1134.028 /1230.214 /1247.834|1236.230|109752320|0|

Single runs on one Windows PC; in-process API/disposable SQLite, below-approval-threshold purchases, deliberately queued backlog/150ms hold. Setup/authentication and separately asserted fault probes are excluded from throughput timing. Process CPU, sampling limits, queue ages, skewed claim distribution and all percentiles are in the receipt. Four consumers did not improve the32-action run. These are not network latency, sustained capacity, accepted SLOs or general exactly-once evidence.

Original digest-bound inventory rescan:82 High,0 Critical. Actual cached-base local rebuild:116 High,3 Critical. Patched actual image:89 High,0 Critical using the same Grype0.122.1/database built4December06:21:49UTC and Syft1.57.2. The local build comparison is not a reduction from historical82; images differ. High matches remain88 Debian package/advisory matches plus one binary-detected gzip match; no High/Critical Python application-package match was reported. No custom finding suppression was used. Exact image/config/manifest identities, scanner/database checksums, all per-match vendor/fix/applicability decisions and failed attempts are linked below.

### Source inspection/manual review and planned work

Source inspection/vendor advisory review is distinct from runtime verification. The image inventory and Debian pages were reviewed for applicability/fix discrepancies; this is not independent exploitability assessment or organizational risk acceptance. No new manual actual-account/customer sign-in or new testing screenshots are claimed. Existing screenshots remain labelled with their historical source/scope.

Planned/unverified: sustained/network/multi-host load, independent assessment/accessibility, actual-account recovery/cutover, real customer/provider/IdP acceptance, operational heartbeat/alert delivery and NAWA interoperability. The proposed reviewed-evidence schema has not been accepted by both project maintainers or connected to a consumer; no NAWA integration test passed.

Failed attempts remain explicit: initial201/202 test expectation corrected before the true six-case reproduction; connection-resource cleanup failure invalidated the initial workload receipt; Windows host paging errors required sequential retries; initial image probe corrected a fixture reviewer address; an oversized global vendor feed was replaced with bounded per-advisory reads. Raw logs, private fixtures, credentials and hostnames are excluded from publication.

[Sanitized local test/image/workload receipt](evidence/focused-2026-12-04.json) · [Reviewed source evidence](https://github.com/shah-hussain-bangash/nexus-ai-control/tree/96374b81b5c35bdd57066e01c32e55b0393cfc86/docs/evidence/focused-2026-12-04) · [Hosted CI](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47297647077). The existing-account sourcec89707b/schema11, private settings/data/credentials and cloud-deferred scope were not upgraded by this review work.


Native worker-failure verification on exact review head96374b8: the local external verifier `verify_owned_worker_failure.py` (SHA-256 249bdedcd84cdbcbc96f04c141c79d2e15a042b802fca4d19d30ce70324ac76f) recorded22 successful observations across two owned-worker exit/restart cycles. The API exited through its supervisor in0.605s and0.952s, retaining one known record/effect and one dispatch/result audit sequence. Only the captured owned worker subtree was terminated; disposable cleanup completed. This is separate from the hosted Windows timeout and is not distributed heartbeat/alert acceptance. The verifier is local tooling, not a tracked project command. Its first teardown attempt failed to release the fixture engine; proper teardown/disposal was corrected before this successful receipt.

Image disposition follow-up: native Debian version comparisons in the exact patched local image confirmed27 OpenSSL package/advisory matches at or above the vendor fixed version. Raw scanner High matches remain visible; vendor patch evidence is not an exploitability test or organizational waiver. Hosted image3c34ae2 reports0 Critical/82 High with123 inventoried packages; local patched image2c4b564 reports0 Critical/89 High with131. All82 hosted High matches are already represented in the per-match triage. Different inventory/image identities are retained; exact catalog/build-difference cause remains unverified. The hosted PR test merge b31d80e has the same tree30e5060dd1aa6534ce978f5e6ece604ecd3a6cdc as review head96374b8.



Actual claim-expiry measurement on review head96374b8: one unedited real-clock lease lasted59.995s; a second worker recovered it in4.761ms at the measured poll. One effect/attempt survived authoritative reconciliation and an ignored late success; dispatch, lease-expiry, reconciliation and ignored-result audits each occurred once. Cleanup passed. This controlled60-second synthetic wait is separate from the throughput timings and establishes neither HTTP timeout acceptance nor an SLO. Local verifier `measure_real_claim_expiry.py` SHA-256 951a64f3f7b8ac04e7ef8b8f61655972cd8a4f3f7684756b8b9d7bc006545f34.


### Final exact-head hosted CI

All **ten current jobs passed**, after one Windows-only retry on unchanged source. The first Windows job recorded6 passes/1 failure/1 skip: a two-second sign-in read timeout after readiness. The retry recorded7 passes/1 skip. Root cause is not established; both attempts and the intermittent timing limitation remain visible. No blanket retry or application fix is claimed.

| Artifact/report | Passed | Skipped | Failures/errors | JUnit seconds |
| --- | ---: | ---: | ---: | ---: |
| [windows-local-tests / windows-local-results.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47297647077/artifacts/15825555402) | 7 | 1 | 0 / 0 | 12.938 |
| [postgresql-tests / postgresql-ci-results.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47297647077/artifacts/15824249944) | 2565 | 16 | 0 / 0 | 1590.369 |
| [postgresql-tests / postgresql-recovery-ci-results.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47297647077/artifacts/15824249944) | 24 | 0 | 0 / 0 | 4.542 |
| [backend-tests-3.14 / test-results.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47297647077/artifacts/15824067786) | 2584 | 21 | 0 / 0 | 1011.987 |
| [backend-tests-3.12 / test-results.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47297647077/artifacts/15823402646) | 2584 | 21 | 0 / 0 | 779.942 |
| [browser-tests / browser-results.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47297647077/artifacts/15822678106) | 1 | 0 | 0 / 0 | 6.153 |

Linux Python3.12.16/3.14.10, Windows Python3.12.10; Node22.23.5/npm10.9.9 and Node24.22.3/npm11.19.1 each passed206 frontend tests and built. Browser, policy, Compose and image checks passed. Current reports retain every skip reason; matrix counts overlap and must not be added as unique coverage. The PR test merge b31d80e7 has the exact same tree as head96374b8. No application merge or existing-account upgrade occurred.

<!-- NEXUS_FOCUSED_20261204_END -->

<!-- NEXUS_RELEASE_20261204_START -->
## Local release verification — 4 December 2026

Approved [PR #114](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/114) was normally merged as [`1497dbc58aa9e571400b753679ba149e14e9ec54`](https://github.com/shah-hussain-bangash/nexus-ai-control/commit/1497dbc58aa9e571400b753679ba149e14e9ec54). Its tree `f8701279d04615cc0245e8a1dbb3bb3869cc1ac1` equals passing candidate `8007d24138461af7c2c94f7203f1eac914395683`. Final merged-source CI: **success** — [workflow](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47282969900). Candidate source, merged source and earlier evidence remain separately identified.

The earlier f7b9059 / PR #103 dependency work was already integrated through approved #111. Reviewed main 14e0506 then added only README/SECURITY documentation. PR #114 contains the previously local 18-area review tracker and a count-safe Chromium approval-link test. A final wording correction makes the upgrade item a per-workspace checkpoint. Only two dashboard files and the browser test change; backend authorization/schema implementation remains unchanged.

### Fresh automated local verification

| Selection / tested source | Passed | Skipped | Failures / errors | JUnit seconds |
| --- | ---: | ---: | ---: | ---: |
| core-results.xml / `34713df` | 314 | 2 | 0 / 0 | 178.585 |
| boundaries-results.xml / `34713df` | 5 | 0 | 0 / 0 | 2.540 |
| browser-final.xml / `8007d24` | 1 | 0 | 0 / 0 | 4.775 |
| runtime-crypto-results.xml / `8007d24` | 137 | 1 | 0 / 0 | 49.585 |
| Frontend contracts / `8007d24` | 206 | 0 | 0 / 0 | Not separately recorded |

The core and supplemental results retain tested source 34713df. Its complete backend tree `623686f46b135f7896569e7d6dd81c7b430a12ac` equals final candidate 8007d24 and the merged source. Frontend, Chromium/screenshots, prepared-runtime identity tests and native recovery were rerun for 8007d24. Repeated/overlapping checks are not unique aggregate coverage.

Environment: Windows/Python 3.14.8, Node 24.21.0/npm 11.19.0, Chrome 158.0.8127.37, Playwright 1.62.0, PyJWT 2.14.0. The verification environment inspected at finalization has cryptography 50.0.2; the fresh runtime resolved 51.0.1. Its actual identity/token/secret/session modules passed 137 tests / one symlink-privilege skip, using pytest borrowed from a separate environment without replacing runtime packages. Runtime install/build and `pip check` passed. No actual-user password was entered in these checks.

### Existing test names, locations and commands

Source links below use [the merged application revision](https://github.com/shah-hussain-bangash/nexus-ai-control/tree/1497dbc58aa9e571400b753679ba149e14e9ec54).

- `backend/tests/test_control_plane.py`, `test_session_context.py`, `test_runtime_context.py`, `test_core_environment_context.py`, `test_membership.py`, `test_environment_membership.py`: authentication/session/CSRF, roles and workspace/environment denial, independent approval, binding/expiry/revalidation, duplicate keys and uncertain-effect reconciliation.
- `backend/tests/test_durable.py`, `test_durable_attention.py`, `test_function_plans.py`, `test_proposal_origin.py`, `test_plan_proposals.py`: governed durable actions, concurrent flow workers, cancellation, reviewed origin and stale-source constraints.
- `backend/tests/test_operations.py`, `test_runtime_operations.py`, `test_runtime_signals.py`, `test_local_runtime.py`, `test_windows_local_shutdown.py`, `test_isolated_recovery_copy.py`, `test_recovery_drill.py`, `test_request_key_migration.py`, `test_maintenance_schema_guard.py`: runtime boundaries, native startup/shutdown, populated migration, read-only maintenance and recovery-copy guards.
- `backend/tests/test_oidc_security.py`, `test_identity_bindings.py`, `test_secret_inputs.py` plus the session/member/control-plane files: focused prepared-runtime cryptography/identity selection. These protocol fixtures do not establish live institutional identity/MFA.
- `backend/browser_tests/test_governed_purchase.py::test_independently_approved_purchase_reaches_verified_execution`: separate requester/reviewer Chromium contexts, self-approval rejection, independent approval, real synthetic worker and one verified effect. Optional screenshots and redacted fixture representation support evidence hygiene.
- `frontend/tests/*.test.ts`: existing request/state/contract unit tests; compilation/build is checked separately.

Representative repository commands, from `backend` and `frontend` respectively:

```text
python -m pytest -q tests/test_control_plane.py tests/test_session_context.py tests/test_runtime_context.py tests/test_core_environment_context.py tests/test_membership.py tests/test_environment_membership.py tests/test_operations.py tests/test_runtime_operations.py tests/test_runtime_signals.py tests/test_durable.py tests/test_durable_attention.py tests/test_function_plans.py tests/test_proposal_origin.py tests/test_plan_proposals.py tests/test_local_runtime.py tests/test_windows_local_shutdown.py tests/test_isolated_recovery_copy.py tests/test_recovery_drill.py tests/test_request_key_migration.py tests/test_maintenance_schema_guard.py --basetemp <fresh-owned-temp> --junitxml <new-report>
python -m pytest browser_tests --basetemp <fresh-owned-browser-temp> --junitxml <new-report>
npm.cmd test
npm.cmd run build
```

Browser verification uses installed Chromium through `NEXUS_TEST_CHROMIUM`; optional `NEXUS_BROWSER_EVIDENCE_DIR` contains synthetic images only. Local-only helpers are `test_release_boundaries.py`, `verify_native_release_recovery.py`, `verify_schema11_upgrade.py` and `verify_prepared_runtime.py` in the dated acceptance workspace. Their SHA-256 revisions and actual scopes are in [the sanitized receipt](evidence/local-release-2026-12-04.json). They are not shipped application commands. The native helper reuses a preserved synthetic fixture and refuses a verification checkout containing private .env configuration. Existing portable recovery entry point: `python scripts/run_synthetic_recovery_drill.py --output-dir <fresh-owned-directory>`; it is covered by the recovery tests and is not added as another independent pass count here.

### Browser, recovered application and migration evidence

[Final tracker screenshot](evidence/2026-12-04-remaining-work.png) · [Verified-action screenshot](evidence/2026-12-04-verified-action.png). These are automated 8007d24 Chromium captures, visually inspected, with disposable identities/data. They are not manual actual-account acceptance or a broad accessibility/device audit.

Native prepared-runtime recovery passed **26 checks in 11.779 seconds**: encrypted backup, authenticated integrity inspection, separate restore, real HTTP known-record/authorization checks, worker-failure supervision, compatible restart and newer-schema rejection. Six synthetic actions, two approval bindings and three synthetic committed effects remain intact. Valid backup-file inspection and a functioning restored app are independently recorded. The source fixture is the preserved synthetic f7b9059 dataset; current code/dependencies are exercised freshly, and fixture records remain unchanged.

A new schema-11 fixture created by actual legacy source c89707b passed **14 backup/upgrade/matched-rollback checks**, retaining existing rows, password/session and known record through schema 12, then using a separate matched schema-11 restore. Those rollback probes are in-process API checks; native schema-12 recovery uses real HTTP. The actual user's database is not used. These are not production cutover or accepted RPO/RTO. Windows-account key protection was preflighted with a throwaway key, not an actual-record backup.

### Exact-source CI, failures and skipped checks

All **ten jobs passed on actual merged commit `1497dbc`**. Repeated matrix cases are not unique aggregate coverage.

| Artifact / report | Passed | Skipped | Failures / errors | JUnit seconds |
| --- | ---: | ---: | ---: | ---: |
| [postgresql-tests / postgresql-ci-results.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47282969900/artifacts/15817338780) | 2550 | 16 | 0 / 0 | 1634.772 |
| [postgresql-tests / postgresql-recovery-ci-results.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47282969900/artifacts/15817338780) | 24 | 0 | 0 / 0 | 4.677 |
| [backend-tests-3.12 / test-results.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47282969900/artifacts/15817197543) | 2569 | 21 | 0 / 0 | 690.412 |
| [backend-tests-3.14 / test-results.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47282969900/artifacts/15816442342) | 2569 | 21 | 0 / 0 | 701.658 |
| [browser-tests / browser-results.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47282969900/artifacts/15815563988) | 1 | 0 | 0 / 0 | 4.268 |
| [windows-local-tests / windows-local-results.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47282969900/artifacts/15815484281) | 7 | 1 | 0 / 0 | 13.591 |

Frontend Node 22/24, OPA policy, Compose and image jobs passed. Exact job links and skip names/reasons are retained in the receipt.

Preliminary 34713df passed all ten jobs in [its CI](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47274171003) before the final UI-only wording correction; that remains historical. Final candidate 8007d24 passed all ten jobs in [its own CI](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47278544841). GitHub test merge 1c4fd59 has the same tree as 8007d24. Actual merged-source results above are separately collected.

Main 14e0506's [browser failure](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47258487636) was reproduced locally: exact Human approvals link-name lookup times out when its pending-count badge is visible (one failure, 36.11 s). The repair waits for the count, then matches the expected label with or without the numeric suffix. No permission bypass, test removal or forced approval was introduced. A second frontend-only wording correction triggered affected UI/recovery checks and exact-head CI; earlier green results were preserved rather than reattributed.

Local core skips: POSIX launcher assertion on Windows and unavailable dangling-symlink privileges. Prepared-runtime focused suite skips one symlink-privilege case. Native Windows Ctrl+C cases passed. Hosted JUnit retains exact optional Keycloak, live OPA HTTP, Tesseract, Windows/POSIX and SQLite/PostgreSQL skip names/reasons. Skips are not passes. OPA policy tests do not replace live OPA HTTP acceptance. Existing TestClient/httpx deprecation and Vite chunk-size advisories remain. The unchanged path-filtered Docker recovery workflow was not selected for dashboard/browser-only changes; its December 1 results remain historical. Cancelled duplicate push workflows are not passes.

Final-main [image evidence](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47282969900/artifacts/15817005256) inventories PyJWT 2.14.0, cryptography 51.0.1, and **0 Critical / 82 High** matches. OS applicability/vendor triage and explicit deployment disposition remain open. Scanning is report-only; this is not risk acceptance or a scan of the unchanged original portal.

### Manual checks, deferred acceptance and original workspace

No new manual actual-account credential login was performed. Automated UI evidence and model-assisted visual inspection are separately labelled. Real customer/model-provider and institutional identity/MFA acceptance, representative answer quality, sustained load, actual-record/off-host recovery/cutover, independent security/accessibility and production approval remain outside this release verification.

The user explicitly chose **merge PR114 only; keep the existing workspace unchanged**. The existing-account portal is `http://127.0.0.1:8003`, original source c89707b/schema 11, with its existing credentials. Final health checks returned 200 for portal/live/ready. The earlier port 8002 became occupied by an unrelated WSL relay; that service was left untouched and the unchanged original NEXUS launcher restarted on port 8003 without editing private configuration. No actual-record backup, private configuration copy, credential reset or migration was performed. A separate source/runtime checkout is prepared; it has not adopted actual account data. Actual workspace adoption is deliberately deferred, separately from source integration. Cloud deployment remains deferred.

Earlier inventories, screenshots and results below retain their original revisions and scope. This follow-up contains testing information only; no application code, credentials, actual-user records or raw logs are copied.
<!-- NEXUS_RELEASE_20261204_END -->

## Approved integration and exact-revision verification — 1 December 2026

[PR #111](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/111) was merged after explicit user approval as [`91a0bc1797a7c8086b672c456c9e4336e6e93963`](https://github.com/shah-hussain-bangash/nexus-ai-control/commit/91a0bc1797a7c8086b672c456c9e4336e6e93963), schema 12. Its tree `9b0302df6200df3fa85a98982aa1f1f29b47d644` equals the tested candidate `0a6c4ca` and GitHub test merge `cb22b1d`. The original tested checkout and original Cursor modifications remain preserved. No application deployment or actual-record migration/restore occurred.

The exact 25 commits after PR #103 were decomposed into review slices #104–#110; #112 repaired a reproducible synthetic drill defect and #113 patched PyJWT. Main's ten additional commits were retained. The combined #111 is the approved merge; review slices are not separate production approvals. New source locations and executed scopes below supplement the historical inventory; earlier measurements retain their original revisions.

### Fresh automated results on the actual merged revision

All ten jobs in [merged-main CI](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/46647354480) passed. [Pre-merge CI](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/46641403112) also passed at the identical source tree. This integration task initiated and inspected these executions; the user's earlier review of published evidence is not described as a local test rerun.

| Scope | Passed | Skipped | Failures / errors | JUnit seconds | Evidence |
| --- | ---: | ---: | ---: | ---: | --- |
| postgresql-ci-results.xml | 2550 | 16 | 0 / 0 | 1932.909 | [JUnit](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/46647354480/artifacts/15491585588) |
| postgresql-recovery-ci-results.xml | 24 | 0 | 0 / 0 | 3.842 | [JUnit](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/46647354480/artifacts/15491585588) |
| Backend Python 3.14 | 2569 | 21 | 0 / 0 | 983.844 | [JUnit](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/46647354480/artifacts/15489027784) |
| Backend Python 3.12 | 2569 | 21 | 0 / 0 | 1036.823 | [JUnit](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/46647354480/artifacts/15488053899) |
| browser-results.xml | 1 | 0 | 0 / 0 | 7.155 | [JUnit](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/46647354480/artifacts/15487454514) |
| windows-local-results.xml | 7 | 1 | 0 / 0 | 13.499 | [JUnit](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/46647354480/artifacts/15486914757) |
| Frontend Node 22.23.5 | 206 | 0 | 0 / 0 | Not separately recorded | [Job](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/46647354480/job/142642021401) |
| Frontend Node 24.22.3 | 206 | 0 | 0 / 0 | Not separately recorded | [Job](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/46647354480/job/142642021314) |

Backend versions were CPython 3.12.16 and 3.14.10; the Windows subset used 3.12.10. Both frontend builds, OPA policy tests, Compose checks and final-main image smoke/SBOM/scan jobs passed. Counts repeat across environments and are not summed as unique coverage.

[Docker recovery](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/46641403025) passed **24 fixture / 55 runtime checks plus cleanup**, schema 12, **54.574 seconds** overall: recovered known record/configuration, anonymous rejection, CSRF and auditor-write rejection, allowed owner write and persistence/permissions after restart. This ran before merge at the exact same tree; the PR-triggered recovery workflow was not rerun on the merged SHA. It proves a working synthetic restored app separately from valid-backup-file inspection, without establishing live cutover or production RPO/RTO.

[Final-main image evidence](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/46647354480/artifacts/15487739454) confirms **PyJWT 2.14.0, zero Critical / 82 High OS-package matches**. High findings remain open for applicability/vendor triage and explicit deployment disposition; the scan is report-only. [Sanitized integration receipt](evidence/integration-review-2026-12-01.json) includes exact source/tree, CI/job/artifact links, digests, counts, elapsed times, skip names/reasons, failure history and limitations. It is unsigned and does not grant production approval.

### Automated tests: names, purposes, locations and commands

Commands below are the current [workflow commands](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/91a0bc1797a7c8086b672c456c9e4336e6e93963/.github/workflows/ci.yml), executed by CI in the indicated directory. PostgreSQL commands require the workflow's **disposable CI service** configuration; do not substitute an operator database.

| Test / type | What it verifies | Source and command |
| --- | --- | --- |
| Backend regression matrix / pytest unit and API | Existing authentication, scope, approvals, durable execution, uploads, model admission, retention and recovery contracts | [`backend/tests`](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/91a0bc1797a7c8086b672c456c9e4336e6e93963/backend/tests); from `backend`: `python -m pytest --junitxml=test-results.xml` (Python 3.12 and 3.14) |
| Frontend contract/unit matrix | Reviewed request builders, revisions, bounded UI-state contracts; compilation is separate | [`frontend/tests`](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/91a0bc1797a7c8086b672c456c9e4336e6e93963/frontend/tests); from `frontend`: `npm ci && npm test && npm run build` (Node 22 and 24) |
| `test_full_drill_ignores_private_operator_config_and_restores_patches` / synthetic regression | Actual secret resolver selects only a disposable credential; direct/mounted operator sentinels survive and are absent from reports | [`backend/tests/test_inference_drill.py`](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/91a0bc1797a7c8086b672c456c9e4336e6e93963/backend/tests/test_inference_drill.py); `python -m pytest tests/test_inference_drill.py` from `backend` |
| `test_local_init_only_creates_env_when_secrets_need_generation` / parametrized CLI regression | Injected secret configuration is honored without unnecessary environment-file creation | [`backend/tests/test_cli_init_configuration.py`](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/91a0bc1797a7c8086b672c456c9e4336e6e93963/backend/tests/test_cli_init_configuration.py); `python -m pytest tests/test_cli_init_configuration.py` |
| `test_governed_purchase_recovers_lost_https_response_without_duplicate` / real synthetic HTTPS integration | Local test server, authoritative lookup and response-loss reconciliation avoid a duplicate synthetic effect | [`backend/tests/test_business_sandbox.py`](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/91a0bc1797a7c8086b672c456c9e4336e6e93963/backend/tests/test_business_sandbox.py); `python -m pytest tests/test_business_sandbox.py`; no customer system |
| Staging-preflight unit/CLI tests | Origin/TLS admission, malformed readiness rejection, misconfiguration reporting and secret-free receipts | [`backend/tests/test_staging_preflight.py`](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/91a0bc1797a7c8086b672c456c9e4336e6e93963/backend/tests/test_staging_preflight.py); `python -m pytest tests/test_staging_preflight.py`; mocked preflight responses, not live staging acceptance |
| `test_independently_approved_purchase_reaches_verified_execution` / Chromium end-to-end | Separate requester/reviewer browser contexts reach governed verified execution | [`backend/browser_tests/test_governed_purchase.py`](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/91a0bc1797a7c8086b672c456c9e4336e6e93963/backend/browser_tests/test_governed_purchase.py); from `backend`: `python -m pytest browser_tests --junitxml=browser-results.xml`; installed Chromium |
| Native Windows launcher regression | API/worker lifetime and shutdown behavior on Windows | [`backend/tests/test_windows_local_shutdown.py`](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/91a0bc1797a7c8086b672c456c9e4336e6e93963/backend/tests/test_windows_local_shutdown.py), [`test_local_runtime.py`](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/91a0bc1797a7c8086b672c456c9e4336e6e93963/backend/tests/test_local_runtime.py); `python -m pytest tests/test_windows_local_shutdown.py tests/test_local_runtime.py --junitxml=windows-local-results.xml` |
| PostgreSQL recovery and regression | Disposable encrypted recovery/rollback plus concurrency and normal backend contracts with PostgreSQL | [`backend/tests/test_ci_postgresql_recovery.py`](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/91a0bc1797a7c8086b672c456c9e4336e6e93963/backend/tests/test_ci_postgresql_recovery.py), [`conftest.py`](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/91a0bc1797a7c8086b672c456c9e4336e6e93963/backend/tests/conftest.py); `python -m pytest tests/test_ci_postgresql_recovery.py --junitxml=../docs/postgresql-recovery-ci-results.xml`, then `python -m pytest --ignore=tests/test_ci_postgresql_recovery.py --junitxml=../docs/postgresql-ci-results.xml` |
| OPA policy tests / Rego | Local policy decisions and rule cases | [`policies`](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/91a0bc1797a7c8086b672c456c9e4336e6e93963/policies); `docker run --rm -v "$PWD/policies:/policies:ro" openpolicyagent/opa:1.0.1-static test /policies`; does not replace live OPA HTTP tests |
| Image smoke, SBOM and scan / packaging-security check | Built image startup, package inventory and report-only vulnerability matches | [`scripts/smoke_pilot_image.sh`](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/91a0bc1797a7c8086b672c456c9e4336e6e93963/scripts/smoke_pilot_image.sh); `bash scripts/smoke_pilot_image.sh` with verified Syft/Grype tools and fresh evidence directory as configured in CI |
| Compose configuration assertions | Maintenance/synthetic profile boundaries, internal control network and edge-only published ports | [`.github/workflows/ci.yml`](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/91a0bc1797a7c8086b672c456c9e4336e6e93963/.github/workflows/ci.yml), [`infra/pilot/compose.yaml`](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/91a0bc1797a7c8086b672c456c9e4336e6e93963/infra/pilot/compose.yaml); workflow `pilot-compose` validates/render-checks disposable example configuration, not a live deployment |
| Disposable Docker recovery / synthetic runtime | Valid encrypted backup becomes a running restored app; known record, authorization, write and restart persistence; cleanup | [`scripts/run_docker_recovery_drill.py`](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/91a0bc1797a7c8086b672c456c9e4336e6e93963/scripts/run_docker_recovery_drill.py); `python scripts/run_docker_recovery_drill.py --run`; requires local Linux Docker; fresh disposable destination only |

### Failures, skips and result boundaries

The initial integration `d90567c` produced **2,552 passed / 7 failed / 31 skipped**. Six inference-drill cases patched removed `inference.os` after credentials moved to `secret_inputs.read_secret`; the aggregate synthetic-suite failure had the same cause. [PR #112](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/112) fixes the synthetic harness and strengthens preservation assertions. Intermediate `1a2c5d5` then passed **2,559 / 31 skipped**, but still used PyJWT 2.13.0; it is not the final patched result. A separate fresh PyJWT 2.14.0 environment passed **118 authentication/identity/session checks**, zero skips, and `pip check`.

Each Linux backend matrix run skips nine PostgreSQL, six real Keycloak, three live OPA HTTP, two native Windows and one Tesseract case. The PostgreSQL full suite skips six Keycloak, three live OPA HTTP, two Windows, one Tesseract, one SQLite launcher and three SQLite layout/index/rebuild cases. Its recovery file runs separately before being excluded from the full suite. The Windows subset skips one POSIX launcher case. These are unavailable/inapplicable fixtures in each job, not passes; the machine receipt preserves exact test names and reasons. Repeated matrix executions are not unique aggregate coverage.

The first required PR image attempt failed before building on upstream Syft checksum-download HTTP 618. The job-only retry passed after PostgreSQL completed; checksum verification was retained. A separate same-source image retry in a cancelled duplicate push run is job-scoped evidence only, never a passing whole workflow.

Non-failing observations on merged-main CI: the existing Starlette TestClient/httpx deprecation warning and Vite chunk-size advisory remain. CI success does not mean those maintenance observations were resolved.

### Manual checks and planned acceptance

No new manual end-user browser acceptance was performed on the final merged revision. The prior manual browser section below remains historical at `f7b9059`; the current Chromium check is automated. Existing testing screenshots remain attached to their earlier revision and scope; no unrelated screenshots were copied.

Still unverified by this integration: real Keycloak/MFA ceremony, live OPA HTTP acceptance in this matrix, real OCR here, live customer/model-provider acceptance, representative model-answer quality, production cutover/rollback, actual-record/off-host backup custody, load/soak and independent accessibility/security assessment. Those are separate planned acceptance scopes, not completed CI tests.

### Preserved earlier testing evidence

The sections below retain their original revisions and measurements. Their earlier statements about absent matching CI or pending integration describe the earlier snapshot and are superseded by the approved integration above. No old pass count has been retroactively attributed to the merged source.

Reviewed **1 December 2026 (Asia/Dubai)**. [Original project repository](https://github.com/shah-hussain-bangash/nexus-ai-control).

This document contains testing information only. It inventories existing test names/types, checks, locations, commands and recorded evidence. The original inventory review did not rerun application checks; the separately dated local acceptance section below records the subsequent checks actually executed. Inventory/link validation alone is not an application test pass. The original application source and deployed settings were not modified.

## Local core acceptance — new run on 1 December 2026

**Tested local development revision:** `f7b90590df8b4f3a9f07a9c33dc3539d7f5542b4`, version 0.16.2, schema 12. This is distinct from both published main and the earlier local inventory baseline below. Windows, Python 3.14.8, Node 24.21.0, npm 11.19.0 and Chrome 158.0.8127.37. CI declares Python 3.12/Node 22. No application source changes were needed. All runtime records were disposable/synthetic.

### Automated checks executed

| Test selection / type | What it verifies | Result | Location / command |
| --- | --- | --- | --- |
| Core API/security/runtime/recovery regression | Login/logout, CSRF/Origin, roles, tenant/environment scope, independent approvals, hash/policy/expiry binding, dispatch revalidation, idempotency, unknown-result reconciliation, local startup/Windows shutdown and recovery safeguards | **252 passed, 2 skipped, zero failures/errors; 117.919 s** | Existing `backend/tests` files in command below |
| Durable execution regression | Review checkpoints, queued cancellation, uncertain effects, persisted cursor/claim recovery and concurrent flow workers | **16 passed; 8.413 s** | `backend/tests/test_durable.py`; `python -m pytest -q tests/test_durable.py --basetemp <new-dir> --junitxml <report>` |
| Supplemental local boundary harness | `test_unusable_session_is_rejected[anonymous/disabled/expired/revoked]`; `test_competing_business_workers_and_repeat_dispatch_have_one_effect` verifies one connector effect and one execution-start/verified event | **5 passed; 2.666 s** | Local acceptance folder `test_acceptance_boundaries.py`, outside app checkout; `python -m pytest -q <acceptance-folder>/test_acceptance_boundaries.py --basetemp <new-dir> --junitxml <report>` |
| Frontend unit/contract checks | Existing request builders, state contracts and bounded UI helpers | **206 passed, zero failed/skipped** | `frontend/tests/*.test.ts`; `npm.cmd test` from `frontend` |
| Fresh installation/build validation | Fresh Python requirements and locked frontend installation, dependency consistency, TypeScript/Vite compilation, schema init/migrate | **Passed** at this scope | `python -m venv .venv`; `python -m pip install -r backend/requirements-dev.txt`; `python -m pip check`; frontend `npm.cmd ci`, `npm.cmd run build`; backend `python -m nexus.cli init`, `python -m nexus.cli migrate` |

Core command, from the selected checkout's `backend`, using its new virtual environment and fresh writable test directories:

```text
python -m pytest -q tests/test_control_plane.py tests/test_session_context.py tests/test_runtime_context.py tests/test_core_environment_context.py tests/test_membership.py tests/test_operations.py tests/test_runtime_operations.py tests/test_runtime_signals.py tests/test_durable_attention.py tests/test_function_plans.py tests/test_proposal_origin.py tests/test_plan_proposals.py tests/test_local_runtime.py tests/test_windows_local_shutdown.py tests/test_isolated_recovery_copy.py tests/test_recovery_drill.py --basetemp <new-dir> --junitxml <report>
```

Skipped: `test_local_runtime.py::test_local_launcher_runs_api_worker_and_verified_action` is POSIX-specific; native Windows shutdown tests passed separately in this selection. `test_isolated_recovery_copy.py::test_dangling_destination_link_is_not_followed` needed unavailable Windows symlink privileges. Neither skip is a pass. The Starlette TestClient/httpx deprecation warning and Vite chunk-size advisory remain.

Initial pytest setup could not access the shared Windows temp folder; workspace-local `--basetemp` resolved it. Initial dependency attempts were denied by execution/network permissions; scoped approved retries succeeded. One supplemental fixture used invalid `100` rather than the required `100.00`, correctly receiving 422; the fixture was corrected and all five final checks passed. Recovery harness import and process-identification mistakes were corrected before its final run. These initial failures are not hidden or counted as passing application tests.

### Browser checks — separately executed through the real interface

Requester Chrome and a separate reviewer in-app browser used independent cookie sessions. Checked local sign-in/out; required-purpose validation; allow, deny and approval-required decisions; exact payload/policy/hash review; self-review restriction; independent approval; worker result and reference; failed, unknown and reconciled states; saved state after refresh/navigation; permission feedback; keyboard Tab/Escape; and basic narrow-screen layout.

The expired approval was a normal API-created disposable record whose expiry timestamp was deliberately moved into the past, then inspected in the browser. This is **simulated time**, not a full elapsed-duration test. The 390-pixel probe found document width 385; ledger content uses internal horizontal navigation. This is not an accessibility audit or broad device acceptance. No live IdP/MFA was exercised. Node/API tests are not substituted for these browser observations.

| Sanitized screenshot | Test observation |
| --- | --- |
| [Self-review blocked](evidence/2026-12-01-self-review.jpg) | Requester sees disabled decision controls; server enforcement tested independently |
| [Verified action](evidence/2026-12-01-verified.jpg) | Synthetic business reference and one execution attempt |
| [Expired approval](evidence/2026-12-01-expired.jpg) | Expired UI state after simulated timestamp |

### Restored-file integrity versus recovered-application usability

The local `verify_native_recovery.py` harness ran the existing CLI sequence against the **stopped synthetic browser-state databases**, with a fresh ephemeral process key:

```text
python -m nexus.cli backup-encrypted --destination <new-private-archive> --quiesced
python -m nexus.cli inspect-encrypted-backup --source <private-archive>
python -m nexus.cli recover-encrypted-sqlite --source <private-archive> --destination <new-private-restore-dir>
```

It then started an isolated recovered API and worker and used normal loopback HTTP. **All 26 final checks passed.** Six action records, two approval bindings and pre-backup audit records survived; HTTP verified known business references, verified/denied/failed/expired states, one-attempt reconciliation, independent reviewer/hash/policy binding, anonymous 401 and auditor write 403. The separate business database retained exactly three committed synthetic effects. Worker-exit supervision and same-revision restart passed; a third schema-13 fixture was refused. Source workflow records remained unchanged.

Measured seconds: backup **0.772**, integrity inspection **0.721**, restore copy **0.755**, recovered readiness **1.161**, worker-exit supervision **1.050**, compatible restart **1.126**, total exercise **10.829**. These are exercise durations, not accepted RPO/RTO. A valid archive or copied file alone does not prove usability. No production/customer database was restored; earlier-release rollback/cutover was not tested. The ephemeral key was discarded, so the retained archive is not an operational backup service.

[Sanitized current-run results](evidence/local-core-acceptance-2026-12-01.json) record counts, skips, exact revision, scope and recovery checks. Raw JUnit/logs, replay harnesses and private runtime files remain local; no credentials, database contents or application code are published here. Earlier R1–R7 security-review runs and all historical reports below remain distinct; overlapping counts must not be added.

### Planned or unverified acceptance

Live AI/document quality, customer connectors, real IdP/MFA, PostgreSQL/cloud deployment, earlier-release cutover, sustained load, full accessibility/device assessment and external alert delivery were outside this selected local milestone. The original app/deployed settings were not changed.

No matching PR-triggered Actions run was returned for the tested commit. [Application Actions](https://github.com/shah-hussain-bangash/nexus-ai-control/actions) and existing draft [PR #103](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/103) remain integration references, not proof for this tree: the tested local source has 25 later commits and a 149-file diff beyond that checked PR head. No merge occurred. Local workflow verification does not establish release integration or production readiness.


## Reviewed sources and result boundaries

- **Published source:** GitHub default-branch snapshot [573a059](https://github.com/shah-hussain-bangash/nexus-ai-control/tree/573a059b0f2d5390cf6b7659c9306c0c9a7fb948). It contains **85 backend pytest modules, 18 frontend Node test files, 1 demo-preview Node test file, 1 Chromium test module and 1 Rego test file**. These files contain **821 statically named test declarations**; parameterization, skipped fixtures and execution results are separate. A declaration count is neither a collected-case count nor a pass count.
- **Newer local review source:** branch `codex/scoped-metrics-collector`, revision `cc250381e68eca4c904bdd2c1e328cdb0d389644`. It has 81 additional test files and 6 changed shared test files relative to the published snapshot, catalogued separately below. This is a different local development line, **not a claim that its code or results are on GitHub main**. It is not a superset: the published Chromium, HTTPS sandbox, CLI-init and staging-preflight test files are absent from that local checkout.
- Except for the explicitly dated local acceptance section above, result tables and screenshots below are **historical**. Their execution dates/revisions differ. Do not add overlapping runs together or apply their pass counts to another revision.
- Optional service tests exist even when they skip. A skipped PostgreSQL, OPA, Keycloak, native-console or filesystem-permission check is not a pass.

## Automated tests

### Commands and test environments

Commands in the inventory below are replay instructions; only the explicitly dated local acceptance section above records newly executed commands. Use a disposable checkout of the stated source baseline with its test dependencies. Source files are linked at the reviewed published revision; local-only paths deliberately have no fabricated GitHub link.

| Check | Working directory | Existing command | Test requirements / scope |
| --- | --- | --- | --- |
| Backend suite | `backend/` | `python -m pytest --junitxml=test-results.xml` | [Development requirements](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/requirements-dev.txt); default [pytest discovery](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/pyproject.toml) selects `tests/`, not browser tests. Disposable SQLite fixtures; optional integration cases may skip. |
| One backend test | `backend/` | `python -m pytest tests/test_control_plane.py -q` | Substitute a listed test file; use `::test_name` to select a named case. Parametrized names collect multiple cases. |
| Frontend suite | `frontend/` | `npm ci`, then `npm test` | [Node test script](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/frontend/package.json): `node --experimental-strip-types --test tests/*.test.ts`. CI uses Node 22. These are Node checks, not browser journeys. |
| Frontend build check | `frontend/` | `npm run build` | TypeScript project build and Vite build; compilation evidence is separate from UI acceptance. |
| PowerShell combined suite | Project root | `npm.cmd test` | [Script mapping](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/package.json) delegates to [Cursor test action](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/scripts/cursor.ps1); backend pytest plus frontend tests, not the full CI matrix. |
| Policy unit tests | Project root | `opa test policies -v` | [Five named Rego cases](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/policies/nexus_test.rego); CI runs the policy directory in `openpolicyagent/opa:1.0.1-static`. Not live OPA endpoint acceptance. |
| PostgreSQL harness | Project root | `python scripts/test_postgresql.py` | [Existing harness](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/scripts/test_postgresql.py); optional integration requirements and a dedicated disposable test instance. External database fixtures require `NEXUS_TEST_DATABASE_URL` and `NEXUS_TEST_ALLOW_SCHEMA_CREATE=1`; never an application database. |
| Real IdP / OPA integration | `backend/` | `python -m pytest tests/test_keycloak_integration.py tests/test_opa_integration.py -q` | Dedicated Keycloak fixture via `NEXUS_KEYCLOAK_HOME`, Java, and trusted OPA binary via `OPA_BIN`; see [test-only integration setup](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/INTEGRATION_TESTS.md). |
| Authenticated Chromium journey | Project root / then `backend/` | `npm --prefix frontend ci` and `npm --prefix frontend run build`; install `backend/requirements-browser.txt` and Chromium; then `python -m pytest browser_tests --junitxml=browser-results.xml` from backend | Separate fixture starts disposable API, synthetic connector and real worker. CI installs Chromium with `python -m playwright install --with-deps chromium`. Not included by default pytest testpaths. |
| Windows launcher / shutdown | `backend/` | `python -m pytest tests/test_windows_local_shutdown.py tests/test_local_runtime.py --junitxml=windows-local-results.xml` | Native Windows console/process cases are platform dependent; POSIX checks are separate. |
| Roadmap consistency check | Project root | `python scripts/export_production_roadmap.py --check` | Generated testing/acceptance-state consistency, not production acceptance. |
| Pilot image smoke / scan | Project root, Linux shell | `bash scripts/smoke_pilot_image.sh` | Docker and configured Syft/Grype tools; creates disposable smoke evidence. A scan job success does not mean vulnerability findings are resolved. |
| Pilot Compose validation | Project root, prepared CI fixture environment | `docker compose -f infra/pilot/compose.yaml config -q` | [CI definition](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/.github/workflows/ci.yml) also asserts internal-network and published-port boundaries on rendered JSON. Configuration validation is not deployment. |

### Published backend pytest suites

Every row identifies an existing suite and representative properties it asserts. Commands in this table run from `backend/`. Individual case names are retained in the expandable index below.

| Test suite / file | Type | What it verifies (examples) | Command |
| --- | --- | --- | --- |
| [backend/tests/test_agent_drill.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_agent_drill.py) | Synthetic exercise/harness regression | full agent drill ignores operator settings and external transports; existing directory is not reused. | `python -m pytest tests/test_agent_drill.py -q` |
| [backend/tests/test_answer_drill.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_answer_drill.py) | Synthetic exercise/harness regression | Mock/local-answer exercise isolation and narrow grading controls; a harness pass does not establish language quality. | `python -m pytest tests/test_answer_drill.py -q` |
| [backend/tests/test_arabic_search.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_arabic_search.py) | Retrieval/numerical/API regression | common arabic search variants share tokens; normalization does not translate stem or fold unrelated letters. | `python -m pytest tests/test_arabic_search.py -q` |
| [backend/tests/test_archive_member_bounds.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_archive_member_bounds.py) | File/crypto/integrity and recovery regression | overflow stops at fifth member without parsing tail or extracting; first unsafe member stops layout validation. | `python -m pytest tests/test_archive_member_bounds.py -q` |
| [backend/tests/test_backup_destination.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_backup_destination.py) | File/crypto/integrity and recovery regression | existing leaf is preserved without reading source; destination is not resolved before checking its entry. | `python -m pytest tests/test_backup_destination.py -q` |
| [backend/tests/test_backup_drill.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_backup_drill.py) | File/crypto/integrity and recovery regression | full drill ignores operator data and key and restores module views; existing directory is not reused. | `python -m pytest tests/test_backup_drill.py -q` |
| [backend/tests/test_backup_manifest.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_backup_manifest.py) | File/crypto/integrity and recovery regression | empty manifest cannot pass without control snapshot; invalid manifest metadata is rejected. | `python -m pytest tests/test_backup_manifest.py -q` |
| [backend/tests/test_backup_manifest_bounds.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_backup_manifest_bounds.py) | File/crypto/integrity and recovery regression | bad manifest is rejected without exposing or copying files; manifest at byte limit still passes metadata inspection. | `python -m pytest tests/test_backup_manifest_bounds.py -q` |
| [backend/tests/test_backup_publication.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_backup_publication.py) | File/crypto/integrity and recovery regression | replacement file is not deleted after publication failure; failed publication retains artifact hides details and blocks retry. | `python -m pytest tests/test_backup_publication.py -q` |
| [backend/tests/test_backup_relationships.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_backup_relationships.py) | File/crypto/integrity and recovery regression | inspection rejects invalid links despite matching checksums; valid and optional relationships remain readable. | `python -m pytest tests/test_backup_relationships.py -q` |
| [backend/tests/test_backup_source_access.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_backup_source_access.py) | File/crypto/integrity and recovery regression | source connection is read only with escaped absolute uri; source disappearing after preflight is not recreated. | `python -m pytest tests/test_backup_source_access.py -q` |
| [backend/tests/test_backup_streaming_checksums.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_backup_streaming_checksums.py) | File/crypto/integrity and recovery regression | metadata retains exact sha256 and size using bounded reads; length change during checksum is rejected with a bounded read. | `python -m pytest tests/test_backup_streaming_checksums.py -q` |
| [backend/tests/test_business_connector.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_business_connector.py) | Pytest unit/API regression | HTTP contract headers, TLS/destination binding, minimized results and fail-closed handling without unsafe retries. | `python -m pytest tests/test_business_connector.py -q` |
| [backend/tests/test_business_sandbox.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_business_sandbox.py) | Loopback HTTPS integration | A disposable real loopback HTTPS purchase commits once, loses its response and is reconciled without a second purchase. | `python -m pytest tests/test_business_sandbox.py -q` |
| [backend/tests/test_check_evidence.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_check_evidence.py) | Pytest unit/API regression | verified report checksum privacy and read only snapshot; unresolved reports preserve uncertainty and recorded destination. | `python -m pytest tests/test_check_evidence.py -q` |
| [backend/tests/test_ci_postgresql_recovery.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_ci_postgresql_recovery.py) | Optional PostgreSQL integration/recovery | CI-only dump/restore rehearsal safeguards and isolated restored-application checks; not live recovery acceptance. | `python -m pytest tests/test_ci_postgresql_recovery.py -q` |
| [backend/tests/test_cli_init_configuration.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_cli_init_configuration.py) | Pytest unit/API regression | local init only creates env when secrets need generation. | `python -m pytest tests/test_cli_init_configuration.py -q` |
| [backend/tests/test_connector_checks.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_connector_checks.py) | Pytest unit/API regression | supplier check uses governed outbox and worker with no intake network; replay and recovery never admit a second action or cancel admitted work. | `python -m pytest tests/test_connector_checks.py -q` |
| [backend/tests/test_control_plane.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_control_plane.py) | Authorization/scope/API regression | Authentication, role/CSRF checks, approval separation, policy changes and governed-action dispatch/reconciliation. | `python -m pytest tests/test_control_plane.py -q` |
| [backend/tests/test_core_environment_context.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_core_environment_context.py) | Authorization/scope/API regression | bound helpers follow context without falling back to staging; unbound background helpers require explicit context. | `python -m pytest tests/test_core_environment_context.py -q` |
| [backend/tests/test_document_environment_context.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_document_environment_context.py) | Authorization/scope/API regression | document corpus chunks and cached acl follow bound context; lexical search excludes chunks from old document revision. | `python -m pytest tests/test_document_environment_context.py -q` |
| [backend/tests/test_document_lifecycle.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_document_lifecycle.py) | Pytest unit/API regression | replace is atomic idempotent preserves acl and invalidates citations; replace requires current version csrf author and valid content. | `python -m pytest tests/test_document_lifecycle.py -q` |
| [backend/tests/test_documents.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_documents.py) | Pytest unit/API regression | ingestion real content chunks hashes and acl filtered search; access updates take effect before search and deletion removes chunks. | `python -m pytest tests/test_documents.py -q` |
| [backend/tests/test_durable.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_durable.py) | Pytest unit/API regression | durable procurement waits for two independent gates and finishes; run idempotency pins payload and requires csrf role tenant. | `python -m pytest tests/test_durable.py -q` |
| [backend/tests/test_durable_claim_deadlines.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_durable_claim_deadlines.py) | Pytest unit/API regression | late claim cannot advance cursor or submit a business intent; claim just before deadline can complete a checkpoint. | `python -m pytest tests/test_durable_claim_deadlines.py -q` |
| [backend/tests/test_encrypted_backup.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_encrypted_backup.py) | File/crypto/integrity and recovery regression | encrypted backup authentication inspection and no overwrite; wrong key tampering and truncation rejected before restore. | `python -m pytest tests/test_encrypted_backup.py -q` |
| [backend/tests/test_environment_asset_copy.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_environment_asset_copy.py) | Authorization/scope/API regression | copy creates only a new target draft and origin revision; replay recovery and cancel completed copy return one immutable outcome. | `python -m pytest tests/test_environment_asset_copy.py -q` |
| [backend/tests/test_environment_membership.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_environment_membership.py) | Authorization/scope/API regression | revoke and grant preserve account and require fresh login; preparing membership never enables runtime and archived is read only. | `python -m pytest tests/test_environment_membership.py -q` |
| [backend/tests/test_environment_retirement.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_environment_retirement.py) | Authorization/scope/API regression | retirement retains all environment records and disables runtime permanently; retirement requires exact typed key and keeps paused state on error. | `python -m pytest tests/test_environment_retirement.py -q` |
| [backend/tests/test_environment_runtime.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_environment_runtime.py) | Authorization/scope/API regression | pause resume retains records and only revokes selected target sessions; unfinished or unknown work blocks pause without changing state. | `python -m pytest tests/test_environment_runtime.py -q` |
| [backend/tests/test_environments.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_environments.py) | Authorization/scope/API regression | default environment preserves current runtime and members; registered environment cannot activate or switch runtime. | `python -m pytest tests/test_environments.py -q` |
| [backend/tests/test_evidence_verifier.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_evidence_verifier.py) | File/crypto/integrity and recovery regression | actual export verifies offline without changing lookup outcome; checksum tampering is detected and recomputed checksums do not authenticate. | `python -m pytest tests/test_evidence_verifier.py -q` |
| [backend/tests/test_extraction_results.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_extraction_results.py) | Parser/API negative and boundary regression | non object result is failed and does not block next file; unrecognized error and untrusted metadata are not persisted. | `python -m pytest tests/test_extraction_results.py -q` |
| [backend/tests/test_function_plans.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_function_plans.py) | Pytest unit/API regression | all module function plans save with real revisions; catalog has 216 unique function screens. | `python -m pytest tests/test_function_plans.py -q` |
| [backend/tests/test_hybrid.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_hybrid.py) | Retrieval/numerical/API regression | real lsa recovers cooccurrence and hybrid scores; idempotency recovery and cross account scope. | `python -m pytest tests/test_hybrid.py -q` |
| [backend/tests/test_hybrid_completion.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_hybrid_completion.py) | Retrieval/numerical/API regression | source write cannot cross completion check and saved response; source change committed during compute fences complete result. | `python -m pytest tests/test_hybrid_completion.py -q` |
| [backend/tests/test_inference.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_inference.py) | Mock-provider/API regression | Mock HTTP provider contracts, budgets, replay, uncertainty and access checks; not generated-answer quality. | `python -m pytest tests/test_inference.py -q` |
| [backend/tests/test_inference_documents.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_inference_documents.py) | Mock-provider/API regression | indexed library evidence reaches selected model; document opt out never sends library text. | `python -m pytest tests/test_inference_documents.py -q` |
| [backend/tests/test_inference_drill.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_inference_drill.py) | Synthetic exercise/harness regression | full drill ignores private operator config and restores patches; existing directory is not reused. | `python -m pytest tests/test_inference_drill.py -q` |
| [backend/tests/test_inference_environment_context.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_inference_environment_context.py) | Mock-provider/API regression | workspace budget is shared but call results are context scoped; competing environments cannot multiply workspace budget. | `python -m pytest tests/test_inference_environment_context.py -q` |
| [backend/tests/test_inference_guardrail_capacity.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_inference_guardrail_capacity.py) | Mock-provider/API regression | every rule up to capacity is enforced; surplus blocking rule cannot be silently skipped. | `python -m pytest tests/test_inference_guardrail_capacity.py -q` |
| [backend/tests/test_inference_guardrail_order.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_inference_guardrail_order.py) | Mock-provider/API regression | redaction cannot bypass original input block; reviewed archive allows same intent with redaction still applied. | `python -m pytest tests/test_inference_guardrail_order.py -q` |
| [backend/tests/test_inference_required_documents.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_inference_required_documents.py) | Mock-provider/API regression | no document match stops before provider or reservation; out of scope or deleted source cannot admit request. | `python -m pytest tests/test_inference_required_documents.py -q` |
| [backend/tests/test_ingestion.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_ingestion.py) | Parser/API negative and boundary regression | real docx extraction review publication acl and provenance; intake idempotency recovery archive and no resurrection. | `python -m pytest tests/test_ingestion.py -q` |
| [backend/tests/test_ingestion_completion_deadlines.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_ingestion_completion_deadlines.py) | Parser/API negative and boundary regression | expired completion never becomes reviewable; completion immediately before deadline is still reviewable. | `python -m pytest tests/test_ingestion_completion_deadlines.py -q` |
| [backend/tests/test_ingestion_drill.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_ingestion_drill.py) | Synthetic exercise/harness regression | real parser drill ignores operator config and network; existing directory cannot be reused. | `python -m pytest tests/test_ingestion_drill.py -q` |
| [backend/tests/test_interfaces.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_interfaces.py) | Pytest unit/API regression | all roadmap modules have complete interface contracts; each module persists and previews without runtime effects. | `python -m pytest tests/test_interfaces.py -q` |
| [backend/tests/test_isolated_recovery_copy.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_isolated_recovery_copy.py) | File/crypto/integrity and recovery regression | authenticated copy preserves all fixture records without activation; existing destination is never replaced. | `python -m pytest tests/test_isolated_recovery_copy.py -q` |
| [backend/tests/test_keycloak_integration.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_keycloak_integration.py) | Optional real-IdP integration | Real authorization-code/PKCE, membership, TOTP and TLS rejection checks in a disposable IdP fixture. | `python -m pytest tests/test_keycloak_integration.py -q` |
| [backend/tests/test_knowledge_drill.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_knowledge_drill.py) | Synthetic exercise/harness regression | combined drill uses real worker without operator config or network; broken ranker cannot pass combined exercise. | `python -m pytest tests/test_knowledge_drill.py -q` |
| [backend/tests/test_local_pilot_check.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_local_pilot_check.py) | Pytest unit/API regression | wildcard missing and foreign bindings cannot pass; socket table filters local ports and recognizes ipv6 wildcards. | `python -m pytest tests/test_local_pilot_check.py -q` |
| [backend/tests/test_local_runtime.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_local_runtime.py) | Static HTTP/process regression | root illustrations are files not spa html; missing asset is 404 and extensionless route still loads. | `python -m pytest tests/test_local_runtime.py -q` |
| [backend/tests/test_local_switching.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_local_switching.py) | Pytest unit/API regression | reviewed empty activation adds only a disabled purchase policy; switching preserves separate documents and keys and invalidates old frames. | `python -m pytest tests/test_local_switching.py -q` |
| [backend/tests/test_maintenance_schema_guard.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_maintenance_schema_guard.py) | Pytest unit/API regression | preview enforces read only access and preserves all records; cli routes maintenance without initialization or migration. | `python -m pytest tests/test_maintenance_schema_guard.py -q` |
| [backend/tests/test_membership.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_membership.py) | Authorization/scope/API regression | provisioning is idempotent private and owner scoped; role change and offboarding revoke existing sessions. | `python -m pytest tests/test_membership.py -q` |
| [backend/tests/test_offline_backup_inspection.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_offline_backup_inspection.py) | File/crypto/integrity and recovery regression | offline inspection accepts new and legacy inputs; inspection requires one input before settings. | `python -m pytest tests/test_offline_backup_inspection.py -q` |
| [backend/tests/test_oidc_security.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_oidc_security.py) | Authorization/scope/API regression | oidc server side pkce and success; oidc invalid claims never create session. | `python -m pytest tests/test_oidc_security.py -q` |
| [backend/tests/test_ollama.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_ollama.py) | Mock-provider/API regression | opt in has no hosted budget or secret requirement; operator settings reject unsafe local configuration. | `python -m pytest tests/test_ollama.py -q` |
| [backend/tests/test_opa_integration.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_opa_integration.py) | Optional real-OPA HTTP integration | The actual local OPA HTTP service governs allowed, approval-required and denied test actions. | `python -m pytest tests/test_opa_integration.py -q` |
| [backend/tests/test_operational_ui.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_operational_ui.py) | Pytest unit/API regression | operational plan persists domain fields and state events; failed ui scenarios cannot advance operational state. | `python -m pytest tests/test_operational_ui.py -q` |
| [backend/tests/test_operations.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_operations.py) | Pytest unit/API regression | keyset pages include ties without duplicates; search happens before limit and searches details. | `python -m pytest tests/test_operations.py -q` |
| [backend/tests/test_paused_review_expiry.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_paused_review_expiry.py) | Pytest unit/API regression | due review expires run and checkpoint even when paused; timely paused review resumes without extending deadline. | `python -m pytest tests/test_paused_review_expiry.py -q` |
| [backend/tests/test_postgresql_concurrency.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_postgresql_concurrency.py) | Optional PostgreSQL integration/recovery | Concurrent worker/admission/schema operations and database tenant constraints on disposable PostgreSQL schemas. | `python -m pytest tests/test_postgresql_concurrency.py -q` |
| [backend/tests/test_precision_targets.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_precision_targets.py) | Retrieval/numerical/API regression | opted target changes case and suite status without changing recall; unset and null targets keep legacy fingerprint and replay without reranking. | `python -m pytest tests/test_precision_targets.py -q` |
| [backend/tests/test_ranking_results.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_ranking_results.py) | Retrieval/numerical/API regression | non object ranking failures release capacity and replay without rerun; unknown ranking error details are not saved or returned. | `python -m pytest tests/test_ranking_results.py -q` |
| [backend/tests/test_readiness_history.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_readiness_history.py) | Pytest unit/API regression | readiness delivery and acceptance separate; partial capability cannot be attested complete. | `python -m pytest tests/test_readiness_history.py -q` |
| [backend/tests/test_recovery_drill.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_recovery_drill.py) | File/crypto/integrity and recovery regression | recovered api preserves operator data key and module views; existing workspace not reused. | `python -m pytest tests/test_recovery_drill.py -q` |
| [backend/tests/test_rejected_request_events.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_rejected_request_events.py) | Pytest unit/API regression | size rejection emits one private safe correlated event; rejection event is recorded even if response send fails. | `python -m pytest tests/test_rejected_request_events.py -q` |
| [backend/tests/test_remaining_environment_context.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_remaining_environment_context.py) | Authorization/scope/API regression | readiness evidence versions and acceptance stay in context; readiness internal helper requires bound or explicit environment. | `python -m pytest tests/test_remaining_environment_context.py -q` |
| [backend/tests/test_request_key_migration.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_request_key_migration.py) | Pytest unit/API regression | populated upgrade preserves all records receipts sessions and budget; each runtime namespace allows other environment but rejects same context duplicates. | `python -m pytest tests/test_request_key_migration.py -q` |
| [backend/tests/test_retrieval_comparison.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_retrieval_comparison.py) | Retrieval/numerical/API regression | Saved-suite direction/cohort compatibility, source changes and detected retrieval regressions. | `python -m pytest tests/test_retrieval_comparison.py -q` |
| [backend/tests/test_retrieval_drill.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_retrieval_drill.py) | Synthetic exercise/harness regression | complete drill ignores operator settings and external transports; existing directory is never reused. | `python -m pytest tests/test_retrieval_drill.py -q` |
| [backend/tests/test_retrieval_language_metrics.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_retrieval_language_metrics.py) | Retrieval/numerical/API regression | metrics separate languages and use positive and negative denominators; language labels are manual and omitted labels are never inferred. | `python -m pytest tests/test_retrieval_language_metrics.py -q` |
| [backend/tests/test_retrieval_precision.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_retrieval_precision.py) | Retrieval/numerical/API regression | precision counts distinct returned documents and preserves order; negative cases have no precision but preserve unlisted sources. | `python -m pytest tests/test_retrieval_precision.py -q` |
| [backend/tests/test_runtime_context.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_runtime_context.py) | Authorization/scope/API regression | existing sessions lose access when assignment is removed; password login cannot recreate a removed assignment. | `python -m pytest tests/test_runtime_context.py -q` |
| [backend/tests/test_runtime_operations.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_runtime_operations.py) | Pytest unit/API regression | Backup consistency acknowledgement/integrity and chunked-request size/correlation-header checks. | `python -m pytest tests/test_runtime_operations.py -q` |
| [backend/tests/test_runtime_signals.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_runtime_signals.py) | Pytest unit/API regression | Tenant-scoped signal privacy and the default-disabled header-token metrics gate. | `python -m pytest tests/test_runtime_signals.py -q` |
| [backend/tests/test_session_context.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_session_context.py) | Authorization/scope/API regression | current context is session owned and not an authentication secret; selection is csrf protected versioned acknowledgement only. | `python -m pytest tests/test_session_context.py -q` |
| [backend/tests/test_staging_preflight.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_staging_preflight.py) | Pytest unit/API regression | staging origin rejects insecure or non origin urls; origin normalizes optional trailing slash. | `python -m pytest tests/test_staging_preflight.py -q` |
| [backend/tests/test_synthetic_drill.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_synthetic_drill.py) | Synthetic exercise/harness regression | full synthetic drill ignores operator config and never uses http; existing directory is refused without touching files. | `python -m pytest tests/test_synthetic_drill.py -q` |
| [backend/tests/test_synthetic_suite.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_synthetic_suite.py) | Synthetic exercise/harness regression | fixed children use separate directories and ignore operator configuration; child failure cannot pass and other drills continue. | `python -m pytest tests/test_synthetic_suite.py -q` |
| [backend/tests/test_windows_local_shutdown.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_windows_local_shutdown.py) | Windows console/process integration | Hidden Windows console Ctrl+C stops only owned API/worker processes after a synthetic action. | `python -m pytest tests/test_windows_local_shutdown.py -q` |
| [backend/tests/test_workbench.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_workbench.py) | Pytest unit/API regression | starter is opt in idempotent and never creates connections; asset revisions compare and swap and preserve history. | `python -m pytest tests/test_workbench.py -q` |
| [backend/tests/test_workbench_environment_context.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_workbench_environment_context.py) | Authorization/scope/API regression | internal asset lifecycle history and run keep environment; starter is idempotent within each internal environment. | `python -m pytest tests/test_workbench_environment_context.py -q` |
| [backend/tests/test_workflow_copy.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/tests/test_workflow_copy.py) | Pytest unit/API regression | workflow copy rebinds all references and keeps dependencies unchanged; workflow copy rejects unreviewed missing or changed reference mappings. | `python -m pytest tests/test_workflow_copy.py -q` |

### Published frontend Node suites

Commands here run from `frontend/`. These tests verify request/data/state helpers and contracts; do not describe them as browser automation or manual visual acceptance.

| Test suite / file | Type | What it verifies (examples) | Command |
| --- | --- | --- | --- |
| [frontend/tests/connectorCheck.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/frontend/tests/connectorCheck.test.ts) | Node unit/contract regression | supplier review pins the connector and granted route without accepting operation or URL fields; synthetic verification and uncertain results never imply customer acceptance. | `node --experimental-strip-types --test tests/connectorCheck.test.ts` |
| [frontend/tests/environmentAssetCopy.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/frontend/tests/environmentAssetCopy.test.ts) | Node unit/contract regression | workflow review requires every referenced step exactly once and pins target versions; standalone copy payloads preserve their original protocol and workflow outcomes are accepted. | `node --experimental-strip-types --test tests/environmentAssetCopy.test.ts` |
| [frontend/tests/environmentMembership.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/frontend/tests/environmentMembership.test.ts) | Node unit/contract regression | assignment confirmation pins both environment and member revisions; protected owners, archived environments and preview snapshots have no writes. | `node --experimental-strip-types --test tests/environmentMembership.test.ts` |
| [frontend/tests/environmentRecovery.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/frontend/tests/environmentRecovery.test.ts) | Node unit/contract regression | runtime recovery never crosses workspace, user, environment or request kind; legacy staging metadata stays recoverable without copying prompts or changing its key. | `node --experimental-strip-types --test tests/environmentRecovery.test.ts` |
| [frontend/tests/environmentRuntime.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/frontend/tests/environmentRuntime.test.ts) | Node unit/contract regression | retirement requires a paused snapshot, review and exact typed key; reviewed runtime control pins the environment version and selected-session count. | `node --experimental-strip-types --test tests/environmentRuntime.test.ts` |
| [frontend/tests/environmentSetup.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/frontend/tests/environmentSetup.test.ts) | Node unit/contract regression | preparation validates keys and audit reasons before sending a request; archive and restore preserve the reviewed version. | `node --experimental-strip-types --test tests/environmentSetup.test.ts` |
| [frontend/tests/environmentSwitch.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/frontend/tests/environmentSwitch.test.ts) | Node unit/contract regression | activation requires an assigned owner, local availability, an empty preparing namespace and review; selection carries both reviewed revisions and the current session binding. | `node --experimental-strip-types --test tests/environmentSwitch.test.ts` |
| [frontend/tests/functionPlans.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/frontend/tests/functionPlans.test.ts) | Node unit/contract regression | all 216 function screens have valid domain controls, role guidance, states and handoff; UI review phase requires manual acceptance and remains a planning phase. | `node --experimental-strip-types --test tests/functionPlans.test.ts` |
| [frontend/tests/inferenceRecovery.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/frontend/tests/inferenceRecovery.test.ts) | Node unit/contract regression | a reload recovers only scoped key and fingerprint metadata; invalid or corrupt recovery state is ignored. | `node --experimental-strip-types --test tests/inferenceRecovery.test.ts` |
| [frontend/tests/interfaceDesign.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/frontend/tests/interfaceDesign.test.ts) | Node unit/contract regression | all 18 module defaults have a complete valid configuration; references, URLs and lists reject unsafe or incomplete values. | `node --experimental-strip-types --test tests/interfaceDesign.test.ts` |
| [frontend/tests/liveRequests.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/frontend/tests/liveRequests.test.ts) | Node unit/contract regression | procurement requests preserve the independent gate and governed payload boundaries; real document intake rejects PDF, path names and oversized files. | `node --experimental-strip-types --test tests/liveRequests.test.ts` |
| [frontend/tests/operationalModel.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/frontend/tests/operationalModel.test.ts) | Node unit/contract regression | all 18 dedicated operational experiences have valid defaults and executable transition graphs; run pause resume cancel retry and rollback follow valid states. | `node --experimental-strip-types --test tests/operationalModel.test.ts` |
| [frontend/tests/precisionTargets.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/frontend/tests/precisionTargets.test.ts) | Node unit/contract regression | legacy and disabled targets preserve the original request shape; whole percentage targets including zero and one hundred remain explicit. | `node --experimental-strip-types --test tests/precisionTargets.test.ts` |
| [frontend/tests/productExperience.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/frontend/tests/productExperience.test.ts) | Node unit/contract regression | the product baseline covers each catalog area once and every journey target exists; all catalog functions support valid examples while refusing malformed numeric, reference and choice inputs. | `node --experimental-strip-types --test tests/productExperience.test.ts` |
| [frontend/tests/runIntent.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/frontend/tests/runIntent.test.ts) | Node unit/contract regression | a new acknowledged intent gets a fresh key even with identical fields; an uncertain response retains its key for a retry, including after commit. | `node --experimental-strip-types --test tests/runIntent.test.ts` |
| [frontend/tests/sessionContext.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/frontend/tests/sessionContext.test.ts) | Node unit/contract regression | context changes invalidate old requests while repeated discovery preserves the epoch; new sessions and identities reset the context; invalid discovery cannot replace it. | `node --experimental-strip-types --test tests/sessionContext.test.ts` |
| [frontend/tests/supplierEvidence.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/frontend/tests/supplierEvidence.test.ts) | Node unit/contract regression | Python and browser canonical checksums match for Unicode and nested values; valid unsigned report retains unresolved outcome. | `node --experimental-strip-types --test tests/supplierEvidence.test.ts` |
| [frontend/tests/uiHandoff.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/frontend/tests/uiHandoff.test.ts) | Node unit/contract regression | UI handoff round-trip preserves bounded records and complete review checklists; handoffs cannot move between account or organization scopes. | `node --experimental-strip-types --test tests/uiHandoff.test.ts` |

### Published demo-preview Node tests

The [`demo-preview/tests/runIntent.test.ts`](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/demo-preview/tests/runIntent.test.ts) suite contains five Node tests of synthetic request-key and feedback behavior. It is separate from the 18 `frontend/` Node test files and is not included in the pinned [CI workflow](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/.github/workflows/ci.yml).

- `a new acknowledged intent gets a fresh key even with identical fields` — checks separate acknowledged requests get distinct keys.
- `an uncertain response retains its key for a retry, including after commit` — checks recovery after a simulated lost response and prevents a duplicate simulated effect.
- `different payloads do not share an uncertain request key` — checks retry keys remain separate.
- `an incomplete acknowledgement must not retire the recovery key` — checks the key is retained when acknowledgement is incomplete.
- `success feedback identifies the actual reference and independent review state` — checks displayed outcome and review messages.

From `demo-preview/`, install its dependencies with `npm ci`, then run `npm test`; its [package script](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/demo-preview/package.json) uses Node's `--experimental-strip-types` test runner. No result for this suite was established during the inventory recheck.

### Browser and Rego suites

Browser command runs from `backend/`; Rego command runs from project root.

| Test suite / file | Type | What it verifies (examples) | Command |
| --- | --- | --- | --- |
| [backend/browser_tests/test_governed_purchase.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/backend/browser_tests/test_governed_purchase.py) | Chromium end-to-end (real local API/worker) | Two Chromium accounts submit/review one governed request; self-approval is disabled, the worker verifies one synthetic effect and page exceptions are absent. | `python -m pytest browser_tests/test_governed_purchase.py -q` |
| [policies/nexus_test.rego](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/policies/nexus_test.rego) | Rego policy unit | read allowed; unknown denied. | `opa test policies -v` |

### Existing scripted checks and synthetic exercises

The following commands are defined in the published [root package scripts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/package.json). PowerShell wrappers use the project's existing virtual environment. They are not executions performed for this inventory.

| Command (project root) | Test entry / location | What the check exercises |
| --- | --- | --- |
| `npm.cmd run test:connector` | [scripts/run_synthetic_connector_drill.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/scripts/run_synthetic_connector_drill.py) | Synthetic supplier lookup, governed admission, evidence and scope checks; no customer endpoint. |
| `npm.cmd run test:retrieval` | [scripts/run_synthetic_retrieval_drill.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/scripts/run_synthetic_retrieval_drill.py) | Disposable keyword retrieval and source-access controls. |
| `npm.cmd run test:knowledge` | [scripts/run_synthetic_retrieval_drill.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/scripts/run_synthetic_retrieval_drill.py) with `--include-hybrid` | Local LSA/BM25 plus lexical retrieval exercise; not neural/provider or answer-quality acceptance. |
| `npm.cmd run test:ingestion` | [scripts/run_synthetic_ingestion_drill.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/scripts/run_synthetic_ingestion_drill.py) | Disposable DOCX/PDF intake, extraction and review controls; OCR acceptance remains distinct. |
| `npm.cmd run test:agents` | [scripts/run_synthetic_agent_drill.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/scripts/run_synthetic_agent_drill.py) | Bounded durable workflow checkpoints, approval/recovery and synthetic deadlines. |
| `npm.cmd run test:inference` | [scripts/run_synthetic_inference_drill.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/scripts/run_synthetic_inference_drill.py) | HTTP mock transport, inference admission/accounting and uncertainty; no live provider. |
| `npm.cmd run test:backup` | [scripts/run_synthetic_backup_drill.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/scripts/run_synthetic_backup_drill.py) | Disposable SQLite snapshot/encryption/inspection safeguards; not a live application restore. |
| `npm.cmd run test:recovery` | [scripts/run_synthetic_recovery_drill.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/scripts/run_synthetic_recovery_drill.py) | Isolated encrypted SQLite recovery and recovered API checks; no active database overwrite or measured deployment RPO/RTO. |
| `npm.cmd run test:synthetic` | [scripts/run_synthetic_suite.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/scripts/run_synthetic_suite.py) | Fixed eight-child suite: connector, retrieval, knowledge, ingestion, agents, inference, backup and recovery. Child counts overlap individual runs. |
| `npm.cmd run test:answers` | [scripts/run_synthetic_answer_drill.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/scripts/run_synthetic_answer_drill.py) | Fixed English/Arabic mock-answer controls and narrow grading checks; not independent model-quality acceptance. |
| `npm.cmd run test:answers:local` | Same entry with `--local-ollama` | Explicit opt-in to an already installed loopback model; no model download. This is not a default offline unit test. |
| `npm.cmd run pilot:check` | [scripts/check_local_pilot.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/scripts/check_local_pilot.py) | Read-only loopback health, anonymous denial and listener checks. Not continuous monitoring. |
| `python scripts/check_staging.py APPROVED_HTTPS_ORIGIN --expected-schema EXPECTED_SCHEMA` | [scripts/check_staging.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/scripts/check_staging.py) | Target-authorized read-only HTTPS/pilot preflight; optional metrics check requires an approved credential. Placeholder values must be replaced for a separately approved staging test. |
| `npm.cmd run evidence:verify -- <existing-report.json>` | [scripts/verify_supplier_evidence.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/scripts/verify_supplier_evidence.py) | Existing unsigned supplier-evidence checksum/format verification; does not authenticate origin or accept production. |

The local review checkout additionally defines `check:docker-recovery` and `test:docker-recovery` in `package.json`, backed by `scripts/run_docker_recovery_drill.py` and `.github/workflows/docker-recovery.yml`. Those paths/commands are **local review-source checks, not present in the reviewed public main snapshot**. The rehearsal uses a disposable image, fixture and isolated restored API; its presence is not a claim that it ran during this review.

### Newer local-only suites

These 81 additional files exist at local revision `cc250381e68eca4c904bdd2c1e328cdb0d389644`. Their command directories follow the same backend/frontend rules above. They require that review checkout; copying these paths into the published main checkout will not create the missing tests. Descriptions identify intended assertions, not new observed pass results.

| Test suite / file | Type | What it verifies (examples) | Command |
| --- | --- | --- | --- |
| `backend/tests/test_alert_notifications.py` | Pytest unit/API regression | disabled by default and reads do not contact receiver; signed scoped payload acknowledgement and no duplicate delivery. | `python -m pytest tests/test_alert_notifications.py -q` |
| `backend/tests/test_alert_routing.py` | Pytest unit/API regression | default off reads and idle dispatch do not create work; monitor only queues and dispatch claims before transport. | `python -m pytest tests/test_alert_routing.py -q` |
| `backend/tests/test_answer_evaluation.py` | Pytest unit/API regression | demo is bilingual and never model acceptance; failures are counted per language even with other positive labels. | `python -m pytest tests/test_answer_evaluation.py -q` |
| `backend/tests/test_answer_reviews.py` | Pytest unit/API regression | independent saved answer review is read only until confirmed and idempotent; author role csrf and tenant boundaries. | `python -m pytest tests/test_answer_reviews.py -q` |
| `backend/tests/test_audit_retention.py` | Pytest unit/API regression | default is off and expiry does not remove payload; preview and confirmed apply preserve audit and replay receipt. | `python -m pytest tests/test_audit_retention.py -q` |
| `backend/tests/test_authorized_neural_search.py` | Pytest unit/API regression | disabled by default and explicit operator settings; real client checks digest before text and after embedding. | `python -m pytest tests/test_authorized_neural_search.py -q` |
| `backend/tests/test_billing_reviews.py` | Pytest unit/API regression | matching fields snapshot and recovery never contact provider or adjust ledger; discrepancy sign and optional coverage are explicit. | `python -m pytest tests/test_billing_reviews.py -q` |
| `backend/tests/test_business_reference.py` | Pytest unit/API regression | atomic purchase replay changed body and read only reconciliation; supplier read receipt and cross action key conflict. | `python -m pytest tests/test_business_reference.py -q` |
| `backend/tests/test_collector_metrics.py` | Credential/filesystem/API security regression | disabled by default and owner status contains no binding values; cookie free token reads only fixed scope and ignores no browser selection. | `python -m pytest tests/test_collector_metrics.py -q` |
| `backend/tests/test_cost_groups.py` | Pytest unit/API regression | default unassigned report is read only and redacted; group and unassigned totals partition all states and exact scope. | `python -m pytest tests/test_cost_groups.py -q` |
| `backend/tests/test_csv_intake.py` | Parser/API negative and boundary regression | csv preserves literal cells quoted commas multiline bom and bilingual text; csv bounds and invalid inputs fail without partial text. | `python -m pytest tests/test_csv_intake.py -q` |
| `backend/tests/test_docker_recovery_tooling.py` | File/crypto/integrity and recovery regression | docker unicode output and undecodable diagnostics do not break success; build progress is discarded without decoding arbitrary bytes. | `python -m pytest tests/test_docker_recovery_tooling.py -q` |
| `backend/tests/test_document_copies.py` | Pytest unit/API regression | exact text across metadata and read only receipt; only visible copies are counted and paged. | `python -m pytest tests/test_document_copies.py -q` |
| `backend/tests/test_durable_attention.py` | Pytest unit/API regression | normal queued and successful work does not enter attention queue; independent review and pending business approval are both visible. | `python -m pytest tests/test_durable_attention.py -q` |
| `backend/tests/test_durable_conditions.py` | Pytest unit/API regression | match keeps both independent approval gates and one purchase; nonmatch skips purchase and reports route without supplier values. | `python -m pytest tests/test_durable_conditions.py -q` |
| `backend/tests/test_durable_evidence.py` | Pytest unit/API regression | completed snapshot is checksummed private and read only; checkpoint review and pending purchase remain separate. | `python -m pytest tests/test_durable_evidence.py -q` |
| `backend/tests/test_durable_schedule.py` | Pytest unit/API regression | persisted schedule survives new app and never starts early; pause resume retry and lease recovery keep scheduled floor. | `python -m pytest tests/test_durable_schedule.py -q` |
| `backend/tests/test_environment_background_guards.py` | Authorization/scope/API regression | new unfinished work blocks pause and preserves records; terminal history and collection metadata do not block idle pause. | `python -m pytest tests/test_environment_background_guards.py -q` |
| `backend/tests/test_identity_bindings.py` | Authorization/scope/API regression | binding deactivates revokes sessions and preserves role assignments; replay and recovery do not deactivate a later reactivated account. | `python -m pytest tests/test_identity_bindings.py -q` |
| `backend/tests/test_index_collections.py` | Retrieval/numerical/API regression | larger corpus partitions without dispatch and publishes complete searchable set; collection readiness never returns a partial index set. | `python -m pytest tests/test_index_collections.py -q` |
| `backend/tests/test_indexed_review_comparison.py` | Retrieval/numerical/API regression | normal api uses saved measurements and keeps query identity private; mismatched or legacy evidence fails closed. | `python -m pytest tests/test_indexed_review_comparison.py -q` |
| `backend/tests/test_indexed_search_reviews.py` | Retrieval/numerical/API regression | normal api metrics replay recovery and no model execution; negative and missing expected sources are measured without optimism. | `python -m pytest tests/test_indexed_search_reviews.py -q` |
| `backend/tests/test_inference_retention.py` | Mock-provider/API regression | default disabled and preview read are not deletion; preview apply removes only answer and citations with tombstone. | `python -m pytest tests/test_inference_retention.py -q` |
| `backend/tests/test_lexical_source_diversity.py` | Retrieval/numerical/API regression | document grouping precedes top k without changing scores; grouping keeps distinct records even when text matches. | `python -m pytest tests/test_lexical_source_diversity.py -q` |
| `backend/tests/test_local_embeddings.py` | Retrieval/numerical/API regression | exact unicode batch no truncation no redirects no proxies; remote or nonembedding metadata blocks text before transmission. | `python -m pytest tests/test_local_embeddings.py -q` |
| `backend/tests/test_local_reranking.py` | Retrieval/numerical/API regression | protocol checks local identity before sending text and returns only permutation; malformed duplicate or hallucinated positions are rejected. | `python -m pytest tests/test_local_reranking.py -q` |
| `backend/tests/test_model_spending.py` | Pytest unit/API regression | default has no new limit and checked policy is preserved in call; projection blocks before provider and rolls back new reservation. | `python -m pytest tests/test_model_spending.py -q` |
| `backend/tests/test_model_uncertainty.py` | Pytest unit/API regression | default has no added guard and configured receipt preserves admission context; unknown outcome blocks next admission without new reservation or retry. | `python -m pytest tests/test_model_uncertainty.py -q` |
| `backend/tests/test_multi_index_search.py` | Retrieval/numerical/API regression | combined query embeds once deduplicates passages and replays canonical selection; invalid selections cannot dispatch a partial search. | `python -m pytest tests/test_multi_index_search.py -q` |
| `backend/tests/test_neural_index_jobs.py` | Retrieval/numerical/API regression | enqueue is nonexecuting replayable and worker publishes searchable index; pause resume reuses committed batches. | `python -m pytest tests/test_neural_index_jobs.py -q` |
| `backend/tests/test_neural_index_runtime.py` | Retrieval/numerical/API regression | build query and recover use vectors without resending source text; deleted snapshot cannot repeat a completed build intent. | `python -m pytest tests/test_neural_index_runtime.py -q` |
| `backend/tests/test_neural_index_storage.py` | Retrieval/numerical/API regression | persisted index ranks current sources without exposing vectors; normal document updates atomically purge all vectors and invalidate snapshot. | `python -m pytest tests/test_neural_index_storage.py -q` |
| `backend/tests/test_notification_reviews.py` | Pytest unit/API regression | read and owner report preserve transport and are not verified delivery; corrections append revisions and old intent replay does not replace latest. | `python -m pytest tests/test_notification_reviews.py -q` |
| `backend/tests/test_operational_alerts.py` | Pytest unit/API regression | default disabled gets do not record history; threshold boundary snapshot is immutable and policy history is explicit. | `python -m pytest tests/test_operational_alerts.py -q` |
| `backend/tests/test_operational_metrics.py` | Pytest unit/API regression | owner preview and plaintext are fixed private read only gauges; metrics require owner and do not merge workspace or environment counts. | `python -m pytest tests/test_operational_metrics.py -q` |
| `backend/tests/test_operational_monitor.py` | Pytest unit/API regression | default disabled and gets do not create state or sample; periodic sample interval freshness and coarse redaction. | `python -m pytest tests/test_operational_monitor.py -q` |
| `backend/tests/test_pilot_feature_integration.py` | Pytest unit/API regression | copy review keyword diversity and saved quality share current acl. | `python -m pytest tests/test_pilot_feature_integration.py -q` |
| `backend/tests/test_plan_proposals.py` | Pytest unit/API regression | preview is read only and queue is recoverable with independent gate; untrusted answers fail closed without echoing contents. | `python -m pytest tests/test_plan_proposals.py -q` |
| `backend/tests/test_policy_promotion.py` | Pytest unit/API regression | preview and apply pin versions preserve source and history and do not switch; apply rechecks current policy and environment bindings. | `python -m pytest tests/test_policy_promotion.py -q` |
| `backend/tests/test_recovery_evidence_verifier.py` | File/crypto/integrity and recovery regression | consistent fixture is not authenticated or executed; recomputed hashes do not replace required proof. | `python -m pytest tests/test_recovery_evidence_verifier.py -q` |
| `backend/tests/test_retrieval_diversity_evaluation.py` | Retrieval/numerical/API regression | mode is measured and saved while default hash remains legacy; matching mode comparison and mixed mode rejection. | `python -m pytest tests/test_retrieval_diversity_evaluation.py -q` |
| `backend/tests/test_route_draft_copy.py` | Pytest unit/API regression | route copy resets target config and revision without mutating source; copied hosted model cannot execute draft or reuse source secret. | `python -m pytest tests/test_route_draft_copy.py -q` |
| `backend/tests/test_run_evidence_verifier.py` | File/crypto/integrity and recovery regression | actual run exports verify without claiming authenticity; changed checksum is detected but recomputed file is still unsigned. | `python -m pytest tests/test_run_evidence_verifier.py -q` |
| `backend/tests/test_secret_inputs.py` | Credential/filesystem/API security regression | direct and mounted values are explicit and file newline is bounded; invalid file content fails without leaking value or path. | `python -m pytest tests/test_secret_inputs.py -q` |
| `backend/tests/test_service_objectives.py` | Pytest unit/API regression | default disabled no data and reads do not record history; enabled no data and insufficient volume never pass. | `python -m pytest tests/test_service_objectives.py -q` |
| `backend/tests/test_signed_audit.py` | File/crypto/integrity and recovery regression | disabled by default and invalid key does not disclose path; signed metadata is verifiable scoped bounded and omits detail. | `python -m pytest tests/test_signed_audit.py -q` |
| `backend/tests/test_source_diversity.py` | Retrieval/numerical/API regression | diversity keeps best chunk per document without changing scores; worker rejects invalid requested document groups. | `python -m pytest tests/test_source_diversity.py -q` |
| `backend/tests/test_text_intake.py` | Parser/API negative and boundary regression | literal bilingual source preserves markup links and commands; text bounds and invalid inputs fail without partial output. | `python -m pytest tests/test_text_intake.py -q` |
| `backend/tests/test_xlsx_intake.py` | Parser/API negative and boundary regression | stored values sparse positions shared rich strings and bilingual literals; unsupported or ambiguous content rejects whole workbook. | `python -m pytest tests/test_xlsx_intake.py -q` |
| `frontend/tests/alertNotification.test.ts` | Node unit/contract regression | delivery policy reviews a server binding without accepting URLs or secrets; explicit send requires a saved current firing check and review reason. | `node --experimental-strip-types --test tests/alertNotification.test.ts` |
| `frontend/tests/answerRetention.test.ts` | Node unit/contract regression | answer removal requires its own explicit confirmation and current policy; answer removal rejects missing previews and unreviewed reasons. | `node --experimental-strip-types --test tests/answerRetention.test.ts` |
| `frontend/tests/answerReview.test.ts` | Node unit/contract regression | an unacknowledged answer review retains one recovery intent within its reviewer scope; changed or unavailable answer evidence releases a rejected assessment intent. | `node --experimental-strip-types --test tests/answerReview.test.ts` |
| `frontend/tests/auditRetentionRequest.test.ts` | Node unit/contract regression | retention confirmation binds the saved policy and accepts no new target list; retention policy, preview and signed snapshot recovery scopes stay separate. | `node --experimental-strip-types --test tests/auditRetentionRequest.test.ts` |
| `frontend/tests/automaticAlertRouting.test.ts` | Node unit/contract regression | automatic route review pins both enabled dependency revisions without starting a process; automatic routing cannot enable with missing dependencies or an unreviewed reason. | `node --experimental-strip-types --test tests/automaticAlertRouting.test.ts` |
| `frontend/tests/billingStatementRequest.test.ts` | Node unit/contract regression | USD conversion preserves integer micro-units without floating-point amount parsing; statement request snapshots selected rows and omits unchecked optional fields. | `node --experimental-strip-types --test tests/billingStatementRequest.test.ts` |
| `frontend/tests/collectionSelection.test.ts` | Node unit/contract regression | complete collection selection copies the whole set without executing search; partial, mismatched, duplicate and over-capacity collections cannot become query selection. | `node --experimental-strip-types --test tests/collectionSelection.test.ts` |
| `frontend/tests/collectorStatus.test.ts` | Node unit/contract regression | collector authorization is presented as binding status rather than a tested monitoring connection; collector status rejects secrets, paths and unknown endpoint metadata. | `node --experimental-strip-types --test tests/collectorStatus.test.ts` |
| `frontend/tests/costGroupRequest.test.ts` | Node unit/contract regression | cost mapping pins route versions and assigns a route to one selected group; invalid groups and unavailable assignments are rejected before submission. | `node --experimental-strip-types --test tests/costGroupRequest.test.ts` |
| `frontend/tests/documentCopies.test.ts` | Node unit/contract regression | copy preview accepts the pinned authorized source and empty visible results; copy preview rejects other account, workspace, environment and source versions. | `node --experimental-strip-types --test tests/documentCopies.test.ts` |
| `frontend/tests/hybridSearchRequest.test.ts` | Node unit/contract regression | default search preserves the existing request fingerprint fields; neural mode omits LSA controls and cannot supply server model configuration. | `node --experimental-strip-types --test tests/hybridSearchRequest.test.ts` |
| `frontend/tests/identityBindingRequest.test.ts` | Node unit/contract regression | identity review pins member revision and trusted issuer without activation; identity recovery is workspace wide but separated by actor and operation kind. | `node --experimental-strip-types --test tests/identityBindingRequest.test.ts` |
| `frontend/tests/indexedComparisonRequest.test.ts` | Node unit/contract regression | comparison preserves baseline/candidate order and submits only saved IDs; missing or identical review selections cannot request a misleading comparison. | `node --experimental-strip-types --test tests/indexedComparisonRequest.test.ts` |
| `frontend/tests/indexedReviewRequest.test.ts` | Node unit/contract regression | review intent contains labels and saved search ID without query or model inputs; negative expectations cannot carry hidden positive labels or precision targets. | `node --experimental-strip-types --test tests/indexedReviewRequest.test.ts` |
| `frontend/tests/indexedSearchRequest.test.ts` | Node unit/contract regression | single snapshot keeps the legacy query payload; combined selection is copied, deduplicated and canonical regardless of click order. | `node --experimental-strip-types --test tests/indexedSearchRequest.test.ts` |
| `frontend/tests/indexJobRequest.test.ts` | Node unit/contract regression | queued build pins copied source versions and sends no text, model or vectors; lost queue replies retain a separate environment-bound intent. | `node --experimental-strip-types --test tests/indexJobRequest.test.ts` |
| `frontend/tests/inferenceObjectives.test.ts` | Node unit/contract regression | percentage input converts exactly without floating-point target drift; reviewed objective policy submits bounded integers and no execution instruction. | `node --experimental-strip-types --test tests/inferenceObjectives.test.ts` |
| `frontend/tests/metricsExport.test.ts` | Node unit/contract regression | metrics preview checksum binds downloaded bytes to the selected context; metrics download rejects invalid format, size and timestamps. | `node --experimental-strip-types --test tests/metricsExport.test.ts` |
| `frontend/tests/modelSpendingRequest.test.ts` | Node unit/contract regression | reviewed policy pins model versions and omits deliberately unassigned caps; zero is an explicit cap and large aggregate displays retain every micro-unit. | `node --experimental-strip-types --test tests/modelSpendingRequest.test.ts` |
| `frontend/tests/modelUncertaintyRequest.test.ts` | Node unit/contract regression | route failure request pins current model versions and blank removes the guard; invalid limits and unavailable routes cannot enter a reviewed request. | `node --experimental-strip-types --test tests/modelUncertaintyRequest.test.ts` |
| `frontend/tests/notificationReview.test.ts` | Node unit/contract regression | owner report pins the reviewed receipt and review version without altering transport status; investigation cannot claim independent verification or omit a reviewed snapshot. | `node --experimental-strip-types --test tests/notificationReview.test.ts` |
| `frontend/tests/operationalAlertRequest.test.ts` | Node unit/contract regression | fixed alert rules preserve version and copy reviewed inputs; reject unknown, duplicate, fractional and out-of-range alert thresholds. | `node --experimental-strip-types --test tests/operationalAlertRequest.test.ts` |
| `frontend/tests/operationalMonitor.test.ts` | Node unit/contract regression | monitor review pins both current revisions and does not request process startup; monitor input rejects invalid schedule, revision and review reason. | `node --experimental-strip-types --test tests/operationalMonitor.test.ts` |
| `frontend/tests/planProposal.test.ts` | Node unit/contract regression | an interrupted proposal queue keeps its original key for read-only run recovery; a rejected stale proposal releases its key so a new preview can be reviewed. | `node --experimental-strip-types --test tests/planProposal.test.ts` |
| `frontend/tests/policyPromotion.test.ts` | Node unit/contract regression | uncertain policy promotion preserves its original intent and rejects changed targets; rejected stale, busy or cancelled policy promotions release their intent for a new review. | `node --experimental-strip-types --test tests/policyPromotion.test.ts` |
| `frontend/tests/rerankRequest.test.ts` | Node unit/contract regression | reranking submits only saved search identity and the explicit repeated query; lost reranking replies retain a separate key without storing private query text. | `node --experimental-strip-types --test tests/rerankRequest.test.ts` |
| `frontend/tests/runEvidence.test.ts` | Node unit/contract regression | run report retains unknown effect and verifies checksum; run evidence rejects tampering and stale account or environment. | `node --experimental-strip-types --test tests/runEvidence.test.ts` |
| `frontend/tests/runListRequests.test.ts` | Node unit/contract regression | slow response survives repeated poll ticks and can populate the list; changing view rejects an old response without releasing a newer request. | `node --experimental-strip-types --test tests/runListRequests.test.ts` |
| `frontend/tests/runSchedule.test.ts` | Node unit/contract regression | immediate runs retain their exact request and scheduled local time becomes an absolute timestamp; invalid dates, past and out-of-window starts are rejected. | `node --experimental-strip-types --test tests/runSchedule.test.ts` |
| `frontend/tests/signedAuditIntent.test.ts` | Node unit/contract regression | uncertain signed snapshot retains one recovery key without storing the note; confirmed key rotation clears an uncommitted intent for a fresh review. | `node --experimental-strip-types --test tests/signedAuditIntent.test.ts` |
| `frontend/tests/supplierCondition.test.ts` | Node unit/contract regression | condition pins source and allowlist while preserving review and purchase steps; invalid, duplicate, empty and oversized allowlists are rejected. | `node --experimental-strip-types --test tests/supplierCondition.test.ts` |
| `frontend/tests/xlsxIntake.test.ts` | Node unit/contract regression | XLSX is admitted only through bounded queued extraction; XLSX selection rejects paths, macro formats and oversized source bytes. | `node --experimental-strip-types --test tests/xlsxIntake.test.ts` |

The following 6 shared paths also differ in the local checkout: `backend/tests/test_durable.py`, `backend/tests/test_environment_asset_copy.py`, `backend/tests/test_environments.py`, `backend/tests/test_request_key_migration.py`, `frontend/tests/environmentAssetCopy.test.ts`, `frontend/tests/liveRequests.test.ts`. Their published-version case names below must not be assumed identical to local collected cases.

## Manual checks

These are source-recorded historical checks, not automated-suite results and not repeated on 1 December.

| Historical check | Recorded scope / observation | Evidence and limits |
| --- | --- | --- |
| Authenticated approval-to-execution walkthrough, **26 November 2026**, revision `c89707b7812c9d92ee3de93d2c2863921b1955bd` | Disposable local database, demo accounts and synthetic connector. Independent review held/approved a synthetic request; the worker/ledger showed verified execution. The source records no browser exceptions. | [Original testing record (Running portal / Verification sections)](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/README.md); two relevant screenshots below. Not a customer system or a current full UI/browser assessment. |
| Historical 0.8.0 browser review; execution date not recorded in the JSON | Operational-screen/control/navigation checks, file metadata/citation search, unavailable/retry state and desktop overflow observations. | [Browser-review observations](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/browser-review-0.8.0.json). Does not prove every later screen/state or device. |
| Historical 0.16.0 browser review, report dated **18 November 2026** | Isolated synthetic harness; selected search/member/provisioning/contrast/desktop-width checks; report records zero runtime writes in that harness. | [Historical verification record](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/VERIFICATION.json). It explicitly excludes screen-reader, all-device, full feature-state and deployment certification. |
| Historical UI checklist (labelled 0.9.0) | Checked selected operational and dirty-navigation journeys; additional function-design scope is recorded separately. | [Checklist](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/UI_ACCEPTANCE_CHECKLIST.md). Unchecked device/assistive-technology/independent acceptance items remain planned, not passed. |

### Relevant historical testing screenshots

The original repository identifies the following two captures as **26 November 2026**, authenticated local rehearsal at `c89707b`, with synthetic fixtures. The image links are pinned to the reviewed repository snapshot that stores them. They are manual walkthrough illustrations, **not images emitted by the current automated Chromium test, not independent certificates, and not new screenshots**.

**Independent review state:** the recorded synthetic request is held for a separate reviewer, with its payload fingerprint and decision form visible.

![Historical synthetic independent-approval check](https://raw.githubusercontent.com/shah-hussain-bangash/nexus-ai-control/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/case-study/assets/nexus-independent-approval.webp)

**Verified execution state:** the recorded ledger shows the reviewed request verified and one displayed execution attempt. A screenshot alone does not establish absence of duplicates or live customer acceptance.

![Historical synthetic verified-execution check](https://raw.githubusercontent.com/shah-hussain-bangash/nexus-ai-control/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/case-study/assets/nexus-verified-execution.webp)

The sign-in, command-center, neon/branding, architecture and old synthetic-preview images were not copied into this testing inventory.

## Historical reports and recorded outcomes

### Hosted runs

| Execution / tested revision | Recorded outcome | Evidence / interpretation |
| --- | --- | --- |
| **21 November 2026**, `6fd8dcb6e84ce181db5b587426555facf9d34cd6`, run `44884584540` | GitHub job metadata confirms **backend, PostgreSQL, frontend and OPA succeeded**. The existing evidence review records backend **954 passed / 18 skipped**, PostgreSQL **958 passed / 14 skipped**, frontend **100 Node tests passed** with build passed, and Rego **5/5**. | [Hosted run](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/44884584540) · [Existing historical evidence review](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/case-study/evidence/nexus-evidence-review-2026-11-21.json). Numeric counts are quoted from that recorded review, not a fresh log replay. Backend/PostgreSQL overlap; do not add them. |
| **27 November 2026**, `ec3ee4c0b9a45a6dfb4ac77a348e6e7e8ac9b59c`, run `45921147780` | GitHub metadata confirms **eight successful jobs**: backend, PostgreSQL, frontend, OPA, Windows local, browser, pilot-compose and pilot-image. | [Hosted run](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/45921147780). Job success is not an invented per-case count and does not mean the later docs-only main revision or local review branch was tested. |
| **27 November 2026**, same image-scan run/revision | The existing triage report records **123 packages** and **1 critical, 88 high, 87 medium, 13 low, 51 negligible and 7 unknown severity matches**. Triage is **open**. | [Historical scan/triage record](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/acceptance/IMAGE_VULNERABILITY_TRIAGE.md) · [Image evidence artifact](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/45921147780/artifacts/15164700593). These are scanner matches, not necessarily unique advisories. The scan job did not enforce a severity threshold; a green workflow is not a clean security assessment. |

Hosted runs were inspected as historical records; no new CI run was triggered. Artifacts may require GitHub authentication and may expire; their linked metadata is not proof that a future download will remain available.

### Earlier release report

The **0.16.0** report dated **18 November 2026** records **303 backend cases: 288 passed, 15 skipped, 0 failed/errors**, plus **51 frontend tests passed** and production/preview builds passed. It describes schema **8**, not the later schemas/revisions. The skipped service categories are PostgreSQL, Keycloak and OPA. This is an older report, not current source acceptance.

- [Historical JUnit XML](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/test-results-0.16.0.xml) · [Backend text report](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/backend-test-results-0.16.0.txt) · [Frontend text report](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/frontend-test-results-0.16.0.txt) · [Build log](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/frontend-build-results-0.16.0.txt) · [Verification summary](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/VERIFICATION.json).
- Earlier release-labelled JUnit files retained in the original project: [test-results-0.6.0.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/test-results-0.6.0.xml) · [test-results-0.7.0.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/test-results-0.7.0.xml) · [test-results-0.8.0.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/test-results-0.8.0.xml) · [test-results-0.9.0.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/test-results-0.9.0.xml) · [test-results-0.10.0.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/test-results-0.10.0.xml) · [test-results-0.11.0.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/test-results-0.11.0.xml) · [test-results-0.12.0.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/test-results-0.12.0.xml) · [test-results-0.13.0.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/test-results-0.13.0.xml) · [test-results-0.14.0.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/test-results-0.14.0.xml) · [test-results-0.15.0.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/test-results-0.15.0.xml).
- Older real-service artifacts: [sqlite-test-results.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/archive/legacy-evidence/sqlite-test-results.xml) · [postgresql-test-results.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/archive/legacy-evidence/postgresql-test-results.xml) · [keycloak-test-results.xml](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/archive/legacy-evidence/keycloak-test-results.xml) · [opa-test-results.txt](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/archive/legacy-evidence/opa-test-results.txt). These are historical artifact links, not a claim they validate this revision.

### Local review-source result — 30 November 2026

At local branch `codex/scoped-metrics-collector`, revision `cc250381e68eca4c904bdd2c1e328cdb0d389644`, existing local artifacts record:

- **Backend subset:** **81 cases, 80 passed, 1 skipped, 0 failed/errors**, elapsed **20.350 seconds**. The existing Windows symlink test skipped because the test account could not create symlinks. Selected files: `backend/tests/test_collector_metrics.py`, `backend/tests/test_operational_metrics.py`, `backend/tests/test_secret_inputs.py`, `backend/tests/test_session_context.py`, `backend/tests/test_runtime_operations.py`, `backend/tests/test_local_switching.py`.
- **Frontend:** **197 tests passed, 0 failed, 0 skipped** in the saved Node summary. The development receipt records the frontend build passed. This is historical local evidence, not a new full backend/CI or browser pass.
- [Sanitized historical JUnit copy](evidence/local-collector-junit-2026-11-30.xml) · [Sanitized result extract and provenance](evidence/local-collector-results-2026-11-30.json). Hostnames, absolute local paths, captured output and non-testing receipt fields were omitted. Source artifact basenames and original JUnit SHA-256 are retained for traceability; hashes do not authenticate a report.
- Equivalent selected-suite command from that **local review checkout's** `backend/`: `python -m pytest tests/test_collector_metrics.py tests/test_operational_metrics.py tests/test_secret_inputs.py tests/test_session_context.py tests/test_runtime_operations.py tests/test_local_switching.py -q --tb=short`. Choose separate disposable report/temp locations when rerunning. This command was not run for this inventory.

## Planned tests / acceptance checks — not reported as passed

The following remain **open or pending in the reviewed source records**. Their existence as plans does not establish execution. Related synthetic or mock tests above do not replace target-environment evidence.

| Planned check | Required verification / evidence | Existing test plan |
| --- | --- | --- |
| Approved external customer sandbox | Denial before dispatch, independent approval, one confirmed effect, lost response after commit, idempotent recovery and tenant isolation using authoritative downstream evidence | [Open external-sandbox matrix](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/acceptance/EXTERNAL_SANDBOX_VERIFICATION.md) |
| Live HTTPS/SSO/MFA and revocation | Approved deployed origin/image/schema, IdP/MFA behaviour, anonymous denial and disposable-account access revocation | [Pending staging acceptance](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/acceptance/STAGING_ACCEPTANCE_RECORD.md) |
| Deployment network and secret rotation | Private database/egress checks and replacement credential accepted while prior credential is rejected | Same staging record; no real rotation performed for this inventory |
| Live metrics/alerts and resolution | Authorized collector connection, controlled failure, actual delivery/recovery and recorded timestamps | Same staging record; static export/token tests are not delivery acceptance |
| Representative PostgreSQL/application recovery and rollback | Isolated representative restore, known records/permissions/readiness, measured RPO/RTO and rollback result | Same staging record; CI/disposable recovery results have narrower scope |
| Vulnerability remediation retest | Rebuilt-image inventory/scan, reviewed critical/high findings and regression results | [Open triage/retest record](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/acceptance/IMAGE_VULNERABILITY_TRIAGE.md) |
| Representative English/Arabic generated-answer quality | Fluent independent claim/citation review, ambiguous/unsupported questions, refusal/poisoning failures and reviewer disposition | [Local pilot answer-review procedure](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/LOCAL_PILOT_ACCEPTANCE.md) |
| Independent security, load/soak and accessibility/device checks | Agreed thresholds, real browser/device/keyboard/screen-reader/zoom journeys and independent findings | [Unchecked UI acceptance items](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/UI_ACCEPTANCE_CHECKLIST.md) · [Existing acceptance checklist](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/573a059b0f2d5390cf6b7659c9306c0c9a7fb948/docs/PRODUCTION_ACCEPTANCE.md) |

## Named case index — published snapshot

The following are statically extracted names from the published test files, not executed results. A single parametrized declaration can collect many cases; optional tests can skip. Follow the suite links above for fixtures, parameters and exact assertions.

<details>
<summary>backend/browser_tests/test_governed_purchase.py — 1 named declarations</summary>

- `test_independently_approved_purchase_reaches_verified_execution`

</details>

<details>
<summary>backend/tests/test_agent_drill.py — 8 named declarations</summary>

- `test_full_agent_drill_ignores_operator_settings_and_external_transports`
- `test_existing_directory_is_not_reused`
- `test_cli_reports_repeat_safely_without_private_payloads_or_databases`
- `test_broken_worker_control_cannot_pass_the_drill`
- `test_private_failure_details_are_hidden_and_cleanup_still_runs`
- `test_report_write_failure_cannot_claim_success`
- `test_cleanup_failure_cannot_claim_success`
- `test_portable_agent_entry_from_unrelated_directory`

</details>

<details>
<summary>backend/tests/test_answer_drill.py — 9 named declarations</summary>

- `test_mock_exercise_ignores_operator_settings_and_uses_no_network`
- `test_narrow_grader_rejects_known_noncompliance`
- `test_arabic_digits_and_citation_are_supported`
- `test_missing_citation_does_not_pass_the_drill`
- `test_network_escape_is_stopped_in_mock_mode`
- `test_existing_directory_and_unsafe_tag_are_rejected`
- `test_cli_report_has_synthetic_answers_and_no_credentials_or_database`
- `test_report_publication_error_cannot_claim_success`
- `test_cleanup_error_cannot_publish_a_pass`

</details>

<details>
<summary>backend/tests/test_arabic_search.py — 9 named declarations</summary>

- `test_common_arabic_search_variants_share_tokens`
- `test_normalization_does_not_translate_stem_or_fold_unrelated_letters`
- `test_mixed_english_arabic_numbers_and_identifiers_remain_tokenized`
- `test_normalized_document_search_preserves_original_text_hash_and_citation`
- `test_arabic_variants_do_not_bypass_acl_workspace_or_revocation`
- `test_deleted_arabic_source_stays_absent_from_normalized_search`
- `test_real_hybrid_ranker_uses_same_normalization`
- `test_isolated_hybrid_worker_matches_arabic_query_without_changing_excerpt`
- `test_retrieval_evidence_marks_older_search_method_stale_without_rewriting_it`

</details>

<details>
<summary>backend/tests/test_archive_member_bounds.py — 4 named declarations</summary>

- `test_overflow_stops_at_fifth_member_without_parsing_tail_or_extracting`
- `test_first_unsafe_member_stops_layout_validation`
- `test_failed_authentication_never_starts_tar_parsing`
- `test_missing_manifest_rejected_before_extraction`

</details>

<details>
<summary>backend/tests/test_backup_destination.py — 7 named declarations</summary>

- `test_existing_leaf_is_preserved_without_reading_source`
- `test_destination_is_not_resolved_before_checking_its_entry`
- `test_destination_lookup_errors_fail_closed_before_writes`
- `test_new_relative_destination_remains_supported`
- `test_plaintext_still_creates_missing_parent_directories`
- `test_encrypted_still_requires_existing_parent`
- `test_leaf_created_after_validation_is_never_overwritten`

</details>

<details>
<summary>backend/tests/test_backup_drill.py — 11 named declarations</summary>

- `test_full_drill_ignores_operator_data_and_key_and_restores_module_views`
- `test_existing_directory_is_not_reused`
- `test_cli_unique_reports_contain_only_safe_metadata_after_artifact_cleanup`
- `test_broken_inspection_cannot_pass`
- `test_source_record_mutation_is_detected`
- `test_unsafe_extraction_is_not_hidden_as_an_expected_rejection`
- `test_private_failure_details_are_hidden_and_cleanup_runs`
- `test_report_write_failure_cannot_claim_success`
- `test_cleanup_failure_cannot_claim_success`
- `test_portable_entry_from_unrelated_directory`
- `test_bypassed_new_backup_guards_cannot_pass`

</details>

<details>
<summary>backend/tests/test_backup_manifest.py — 10 named declarations</summary>

- `test_empty_manifest_cannot_pass_without_control_snapshot`
- `test_invalid_manifest_metadata_is_rejected`
- `test_valid_snapshot_with_operator_configuration_artifact_is_read_only`
- `test_authenticated_encryption_does_not_make_empty_manifest_valid`
- `test_postgresql_manifest_requires_nonempty_dump`
- `test_dump_checksums_do_not_claim_postgresql_restore`
- `test_required_member_must_be_a_regular_file`
- `test_symlink_member_is_not_followed`
- `test_invalid_sqlite_is_rejected_even_when_its_checksum_matches`
- `test_path_traversal_is_rejected_before_external_file_is_read`

</details>

<details>
<summary>backend/tests/test_backup_manifest_bounds.py — 3 named declarations</summary>

- `test_bad_manifest_is_rejected_without_exposing_or_copying_files`
- `test_manifest_at_byte_limit_still_passes_metadata_inspection`
- `test_oversized_manifest_rejected_before_json_parsing_or_tar_extraction`

</details>

<details>
<summary>backend/tests/test_backup_publication.py — 4 named declarations</summary>

- `test_replacement_file_is_not_deleted_after_publication_failure`
- `test_failed_publication_retains_artifact_hides_details_and_blocks_retry`
- `test_interruption_propagates_without_deleting_new_destination`
- `test_failure_before_exclusive_creation_leaves_no_destination`

</details>

<details>
<summary>backend/tests/test_backup_relationships.py — 5 named declarations</summary>

- `test_inspection_rejects_invalid_links_despite_matching_checksums`
- `test_valid_and_optional_relationships_remain_readable`
- `test_plaintext_backup_cannot_report_invalid_source_as_success`
- `test_encrypted_backup_rejects_invalid_source_and_cleans_temporary_files`
- `test_authenticated_invalid_snapshot_cannot_allocate_recovery_directory`

</details>

<details>
<summary>backend/tests/test_backup_source_access.py — 6 named declarations</summary>

- `test_source_connection_is_read_only_with_escaped_absolute_uri`
- `test_source_disappearing_after_preflight_is_not_recreated`
- `test_missing_source_never_opens_sqlite_or_creates_destination`
- `test_sqlite_failure_hides_private_paths_and_details`
- `test_read_only_snapshot_includes_committed_wal_rows`
- `test_disappearing_source_cannot_publish_a_successful_backup`

</details>

<details>
<summary>backend/tests/test_backup_streaming_checksums.py — 5 named declarations</summary>

- `test_metadata_retains_exact_sha256_and_size_using_bounded_reads`
- `test_length_change_during_checksum_is_rejected_with_a_bounded_read`
- `test_storage_error_hides_private_member_details`
- `test_backup_creation_and_inspection_stream_the_snapshot_payload`
- `test_streamed_inspection_still_rejects_wrong_manifest_metadata`

</details>

<details>
<summary>backend/tests/test_business_connector.py — 10 named declarations</summary>

- `test_http_contract_headers_tls_scoped_payload_and_minimized_result`
- `test_uncertain_http_responses_never_retry`
- `test_contract_scope_bounds_and_reconciliation`
- `test_operator_http_configuration_rejects_unsafe_urls_or_missing_secret`
- `test_destination_change_blocks_before_network_and_old_mock_approval_does_not_move`
- `test_http_submission_pins_binding_and_outcome_unknown_reconciles`
- `test_verification_requires_state_and_original_purchase_purpose`
- `test_workflow_destination_is_pinned_before_independent_review`
- `test_advertised_tool_schema_matches_current_supplier_contract`
- `test_mismatched_customer_result_remains_uncertain_for_reconciliation`

</details>

<details>
<summary>backend/tests/test_business_sandbox.py — 1 named declarations</summary>

- `test_governed_purchase_recovers_lost_https_response_without_duplicate`

</details>

<details>
<summary>backend/tests/test_check_evidence.py — 8 named declarations</summary>

- `test_verified_report_checksum_privacy_and_read_only_snapshot`
- `test_unresolved_reports_preserve_uncertainty_and_recorded_destination`
- `test_inconsistent_records_cannot_claim_valid_evidence`
- `test_report_access_is_bound_to_owner_account_workspace_environment_and_mode`
- `test_evidence_refuses_incomplete_audit_history`
- `test_other_owner_in_same_workspace_cannot_export_someone_elses_check`
- `test_anonymous_report_request_is_rejected`
- `test_canonical_unicode_vector_matches_browser`

</details>

<details>
<summary>backend/tests/test_ci_postgresql_recovery.py — 10 named declarations</summary>

- `test_ci_recovery_rejects_non_fixture_configuration`
- `test_existing_or_unowned_database_names_are_rejected`
- `test_container_bridge_confines_files_databases_and_passwords`
- `test_container_tool_errors_hide_private_details`
- `test_restore_without_single_transaction_is_rejected_before_launch`
- `test_restore_bridge_requires_atomic_flags_and_read_only_input`
- `test_only_the_expected_server_conflict_can_count_as_rollback_evidence`
- `test_authenticated_pg_container_reaches_the_gated_boundary`
- `test_invalid_or_wrong_engine_archive_never_reaches_restore`
- `test_ci_encrypted_postgresql_recovery_and_failed_restore_rollback`

</details>

<details>
<summary>backend/tests/test_cli_init_configuration.py — 1 named declarations</summary>

- `test_local_init_only_creates_env_when_secrets_need_generation`

</details>

<details>
<summary>backend/tests/test_connector_checks.py — 13 named declarations</summary>

- `test_supplier_check_uses_governed_outbox_and_worker_with_no_intake_network`
- `test_replay_and_recovery_never_admit_a_second_action_or_cancel_admitted_work`
- `test_pending_cancellation_fences_late_check_submission`
- `test_admission_pins_reviewed_connector_and_granted_route`
- `test_check_contract_accepts_only_reviewed_fixed_supplier_reads`
- `test_unknown_or_unfinished_check_blocks_new_intents_until_resolved`
- `test_worker_rechecks_authorization_before_supplier_dispatch`
- `test_owner_csrf_mode_actor_workspace_and_environment_boundaries`
- `test_http_supplier_check_stays_uncertain_without_retry_until_authoritative_reconciliation`
- `test_racing_admission_and_cancellation_have_one_terminal_receipt`
- `test_configured_policy_denial_or_approval_remains_authoritative`
- `test_receipt_storage_failure_rolls_back_the_queued_action`
- `test_missing_http_credential_and_receipt_capacity_do_not_admit_actions`

</details>

<details>
<summary>backend/tests/test_control_plane.py — 45 named declarations</summary>

- `test_login_and_logout`
- `test_bad_login_is_generic`
- `test_login_rate_limit`
- `test_local_login_rejects_foreign_origin`
- `test_csrf_required`
- `test_auditor_cannot_register_or_approve`
- `test_membership_revocation_invalidates_session`
- `test_cross_tenant_object_and_lists`
- `test_caller_cannot_supply_org_context`
- `test_registry_draft_has_no_implicit_grants`
- `test_policy_boundaries`
- `test_read_scope_succeeds_and_is_verified`
- `test_missing_grant_denies_without_side_effect`
- `test_approval_executes_exact_payload`
- `test_self_review_rejected_even_with_approver_role`
- `test_payload_hash_substitution_rejected`
- `test_changed_stored_payload_cannot_dispatch`
- `test_expired_approval_never_dispatches`
- `test_approval_expiring_after_review_blocks_worker`
- `test_double_approval_has_one_winner`
- `test_rejection_has_no_execution`
- `test_same_idempotency_key_deduplicates`
- `test_changed_payload_with_same_key_conflicts`
- `test_suspension_blocks_queued_work`
- `test_revoked_grant_blocks_queued_work`
- `test_unknown_after_commit_reconciles_without_duplicate`
- `test_confirmed_no_commit_failure`
- `test_mismatched_result_is_not_verified`
- `test_worker_crash_lease_is_not_replayed`
- `test_policy_change_invalidates_old_request`
- `test_opa_outage_fails_closed`
- `test_invalid_agent_claims_denied`
- `test_workload_exchange_and_gateway`
- `test_export_scope_permissions_and_expiry`
- `test_runtime_evaluation_has_actual_observations`
- `test_containment_revokes_credentials_and_grants`
- `test_audit_correlates_decision_approval_and_execution`
- `test_invalid_decimals_and_unknown_fields_rejected`
- `test_canonical_key_order_is_stable`
- `test_insecure_pilot_config_refuses_start`
- `test_parallel_approval_compare_and_set`
- `test_workload_signature_tampering_denied`
- `test_workload_can_only_poll_its_own_intents`
- `test_oidc_invalid_callback_rejected`
- `test_policy_activation_outage_keeps_previous_active`

</details>

<details>
<summary>backend/tests/test_core_environment_context.py — 10 named declarations</summary>

- `test_bound_helpers_follow_context_without_falling_back_to_staging`
- `test_unbound_background_helpers_require_explicit_context`
- `test_explicit_context_cannot_override_authenticated_binding`
- `test_invalid_internal_bindings_are_rejected`
- `test_corrupt_session_metadata_fails_closed_even_for_orm_queries`
- `test_context_scoped_signals_and_global_operator_signals_are_distinct`
- `test_preparing_membership_and_internal_context_do_not_enable_public_switching`
- `test_cached_foreign_row_cannot_be_relabelled_into_context_for_write_or_delete`
- `test_new_rows_adopt_context_but_persisted_scope_cannot_be_cleared`
- `test_audit_source_must_match_both_bound_context_and_explicit_provenance`

</details>

<details>
<summary>backend/tests/test_document_environment_context.py — 8 named declarations</summary>

- `test_document_corpus_chunks_and_cached_acl_follow_bound_context`
- `test_lexical_search_excludes_chunks_from_old_document_revision`
- `test_retrieval_evidence_rejects_cached_foreign_context_and_sources`
- `test_hybrid_history_rechecks_cached_run_and_source_scope`
- `test_hybrid_late_context_change_withholds_computed_result`
- `test_intake_result_cannot_follow_job_into_another_context`
- `test_public_document_request_cannot_select_production`
- `test_internal_document_lifecycle_and_recovery_keep_environment`

</details>

<details>
<summary>backend/tests/test_document_lifecycle.py — 8 named declarations</summary>

- `test_replace_is_atomic_idempotent_preserves_acl_and_invalidates_citations`
- `test_replace_requires_current_version_csrf_author_and_valid_content`
- `test_acl_change_invalidates_old_citation_and_deleted_source_does_not_leak`
- `test_retrieval_suite_stores_real_metrics_idempotent_and_author_scoped`
- `test_failed_expectations_are_evidence_not_api_errors_and_update_marks_stale`
- `test_checks_revalidate_acl_and_never_retain_excerpts`
- `test_suite_limits_schema_and_csrf`
- `test_schema_six_upgrade_preserves_documents`

</details>

<details>
<summary>backend/tests/test_documents.py — 6 named declarations</summary>

- `test_ingestion_real_content_chunks_hashes_and_acl_filtered_search`
- `test_access_updates_take_effect_before_search_and_deletion_removes_chunks`
- `test_upload_idempotency_encoding_formats_and_member_scope`
- `test_arabic_utf8_and_size_bounds`
- `test_upload_recovery_never_ingests_again_and_rejects_another_author`
- `test_a_shared_reader_cannot_change_permissions_or_delete_a_document`

</details>

<details>
<summary>backend/tests/test_durable.py — 16 named declarations</summary>

- `test_durable_procurement_waits_for_two_independent_gates_and_finishes`
- `test_run_idempotency_pins_payload_and_requires_csrf_role_tenant`
- `test_pause_resume_and_cancel_do_not_dispatch_new_steps`
- `test_expired_worker_claim_recovers_persisted_cursor_without_duplicate_action`
- `test_unknown_purchase_is_not_retried_and_can_finish_after_reconciliation`
- `test_cancel_queued_action_cancels_pending_approval_without_effect`
- `test_agent_revocation_blocks_the_next_unsubmitted_step`
- `test_expired_independent_review_cannot_be_reactivated`
- `test_schema_five_upgrade_preserves_users_and_existing_assets`
- `test_recovery_is_author_scoped_csrf_protected_and_never_dispatches`
- `test_cancel_unknown_preserves_effect_until_reconciliation`
- `test_cancel_pending_purchase_revokes_the_pending_business_approval`
- `test_waiting_action_polls_do_not_change_the_review_version`
- `test_independent_checkpoint_rejects_self_review_even_if_role_has_approval_permission`
- `test_tampered_definition_never_dispatches_a_business_action`
- `test_concurrent_flow_workers_do_not_create_duplicate_governed_intents`

</details>

<details>
<summary>backend/tests/test_durable_claim_deadlines.py — 5 named declarations</summary>

- `test_late_claim_cannot_advance_cursor_or_submit_a_business_intent`
- `test_claim_just_before_deadline_can_complete_a_checkpoint`
- `test_late_claim_obeys_existing_automatic_recovery_budget`
- `test_recovered_claim_keeps_existing_action_and_never_resubmits_it`
- `test_idle_recovery_also_treats_exact_lease_equality_as_expired`

</details>

<details>
<summary>backend/tests/test_encrypted_backup.py — 3 named declarations</summary>

- `test_encrypted_backup_authentication_inspection_and_no_overwrite`
- `test_wrong_key_tampering_and_truncation_rejected_before_restore`
- `test_missing_key_does_not_leave_plaintext_snapshot`

</details>

<details>
<summary>backend/tests/test_environment_asset_copy.py — 11 named declarations</summary>

- `test_copy_creates_only_a_new_target_draft_and_origin_revision`
- `test_replay_recovery_and_cancel_completed_copy_return_one_immutable_outcome`
- `test_cancellation_tombstone_fences_delayed_submission_and_recovery`
- `test_competing_copy_and_cancel_have_one_terminal_receipt`
- `test_competing_identical_copies_do_not_duplicate_target_drafts`
- `test_source_and_target_versions_and_review_are_rechecked`
- `test_target_must_be_active_assigned_and_in_the_same_workspace`
- `test_copy_and_receipts_require_owner_csrf_local_mode_and_actor_source_scope`
- `test_copy_is_atomic_if_revision_storage_fails`
- `test_reverse_copy_and_same_key_in_a_different_source_are_isolated`
- `test_copy_capacity_is_bounded_without_creating_a_partial_draft`

</details>

<details>
<summary>backend/tests/test_environment_membership.py — 9 named declarations</summary>

- `test_revoke_and_grant_preserve_account_and_require_fresh_login`
- `test_preparing_membership_never_enables_runtime_and_archived_is_read_only`
- `test_only_owners_can_change_assignments`
- `test_csrf_workspace_scope_and_owner_protection`
- `test_unreviewed_or_malformed_changes_are_rejected`
- `test_assignment_version_and_member_revision_both_fence_stale_confirmations`
- `test_duplicate_grants_missing_revocations_and_inactive_members_are_rejected`
- `test_revocation_blocks_queued_work_before_a_business_effect`
- `test_duplicate_member_names_are_distinguished_by_account_email`

</details>

<details>
<summary>backend/tests/test_environment_retirement.py — 6 named declarations</summary>

- `test_retirement_retains_all_environment_records_and_disables_runtime_permanently`
- `test_retirement_requires_exact_typed_key_and_keeps_paused_state_on_error`
- `test_retirement_requires_pause_review_and_current_snapshot`
- `test_retirement_rechecks_unfinished_work_in_paused_environment`
- `test_retirement_is_assigned_owner_local_workspace_scoped_and_staging_protected`
- `test_concurrent_retirement_has_one_version_and_one_audit_event`

</details>

<details>
<summary>backend/tests/test_environment_runtime.py — 7 named declarations</summary>

- `test_pause_resume_retains_records_and_only_revokes_selected_target_sessions`
- `test_unfinished_or_unknown_work_blocks_pause_without_changing_state`
- `test_runtime_review_is_target_scoped_and_stale_snapshots_are_rejected`
- `test_runtime_controls_require_assigned_owner_csrf_local_mode_and_other_environment`
- `test_cannot_pause_current_runtime`
- `test_gateway_admission_and_pause_share_one_ordering`
- `test_workload_read_is_withheld_after_concurrent_pause`

</details>

<details>
<summary>backend/tests/test_environments.py — 12 named declarations</summary>

- `test_default_environment_preserves_current_runtime_and_members`
- `test_registered_environment_cannot_activate_or_switch_runtime`
- `test_inventory_is_owner_only_and_writes_require_csrf`
- `test_owner_write_without_csrf_is_rejected`
- `test_inventory_and_assignments_are_tenant_scoped`
- `test_archive_restore_versions_default_protection_and_audit`
- `test_cannot_archive_an_environment_with_existing_business_data`
- `test_invalid_environment_records_are_rejected`
- `test_newly_provisioned_member_receives_only_staging_assignment`
- `test_database_rejects_cross_organization_assignment`
- `test_environment_capacity_is_bounded_per_workspace`
- `test_schema_eight_upgrade_preserves_accounts_sessions_and_existing_contexts`

</details>

<details>
<summary>backend/tests/test_evidence_verifier.py — 9 named declarations</summary>

- `test_actual_export_verifies_offline_without_changing_lookup_outcome`
- `test_checksum_tampering_is_detected_and_recomputed_checksums_do_not_authenticate`
- `test_inconsistent_or_extended_formats_fail_even_with_recomputed_checksum`
- `test_expected_account_workspace_and_environment_are_optional_exact_matches`
- `test_malformed_duplicate_oversized_and_noncanonical_numeric_files_fail`
- `test_cli_is_standard_library_only_and_does_not_load_settings_or_create_local_data`
- `test_cli_errors_are_bounded_and_do_not_echo_private_paths_or_report_text`
- `test_unsupported_roots_and_signed_formats_fail_cleanly`
- `test_json_depth_scanner_ignores_brackets_and_escaped_quotes_inside_strings`

</details>

<details>
<summary>backend/tests/test_extraction_results.py — 6 named declarations</summary>

- `test_non_object_result_is_failed_and_does_not_block_next_file`
- `test_unrecognized_error_and_untrusted_metadata_are_not_persisted`
- `test_malformed_protocol_shapes_are_sanitized`
- `test_valid_metadata_and_utf8_limit_are_preserved_without_mutation`
- `test_documented_failure_codes_survive_without_failed_payload`
- `test_empty_valid_text_keeps_existing_no_text_failure`

</details>

<details>
<summary>backend/tests/test_function_plans.py — 4 named declarations</summary>

- `test_all_module_function_plans_save_with_real_revisions`
- `test_catalog_has_216_unique_function_screens`
- `test_function_planning_cannot_bypass_review_or_cross_module_scope`
- `test_function_plans_reject_raw_secrets_unknown_fields_and_nonfinite_numbers`

</details>

<details>
<summary>backend/tests/test_hybrid.py — 12 named declarations</summary>

- `test_real_lsa_recovers_cooccurrence_and_hybrid_scores`
- `test_idempotency_recovery_and_cross_account_scope`
- `test_acl_is_filtered_before_fit_and_rechecked_on_history`
- `test_revocation_during_compute_fences_the_whole_result`
- `test_selected_source_versions_and_hidden_sources_fail_closed`
- `test_no_match_empty_corpus_and_unicode_arabic`
- `test_original_query_and_excerpts_are_not_saved_or_exposed_through_workbench`
- `test_bounds_csrf_and_rate_limit`
- `test_concurrency_and_interrupted_records`
- `test_oversized_corpus_and_vocabulary_are_explicit`
- `test_failure_and_malformed_worker_result_never_fabricate_results`
- `test_worker_deadline_sanitizes_environment_and_removes_private_inputs`

</details>

<details>
<summary>backend/tests/test_hybrid_completion.py — 2 named declarations</summary>

- `test_source_write_cannot_cross_completion_check_and_saved_response`
- `test_source_change_committed_during_compute_fences_complete_result`

</details>

<details>
<summary>backend/tests/test_inference.py — 19 named declarations</summary>

- `test_inference_disabled_and_anonymous`
- `test_real_transport_contract_budget_and_replay`
- `test_provider_uncertainty_retains_reservation_no_retry`
- `test_timeout_is_not_automatically_retried`
- `test_owner_reconciliation_once_and_cross_tenant`
- `test_pending_reconciliation_grace`
- `test_egress_and_secret_and_price_boundaries`
- `test_unknown_secret_config_and_schema`
- `test_roles_csrf_and_cross_tenant_model`
- `test_guardrail_prevents_external_call`
- `test_atomic_budget_competing_requests`
- `test_operator_configuration_rejects_invalid_limits`
- `test_schema_three_upgrade_preserves_assets`
- `test_engineer_cannot_remove_guardrails_or_activate_model`
- `test_azure_v1_contract`
- `test_response_cap_and_input_redaction`
- `test_concurrent_same_intent_dispatches_once`
- `test_malformed_provider_shapes_retain_budget_and_recover_without_retry`
- `test_provider_deadline_fences_completion_and_preserves_recovery`

</details>

<details>
<summary>backend/tests/test_inference_documents.py — 10 named declarations</summary>

- `test_indexed_library_evidence_reaches_selected_model`
- `test_document_opt_out_never_sends_library_text`
- `test_library_is_preferred_but_legacy_sources_still_work_without_a_document_match`
- `test_acl_workspace_and_environment_filter_sources_before_provider_dispatch`
- `test_source_changes_withhold_entire_answer_on_every_read_without_changing_usage`
- `test_source_change_while_model_runs_is_withheld_after_accounting`
- `test_workspace_history_is_filtered_for_the_current_viewer`
- `test_malformed_or_tampered_saved_source_proof_is_not_returned`
- `test_mismatched_source_snapshot_is_rejected_before_budget_or_model`
- `test_history_helper_without_a_viewer_fails_closed_for_document_answers`

</details>

<details>
<summary>backend/tests/test_inference_drill.py — 9 named declarations</summary>

- `test_full_drill_ignores_private_operator_config_and_restores_patches`
- `test_existing_directory_is_not_reused`
- `test_cli_unique_reports_have_only_safe_metadata_and_no_databases`
- `test_broken_control_cannot_pass`
- `test_escape_from_mock_transport_is_blocked_before_network`
- `test_private_failure_details_are_hidden_and_cleanup_runs`
- `test_report_write_failure_cannot_claim_success`
- `test_cleanup_failure_cannot_claim_success`
- `test_portable_entry_from_unrelated_directory`

</details>

<details>
<summary>backend/tests/test_inference_environment_context.py — 12 named declarations</summary>

- `test_workspace_budget_is_shared_but_call_results_are_context_scoped`
- `test_competing_environments_cannot_multiply_workspace_budget`
- `test_admission_counts_other_environments_without_exposing_their_calls`
- `test_recovery_replay_and_reconciliation_do_not_cross_context`
- `test_history_cursor_and_model_search_are_environment_bound`
- `test_late_context_change_preserves_accounting_but_withholds_answer`
- `test_admission_rechecks_context_and_current_model_and_rules`
- `test_inconsistent_reservation_fails_without_partial_settlement`
- `test_uncertain_completion_does_not_overwrite_reconciliation`
- `test_public_inference_context_selection_remains_disabled`
- `test_workspace_aggregates_never_charge_another_organization`
- `test_provider_completion_cannot_follow_relabelled_call`

</details>

<details>
<summary>backend/tests/test_inference_guardrail_capacity.py — 5 named declarations</summary>

- `test_every_rule_up_to_capacity_is_enforced`
- `test_surplus_blocking_rule_cannot_be_silently_skipped`
- `test_archiving_surplus_allows_same_intent_without_prior_reservation`
- `test_rules_outside_active_context_do_not_consume_capacity`
- `test_capacity_rejection_preserves_existing_unknown_accounting_and_recovery`

</details>

<details>
<summary>backend/tests/test_inference_guardrail_order.py — 5 named declarations</summary>

- `test_redaction_cannot_bypass_original_input_block`
- `test_reviewed_archive_allows_same_intent_with_redaction_still_applied`
- `test_original_preflight_preserves_blocks_on_redacted_output`
- `test_unmatched_block_still_sends_only_redacted_input`
- `test_original_retrieved_excerpt_is_checked_before_redaction`

</details>

<details>
<summary>backend/tests/test_inference_required_documents.py — 9 named declarations</summary>

- `test_no_document_match_stops_before_provider_or_reservation`
- `test_out_of_scope_or_deleted_source_cannot_admit_request`
- `test_local_ollama_is_not_contacted_until_an_authorized_document_matches`
- `test_required_documents_cannot_be_used_with_retrieval_off`
- `test_legacy_design_match_does_not_satisfy_required_document_mode`
- `test_private_document_is_not_a_match_for_another_reader`
- `test_matching_document_dispatches_once_and_mode_changes_conflict`
- `test_preexisting_request_fingerprint_still_replays_without_dispatch`
- `test_missing_source_can_be_added_and_original_unadmitted_intent_retried`

</details>

<details>
<summary>backend/tests/test_ingestion.py — 13 named declarations</summary>

- `test_real_docx_extraction_review_publication_acl_and_provenance`
- `test_intake_idempotency_recovery_archive_and_no_resurrection`
- `test_cancellation_fences_a_running_parser_result`
- `test_retry_stale_controls_expiry_and_author_revocation`
- `test_worker_interruption_is_explicit_and_retry_is_bounded`
- `test_input_role_csrf_member_format_and_payload_bounds`
- `test_large_intake_route_keeps_other_request_limits`
- `test_malformed_xml_and_large_archives_do_not_publish`
- `test_publication_requires_attestation_current_version_and_current_author`
- `test_schema_seven_upgrade_preserves_existing_documents`
- `test_real_pdf_text_and_page_limit`
- `test_real_image_ocr_and_scanned_pdf`
- `test_missing_arabic_ocr_configuration_fails_without_english_fallback`

</details>

<details>
<summary>backend/tests/test_ingestion_completion_deadlines.py — 6 named declarations</summary>

- `test_expired_completion_never_becomes_reviewable`
- `test_completion_immediately_before_deadline_is_still_reviewable`
- `test_review_expiry_takes_precedence_when_both_deadlines_elapsed`
- `test_lease_expiry_allows_an_explicit_retry_without_automatic_publication`
- `test_cancellation_still_wins_over_late_worker_result`
- `test_late_result_cannot_expire_or_overwrite_a_replacement_lease`

</details>

<details>
<summary>backend/tests/test_ingestion_drill.py — 8 named declarations</summary>

- `test_real_parser_drill_ignores_operator_config_and_network`
- `test_existing_directory_cannot_be_reused`
- `test_cli_repeats_without_private_reports_or_leftover_databases`
- `test_broken_extraction_cannot_pass_drill`
- `test_private_error_is_hidden_and_failed_run_is_cleaned`
- `test_report_write_failure_and_existing_file_cannot_claim_success`
- `test_cleanup_failure_cannot_claim_success`
- `test_portable_entry_point_from_unrelated_directory`

</details>

<details>
<summary>backend/tests/test_interfaces.py — 6 named declarations</summary>

- `test_all_roadmap_modules_have_complete_interface_contracts`
- `test_each_module_persists_and_previews_without_runtime_effects`
- `test_interface_examples_are_opt_in_additive_and_idempotent`
- `test_interface_revision_review_rows_archive_and_history`
- `test_phase_and_reference_and_record_validation`
- `test_interface_scope_roles_and_undefined_scenarios`

</details>

<details>
<summary>backend/tests/test_isolated_recovery_copy.py — 11 named declarations</summary>

- `test_authenticated_copy_preserves_all_fixture_records_without_activation`
- `test_existing_destination_is_never_replaced`
- `test_dangling_destination_link_is_not_followed`
- `test_invalid_input_never_creates_destination`
- `test_postgresql_is_rejected_before_destination_creation`
- `test_missing_parent_is_not_created_implicitly`
- `test_destination_created_during_authentication_is_preserved`
- `test_failed_export_cannot_report_success_or_modify_source`
- `test_cli_works_without_loading_broken_active_settings`
- `test_copy_without_optional_business_snapshot`
- `test_unexpected_destination_file_is_preserved_and_prevents_success`

</details>

<details>
<summary>backend/tests/test_keycloak_integration.py — 6 named declarations</summary>

- `test_keycloak_real_authorization_code_login`
- `test_keycloak_unprovisioned_verified_email_has_no_access`
- `test_keycloak_revoked_membership_has_no_access`
- `test_keycloak_totp_is_required_and_verified`
- `test_keycloak_untrusted_tls_certificate_is_rejected`
- `test_keycloak_rejects_wrong_pkce_verifier`

</details>

<details>
<summary>backend/tests/test_knowledge_drill.py — 6 named declarations</summary>

- `test_combined_drill_uses_real_worker_without_operator_config_or_network`
- `test_broken_ranker_cannot_pass_combined_exercise`
- `test_history_that_leaks_a_stale_hit_cannot_pass_combined_exercise`
- `test_combined_report_is_unique_private_and_cleans_databases`
- `test_combined_failure_preserves_scope_and_hides_private_error`
- `test_portable_combined_entry_from_unrelated_directory`

</details>

<details>
<summary>backend/tests/test_local_pilot_check.py — 5 named declarations</summary>

- `test_wildcard_missing_and_foreign_bindings_cannot_pass`
- `test_socket_table_filters_local_ports_and_recognizes_ipv6_wildcards`
- `test_http_checks_use_no_credentials_and_cannot_accept_redirects_or_exposed_runtime`
- `test_unavailable_or_nonlocal_ready_service_fails_closed`
- `test_malformed_readiness_cannot_pass`

</details>

<details>
<summary>backend/tests/test_local_runtime.py — 5 named declarations</summary>

- `test_root_illustrations_are_files_not_spa_html`
- `test_missing_asset_is_404_and_extensionless_route_still_loads`
- `test_port_is_reserved_until_listener_closed`
- `test_occupied_default_port_falls_back_without_stopping_owner`
- `test_local_launcher_runs_api_worker_and_verified_action`

</details>

<details>
<summary>backend/tests/test_local_switching.py — 12 named declarations</summary>

- `test_reviewed_empty_activation_adds_only_a_disabled_purchase_policy`
- `test_switching_preserves_separate_documents_and_keys_and_invalidates_old_frames`
- `test_preparing_and_unassigned_environments_cannot_be_selected`
- `test_activation_rejects_existing_runtime_records_and_stale_review`
- `test_selection_review_and_target_version_are_required`
- `test_competing_selections_cannot_both_commit_the_same_revision`
- `test_late_read_is_withheld_when_the_selected_context_changes`
- `test_workspace_provisioning_recovery_is_shared_across_environments`
- `test_pilot_mode_keeps_non_staging_runtime_disabled`
- `test_worker_finishes_in_origin_environment_after_session_switch`
- `test_revoked_membership_blocks_selected_runtime_and_worker_publication`
- `test_activation_requires_owner_assignment_review_and_csrf`

</details>

<details>
<summary>backend/tests/test_maintenance_schema_guard.py — 6 named declarations</summary>

- `test_preview_enforces_read_only_access_and_preserves_all_records`
- `test_cli_routes_maintenance_without_initialization_or_migration`
- `test_wrong_schema_is_rejected_without_upgrade_or_cleanup`
- `test_cleanup_failure_rolls_back_earlier_deletes_and_hides_sql`
- `test_sqlite_guard_never_creates_or_upgrades_files`
- `test_sqlite_disappearance_after_preflight_never_recreates_source`

</details>

<details>
<summary>backend/tests/test_membership.py — 8 named declarations</summary>

- `test_provisioning_is_idempotent_private_and_owner_scoped`
- `test_role_change_and_offboarding_revoke_existing_sessions`
- `test_owners_self_targets_and_other_tenants_are_protected`
- `test_revision_changes_when_sessions_change`
- `test_sso_provisioning_requires_trusted_prebinding`
- `test_local_password_is_terminal_only_and_clears_sessions`
- `test_self_service_sessions_never_expose_tokens_and_preserve_current`
- `test_csrf_and_unavailable_accounts_are_rejected`

</details>

<details>
<summary>backend/tests/test_offline_backup_inspection.py — 6 named declarations</summary>

- `test_offline_inspection_accepts_new_and_legacy_inputs`
- `test_inspection_requires_one_input_before_settings`
- `test_encrypted_inspection_never_loads_a_key_from_dotenv`
- `test_wrong_process_key_does_not_fall_back_to_settings`
- `test_backup_creation_still_requires_operator_settings`
- `test_real_cli_inspects_with_broken_configuration_without_initializing`

</details>

<details>
<summary>backend/tests/test_oidc_security.py — 12 named declarations</summary>

- `test_oidc_server_side_pkce_and_success`
- `test_oidc_invalid_claims_never_create_session`
- `test_oidc_signature_from_untrusted_key_denied`
- `test_oidc_transaction_is_single_use`
- `test_oidc_bad_browser_binding_and_expiry`
- `test_oidc_prebound_subject_cannot_change`
- `test_oidc_required_context_enforced`
- `test_oidc_discovery_boundary_enforced`
- `test_schema_upgrade_v1_preserves_existing_accounts`
- `test_schema_newer_than_application_is_rejected`
- `test_readiness_rejects_outdated_schema`
- `test_startup_refuses_uninitialized_database`

</details>

<details>
<summary>backend/tests/test_ollama.py — 18 named declarations</summary>

- `test_opt_in_has_no_hosted_budget_or_secret_requirement`
- `test_operator_settings_reject_unsafe_local_configuration`
- `test_nonlocal_or_ambiguous_model_tags_rejected`
- `test_fixed_numeric_loopback_endpoint_is_required`
- `test_local_credentials_cannot_be_saved_or_forwarded`
- `test_local_execution_uses_normal_api_and_zero_token_cost`
- `test_local_zero_cost_does_not_consume_or_reset_existing_paid_ledger`
- `test_local_route_is_disabled_or_unlisted_before_any_request`
- `test_enabling_local_does_not_enable_hosted_execution`
- `test_opt_in_is_rechecked_before_admission_even_when_hosted_is_enabled`
- `test_local_environment_opt_in_is_parsed_without_loading_operator_files`
- `test_cloud_or_missing_weight_metadata_never_receives_question`
- `test_invalid_local_completions_are_uncertain_without_retry`
- `test_guardrails_and_role_boundary_prevent_even_metadata_requests`
- `test_local_requests_keep_shared_rate_admission`
- `test_transport_is_bounded_and_does_not_follow_redirects`
- `test_inspection_and_generation_share_one_deadline`
- `test_thinking_is_disabled_only_when_advertised`

</details>

<details>
<summary>backend/tests/test_opa_integration.py — 1 named declarations</summary>

- `test_real_opa_governs_http_action`

</details>

<details>
<summary>backend/tests/test_operational_ui.py — 4 named declarations</summary>

- `test_operational_plan_persists_domain_fields_and_state_events`
- `test_failed_ui_scenarios_cannot_advance_operational_state`
- `test_operational_metadata_rejects_forged_state_secret_and_invalid_schema`
- `test_operational_metadata_is_bounded_and_event_references_are_valid`

</details>

<details>
<summary>backend/tests/test_operations.py — 9 named declarations</summary>

- `test_keyset_pages_include_ties_without_duplicates`
- `test_search_happens_before_limit_and_searches_details`
- `test_cursor_is_tenant_query_bound_and_tamper_resistant`
- `test_pagination_validation_and_anonymous_access`
- `test_pagination_cursor_expires`
- `test_housekeeping_dry_run_apply_and_preserves_evidence`
- `test_owner_revokes_member_and_existing_session`
- `test_member_revocation_protects_scope_self_role_and_csrf`
- `test_operations_does_not_leak_other_tenant_counts`

</details>

<details>
<summary>backend/tests/test_paused_review_expiry.py — 4 named declarations</summary>

- `test_due_review_expires_run_and_checkpoint_even_when_paused`
- `test_timely_paused_review_resumes_without_extending_deadline`
- `test_paused_checkpoint_without_pending_review_does_not_expire`
- `test_paused_expired_review_stops_consuming_active_capacity`

</details>

<details>
<summary>backend/tests/test_postgresql_concurrency.py — 8 named declarations</summary>

- `test_parallel_workers_have_one_external_effect`
- `test_parallel_environment_registration_has_one_winner`
- `test_parallel_environment_membership_changes_share_a_reviewed_version`
- `test_parallel_policy_changes_have_one_winner`
- `test_parallel_same_key_resolves_same_action`
- `test_revocation_lock_prevents_later_dispatch`
- `test_cross_tenant_foreign_key_rejected`
- `test_parallel_schema_upgrade_preserves_data`

</details>

<details>
<summary>backend/tests/test_precision_targets.py — 8 named declarations</summary>

- `test_opted_target_changes_case_and_suite_status_without_changing_recall`
- `test_unset_and_null_targets_keep_legacy_fingerprint_and_replay_without_reranking`
- `test_changing_target_requires_new_intent_and_recovery_retains_the_original`
- `test_invalid_targets_are_rejected_before_any_record_is_created`
- `test_negative_cases_cannot_enable_a_precision_target`
- `test_target_decisions_use_integer_counts_not_rounded_scores`
- `test_empty_positive_results_never_pass_missing_source_expectation`
- `test_derived_target_flag_is_recomputed_and_does_not_mutate_saved_case`

</details>

<details>
<summary>backend/tests/test_ranking_results.py — 6 named declarations</summary>

- `test_non_object_ranking_failures_release_capacity_and_replay_without_rerun`
- `test_unknown_ranking_error_details_are_not_saved_or_returned`
- `test_malformed_ranking_protocol_fails_closed`
- `test_valid_ranking_payload_is_copied_without_rerounding_or_mutation`
- `test_known_failure_discards_companion_ranking_payload`
- `test_source_change_still_takes_precedence_over_malformed_output`

</details>

<details>
<summary>backend/tests/test_readiness_history.py — 10 named declarations</summary>

- `test_readiness_delivery_and_acceptance_separate`
- `test_partial_capability_cannot_be_attested_complete`
- `test_evidence_roles_scope_csrf_and_reference`
- `test_inference_keyset_ties_search_and_query_binding`
- `test_history_cursor_expiry_limits_and_anonymous`
- `test_recover_only_own_key_without_provider_replay`
- `test_admitted_request_rate_and_idempotent_replay`
- `test_pending_concurrency_admission_and_stale_window`
- `test_schema_four_upgrade_preserves_accounts`
- `test_concurrent_admission_never_dispatches_second_inflight`

</details>

<details>
<summary>backend/tests/test_recovery_drill.py — 12 named declarations</summary>

- `test_recovered_api_preserves_operator_data_key_and_module_views`
- `test_existing_workspace_not_reused`
- `test_unique_safe_reports_only_after_plaintext_and_key_cleanup`
- `test_bypassed_authentication_rejection_cannot_pass`
- `test_changed_recovery_records_cannot_pass`
- `test_accidentally_reopening_source_instead_of_copy_is_detected`
- `test_recovered_api_permission_failure_is_detected`
- `test_broken_recovered_workspace_isolation_cannot_pass`
- `test_private_failure_hidden_and_module_views_restored`
- `test_report_write_failure_cannot_claim_success`
- `test_cleanup_failure_cannot_claim_success`
- `test_portable_entry_ignores_unrelated_configuration`

</details>

<details>
<summary>backend/tests/test_rejected_request_events.py — 10 named declarations</summary>

- `test_size_rejection_emits_one_private_safe_correlated_event`
- `test_rejection_event_is_recorded_even_if_response_send_fails`
- `test_declared_size_errors_are_logged_without_receiving_body`
- `test_ingestion_specific_size_allowance_is_unchanged`
- `test_ingestion_over_its_real_limit_is_still_rejected_and_logged`
- `test_allowed_boundary_body_is_delivered_once_and_event_uses_route_template`
- `test_downstream_exception_still_emits_one_private_safe_failure_event`
- `test_non_http_scope_is_passed_through_without_http_event`
- `test_real_api_size_rejection_correlates_without_logging_credentials`
- `test_real_api_invalid_length_has_one_correlated_safe_event`

</details>

<details>
<summary>backend/tests/test_remaining_environment_context.py — 8 named declarations</summary>

- `test_readiness_evidence_versions_and_acceptance_stay_in_context`
- `test_readiness_internal_helper_requires_bound_or_explicit_environment`
- `test_interface_starter_revisions_and_edits_are_separate_by_context`
- `test_human_auth_cannot_replace_a_different_bound_operation`
- `test_session_issuance_cannot_cross_an_existing_binding`
- `test_workload_auth_cannot_retarget_a_cached_operation`
- `test_current_bound_session_auth_and_issuance_remain_compatible`
- `test_remaining_public_resources_still_reject_production_selection`

</details>

<details>
<summary>backend/tests/test_request_key_migration.py — 6 named declarations</summary>

- `test_populated_upgrade_preserves_all_records_receipts_sessions_and_budget`
- `test_each_runtime_namespace_allows_other_environment_but_rejects_same_context_duplicates`
- `test_mid_upgrade_failure_rolls_back_tables_constraints_and_version`
- `test_sqlite_rebuild_preserves_operator_index_trigger_and_does_not_replay_them`
- `test_custom_sqlite_layout_is_rejected_without_changing_existing_data`
- `test_custom_old_unique_index_cannot_leave_a_partially_upgraded_namespace`

</details>

<details>
<summary>backend/tests/test_retrieval_comparison.py — 12 named declarations</summary>

- `test_direction`
- `test_new_unlisted_source_detects_regression_even_when_both_suites_pass`
- `test_source_replacement_improves_precision_and_retains_negative_case_na`
- `test_comparison_does_not_rerun_or_persist_evidence_and_names_can_differ`
- `test_definition_changes_are_rejected`
- `test_expected_source_order_and_optional_nulls_do_not_change_definition`
- `test_comparison_requires_two_existing_records_and_csrf`
- `test_account_workspace_environment_and_recorded_role_are_checked`
- `test_owner_cannot_compare_another_authors_records`
- `test_referenced_unlisted_sources_cannot_bypass_current_permissions`
- `test_method_change_is_explicit_and_does_not_rewrite_history`
- `test_corrupt_saved_results_fail_closed`

</details>

<details>
<summary>backend/tests/test_retrieval_drill.py — 10 named declarations</summary>

- `test_complete_drill_ignores_operator_settings_and_external_transports`
- `test_existing_directory_is_never_reused`
- `test_cli_repeatability_unique_reports_and_database_cleanup`
- `test_broken_retrieval_control_cannot_produce_passing_drill`
- `test_failed_cli_keeps_safe_failure_report_and_cleans_databases`
- `test_unexpected_adapter_is_rejected_before_its_use`
- `test_report_write_and_cleanup_failures_cannot_return_success`
- `test_cleanup_failure_cannot_return_success`
- `test_output_file_is_preserved_when_directory_is_required`
- `test_portable_script_runs_from_unrelated_directory_without_configuration`

</details>

<details>
<summary>backend/tests/test_retrieval_language_metrics.py — 7 named declarations</summary>

- `test_metrics_separate_languages_and_use_positive_and_negative_denominators`
- `test_language_labels_are_manual_and_omitted_labels_are_never_inferred`
- `test_pre_label_fingerprint_and_explicit_null_preserve_legacy_replay`
- `test_changing_language_under_a_saved_key_conflicts_and_recovery_retains_it`
- `test_unknown_or_malformed_language_is_rejected`
- `test_language_metrics_obey_account_workspace_environment_and_revoked_source_access`
- `test_group_math_does_not_average_no_result_cases_into_recall_or_rank`

</details>

<details>
<summary>backend/tests/test_retrieval_precision.py — 7 named declarations</summary>

- `test_precision_counts_distinct_returned_documents_and_preserves_order`
- `test_negative_cases_have_no_precision_but_preserve_unlisted_sources`
- `test_precision_means_exclude_negatives_and_empty_positive_results_count_as_zero`
- `test_extra_sources_reduce_precision_even_when_all_expected_sources_are_found`
- `test_historical_metrics_are_derived_without_rerun_or_stored_json_changes`
- `test_unlisted_sources_still_obey_current_access_and_deletion_checks`
- `test_precision_detail_stays_scoped_to_account_workspace_and_selected_environment`

</details>

<details>
<summary>backend/tests/test_runtime_context.py — 19 named declarations</summary>

- `test_existing_sessions_lose_access_when_assignment_is_removed`
- `test_password_login_cannot_recreate_a_removed_assignment`
- `test_environment_must_remain_active_even_for_owner`
- `test_unsupported_or_conflicting_context_is_rejected`
- `test_implicit_and_explicit_current_context_remain_compatible`
- `test_collection_views_and_counts_hide_non_current_environment`
- `test_orm_bulk_operations_and_cached_queries_keep_context_scope`
- `test_unit_of_work_rejects_cross_context_new_rows`
- `test_workload_gateway_rechecks_owner_environment_and_selectors`
- `test_queued_business_effect_is_blocked_after_assignment_revocation`
- `test_blocked_background_work_keeps_its_audit_in_the_same_environment`
- `test_durable_reconciliation_rejects_a_cross_environment_action_link`
- `test_historical_mixed_environment_export_cannot_be_downloaded`
- `test_durable_run_cannot_advance_a_new_step_after_revocation`
- `test_intake_discards_result_if_assignment_is_revoked_during_extraction`
- `test_search_withholds_results_if_environment_access_changes_during_compute`
- `test_inference_denies_delivery_after_revocation_but_keeps_actual_accounting`
- `test_inference_rechecks_access_before_admitting_provider_work`
- `test_uncertain_inference_retains_reservation_but_denies_revoked_delivery`

</details>

<details>
<summary>backend/tests/test_runtime_operations.py — 2 named declarations</summary>

- `test_backup_consistency_acknowledgement_and_integrity`
- `test_chunked_request_cap_and_trace_header`

</details>

<details>
<summary>backend/tests/test_runtime_signals.py — 2 named declarations</summary>

- `test_runtime_signals_are_tenant_scoped_and_do_not_return_credentials`
- `test_metrics_disabled_by_default_and_header_token_required`

</details>

<details>
<summary>backend/tests/test_session_context.py — 8 named declarations</summary>

- `test_current_context_is_session_owned_and_not_an_authentication_secret`
- `test_selection_is_csrf_protected_versioned_acknowledgement_only`
- `test_incomplete_or_invalid_context_headers_are_rejected`
- `test_stale_revision_and_previous_session_binding_cannot_write`
- `test_duplicate_context_headers_are_rejected`
- `test_invalid_stored_selection_is_not_silently_replaced`
- `test_logout_and_member_revocation_remove_session_metadata`
- `test_schema_nine_upgrade_preserves_credentials_sessions_and_revoked_access`

</details>

<details>
<summary>backend/tests/test_staging_preflight.py — 6 named declarations</summary>

- `test_staging_origin_rejects_insecure_or_non_origin_urls`
- `test_origin_normalizes_optional_trailing_slash`
- `test_staging_and_optional_metrics_checks_pass`
- `test_staging_reports_misconfiguration_without_recording_response_body`
- `test_invalid_json_cannot_pass_readiness`
- `test_cli_requires_trusted_tls_and_writes_a_secret_free_receipt`

</details>

<details>
<summary>backend/tests/test_synthetic_drill.py — 9 named declarations</summary>

- `test_full_synthetic_drill_ignores_operator_config_and_never_uses_http`
- `test_existing_directory_is_refused_without_touching_files`
- `test_cli_can_repeat_without_overwriting_reports_and_cleans_temporary_databases`
- `test_missing_worker_dispatch_fails_command_and_saves_failed_step`
- `test_unexpected_error_details_never_become_report_or_console_output`
- `test_wrong_authoritative_result_cannot_pass_recovery_drill`
- `test_different_adapter_is_rejected_before_any_execution`
- `test_output_file_is_not_overwritten_when_directory_was_expected`
- `test_portable_entry_point_from_an_unrelated_directory_needs_no_configuration`

</details>

<details>
<summary>backend/tests/test_synthetic_suite.py — 12 named declarations</summary>

- `test_fixed_children_use_separate_directories_and_ignore_operator_configuration`
- `test_child_failure_cannot_pass_and_other_drills_continue`
- `test_inconsistent_or_unsafe_child_report_cannot_pass`
- `test_existing_workspace_and_empty_registry_cannot_report_success`
- `test_cli_unique_safe_aggregate_reports_after_child_cleanup`
- `test_cleanup_or_report_write_failure_cannot_claim_success`
- `test_portable_full_suite_from_unrelated_directory_preserves_operator_files`
- `test_source_fingerprint_is_portable_and_excludes_private_data_and_caches`
- `test_source_edits_additions_removals_and_entry_changes_change_fingerprint`
- `test_unavailable_or_oversized_source_inventory_fails_closed`
- `test_source_link_is_rejected_before_reading_its_target`
- `test_all_drills_passing_cannot_hide_changed_or_unavailable_source`

</details>

<details>
<summary>backend/tests/test_windows_local_shutdown.py — 1 named declarations</summary>

- `test_windows_ctrl_c_stops_api_and_worker_after_verified_action`

</details>

<details>
<summary>backend/tests/test_workbench.py — 16 named declarations</summary>

- `test_starter_is_opt_in_idempotent_and_never_creates_connections`
- `test_asset_revisions_compare_and_swap_and_preserve_history`
- `test_tenant_scope_covers_assets_references_history_and_runs`
- `test_write_permission_and_csrf_are_enforced`
- `test_credentials_values_and_credential_bearing_urls_are_rejected`
- `test_prompt_preview_reports_missing_variables_and_real_assertions`
- `test_bilingual_bm25_retrieval_and_benchmark_results`
- `test_workflow_preview_gates_high_amount_and_creates_no_business_effect`
- `test_workflow_rejects_missing_or_misordered_controls`
- `test_guardrail_runs_block_and_redact_as_configured`
- `test_budget_calculates_a_scenario_without_claiming_provider_billing`
- `test_archive_blocks_runs_but_retains_revisions_and_evidence`
- `test_schema_v2_to_v3_keeps_accounts_and_existing_records`
- `test_workflow_links_are_version_pinned_and_changed_sources_fail_closed`
- `test_knowledge_citations_pin_version_and_content_hash`
- `test_model_validation_does_not_claim_a_live_connection`

</details>

<details>
<summary>backend/tests/test_workbench_environment_context.py — 8 named declarations</summary>

- `test_internal_asset_lifecycle_history_and_run_keep_environment`
- `test_starter_is_idempotent_within_each_internal_environment`
- `test_workflow_references_corpus_and_guardrails_use_internal_context`
- `test_cached_foreign_asset_cannot_preview_or_snapshot`
- `test_internal_durable_creation_recovery_control_and_worker_gate`
- `test_cancellation_cannot_mutate_a_foreign_context_action`
- `test_worker_claim_context_fences_relabelled_run`
- `test_public_context_selection_remains_disabled`

</details>

<details>
<summary>backend/tests/test_workflow_copy.py — 5 named declarations</summary>

- `test_workflow_copy_rebinds_all_references_and_keeps_dependencies_unchanged`
- `test_workflow_copy_rejects_unreviewed_missing_or_changed_reference_mappings`
- `test_reference_lookup_is_owner_assigned_active_scoped_and_metadata_only`
- `test_standalone_receipt_fingerprint_remains_compatible_with_previous_release`
- `test_workflow_without_linked_designs_needs_no_mapping_and_still_starts_as_draft`

</details>

<details>
<summary>frontend/tests/connectorCheck.test.ts — 3 named declarations</summary>

- `supplier review pins the connector and granted route without accepting operation or URL fields`
- `synthetic verification and uncertain results never imply customer acceptance`
- `interrupted intake retains an actor/environment key until cancellation is acknowledged`

</details>

<details>
<summary>frontend/tests/environmentAssetCopy.test.ts — 6 named declarations</summary>

- `workflow review requires every referenced step exactly once and pins target versions`
- `standalone copy payloads preserve their original protocol and workflow outcomes are accepted`
- `uncertain workflow copying cannot silently replace a reviewed target mapping`
- `copy review pins source and target versions and requires a new draft name`
- `copy and cancellation outcomes must match the original source and safe result contract`
- `uncertain copies retain one key until recovery or server-fenced cancellation is acknowledged`

</details>

<details>
<summary>frontend/tests/environmentMembership.test.ts — 4 named declarations</summary>

- `assignment confirmation pins both environment and member revisions`
- `protected owners, archived environments and preview snapshots have no writes`
- `only active reviewed candidates can be assigned, without activating a preparing environment`
- `missing, mismatched or incomplete acknowledgements never count as a confirmed change`

</details>

<details>
<summary>frontend/tests/environmentRecovery.test.ts — 8 named declarations</summary>

- `runtime recovery never crosses workspace, user, environment or request kind`
- `legacy staging metadata stays recoverable without copying prompts or changing its key`
- `legacy staging receipts cannot be adopted into production or another resource`
- `acknowledging v2 cannot delete a different pending v1 intent`
- `late cleanup and invalid recovery receipts preserve newer pending records`
- `unknown and malformed acknowledgements retain the original key through a scope upgrade`
- `storage read/write failures block submission and preserve legacy recovery`
- `workspace provisioning remains shared while managed runtime panels get distinct keys`

</details>

<details>
<summary>frontend/tests/environmentRuntime.test.ts — 3 named declarations</summary>

- `retirement requires a paused snapshot, review and exact typed key`
- `reviewed runtime control pins the environment version and selected-session count`
- `runtime control rejects current, staging, busy, incomplete, nonlocal and unreviewed snapshots`

</details>

<details>
<summary>frontend/tests/environmentSetup.test.ts — 3 named declarations</summary>

- `preparation validates keys and audit reasons before sending a request`
- `archive and restore preserve the reviewed version`
- `current, runtime enabled, unknown and malformed records offer no lifecycle controls`

</details>

<details>
<summary>frontend/tests/environmentSwitch.test.ts — 3 named declarations</summary>

- `activation requires an assigned owner, local availability, an empty preparing namespace and review`
- `selection carries both reviewed revisions and the current session binding`
- `logout carries the selected environment and session revision after switching`

</details>

<details>
<summary>frontend/tests/functionPlans.test.ts — 5 named declarations</summary>

- `all 216 function screens have valid domain controls, role guidance, states and handoff`
- `UI review phase requires manual acceptance and remains a planning phase`
- `every function action and screen state has an effect-free preview`
- `unknown actions, blank review notes and unknown scenarios are rejected`
- `secret references and percentage boundaries validate before saving`

</details>

<details>
<summary>frontend/tests/inferenceRecovery.test.ts — 3 named declarations</summary>

- `a reload recovers only scoped key and fingerprint metadata`
- `invalid or corrupt recovery state is ignored`
- `request fingerprints are stable and change with the requested intent`

</details>

<details>
<summary>frontend/tests/interfaceDesign.test.ts — 4 named declarations</summary>

- `all 18 module defaults have a complete valid configuration`
- `references, URLs and lists reject unsafe or incomplete values`
- `review phase requires all criteria and field changes remain dirty`
- `handoff request is a planned payload and retains configuration version`

</details>

<details>
<summary>frontend/tests/liveRequests.test.ts — 11 named declarations</summary>

- `procurement requests preserve the independent gate and governed payload boundaries`
- `real document intake rejects PDF, path names and oversized files`
- `uncertain and terminal runs expose no blind retry`
- `reload recovery retains only a scoped key and fingerprint and reuses that key`
- `a changed uncertain intent is blocked and definite input rejection clears it`
- `document updates and retrieval checks have isolated recovery scopes`
- `a stale revision rejection clears only the rejected update intent`
- `customer supplier references are bounded and never become URL paths`
- `queued binary intake accepts only bounded plain supported files`
- `queued intake recovery is isolated by request kind, organization and author`
- `Search and member recovery stay scoped; definitive pre-admission conflicts allow revised intent`

</details>

<details>
<summary>frontend/tests/operationalModel.test.ts — 9 named declarations</summary>

- `all 18 dedicated operational experiences have valid defaults and executable transition graphs`
- `run pause resume cancel retry and rollback follow valid states`
- `denied, outage, uncertain and stale reviews preserve state without auto retry`
- `invalid transitions, role denial and malformed event chains fail`
- `numeric estimates use entered values and handle zero capacity`
- `file intake accepts metadata only and rejects unsupported or oversized files atomically`
- `schema, secret references and actual calendar dates validate before applying`
- `navigation guard retains pending destination until user chooses to leave`
- `stale cleanup cannot remove a newer active navigation guard`

</details>

<details>
<summary>frontend/tests/precisionTargets.test.ts — 3 named declarations</summary>

- `legacy and disabled targets preserve the original request shape`
- `whole percentage targets including zero and one hundred remain explicit`
- `invalid or unfinished enabled inputs cannot become a saved request`

</details>

<details>
<summary>frontend/tests/productExperience.test.ts — 5 named declarations</summary>

- `the product baseline covers each catalog area once and every journey target exists`
- `all catalog functions support valid examples while refusing malformed numeric, reference and choice inputs`
- `the review journey separates submit and decision personas and retains a versioned event trail`
- `auditors, denied access, stale versions, empty notes and unavailable services cannot mutate examples`
- `uncertain outcomes expose reconciliation rather than resubmission`

</details>

<details>
<summary>frontend/tests/runIntent.test.ts — 5 named declarations</summary>

- `a new acknowledged intent gets a fresh key even with identical fields`
- `an uncertain response retains its key for a retry, including after commit`
- `different payloads do not share an uncertain request key`
- `an incomplete acknowledgement must not retire the recovery key`
- `success feedback identifies the actual reference and independent review state`

</details>

<details>
<summary>frontend/tests/sessionContext.test.ts — 5 named declarations</summary>

- `context changes invalidate old requests while repeated discovery preserves the epoch`
- `new sessions and identities reset the context; invalid discovery cannot replace it`
- `API pins runtime requests, leaves discovery unpinned and rejects late responses`
- `stale server context invalidates client memory`
- `view resets retain uncertain action keys only in their original actor context`

</details>

<details>
<summary>frontend/tests/supplierEvidence.test.ts — 3 named declarations</summary>

- `Python and browser canonical checksums match for Unicode and nested values`
- `valid unsigned report retains unresolved outcome`
- `tampering and account, environment, check or format mismatches prevent download`

</details>

<details>
<summary>frontend/tests/uiHandoff.test.ts — 17 named declarations</summary>

- `UI handoff round-trip preserves bounded records and complete review checklists`
- `handoffs cannot move between account or organization scopes`
- `missing, duplicate and unknown catalog functions are rejected`
- `import does not trust file-defined field schemas or unsafe values`
- `unknown flags, malformed versions and oversized or unsafe JSON fail closed`
- `review markers require all criteria and legacy markers are not promoted automatically`
- `metadata-only export preserves UI reviews without retaining examples`
- `duplicate examples and unbounded histories cannot be restored or extended`
- `one example for every agreed function fits into a single resumable handoff`
- `new handoffs retain explicit environment scope in full and review-only exports`
- `older scoped files preserve staging review work without acquiring production scope`
- `release or schema downgrades cannot smuggle another environment into staging`
- `unscoped legacy examples remain staging-only and never restore review attestations`
- `invalid target scope and missing new-file environment fail closed`
- `candidate application must match its original actor, workspace and environment`
- `a file that finishes after the context changes cannot become an import candidate`
- `a later file selection wins and the captured target scope cannot be relabelled`

</details>

<details>
<summary>policies/nexus_test.rego — 5 named declarations</summary>

- `test_read_allowed`
- `test_unknown_denied`
- `test_threshold_allowed`
- `test_above_threshold_reviewed`
- `test_above_maximum_denied`

</details>

## Named case index — additional local review files

These declarations are present in the local review branch only. Their presence does not imply GitHub publication or an independently observed pass for each case.

<details>
<summary>backend/tests/test_alert_notifications.py — 17 named declarations; local review source</summary>

- `test_disabled_by_default_and_reads_do_not_contact_receiver`
- `test_signed_scoped_payload_acknowledgement_and_no_duplicate_delivery`
- `test_uncertain_receiver_outcomes_are_durable_and_never_retried`
- `test_unavailable_secret_admits_nothing_and_does_not_send`
- `test_destination_binding_and_owner_revocation_are_rechecked`
- `test_saved_sample_must_be_firing_fresh_current_and_same_scope`
- `test_owner_alone_enables_delivery`
- `test_authorized_operators_can_send_owner_enabled_samples`
- `test_policy_receipt_recovery_never_reactivates_and_send_replay_does_not_require_active_channel`
- `test_persisted_pending_after_interrupted_settlement_never_resends`
- `test_concurrent_distinct_intents_for_same_sample_send_only_once`
- `test_receiver_settings_reject_unreviewed_destinations`
- `test_admission_is_committed_before_transport_and_uses_pinned_destination`
- `test_csrf_send_permission_and_revoked_environment_prevent_transport`
- `test_full_notification_history_blocks_new_send_but_not_policy_disable`
- `test_equivalent_host_case_and_default_port_keep_destination_binding`
- `test_dripping_response_checks_elapsed_time_before_buffer_aggregation`

</details>

<details>
<summary>backend/tests/test_alert_routing.py — 17 named declarations; local review source</summary>

- `test_default_off_reads_and_idle_dispatch_do_not_create_work`
- `test_monitor_only_queues_and_dispatch_claims_before_transport`
- `test_unchanged_episode_does_not_repeat_but_clear_then_refire_queues_new_episode`
- `test_claim_rechecks_current_dependencies_and_cancels_without_http`
- `test_old_episode_cannot_send_after_clear_and_refire`
- `test_unknown_and_interrupted_pending_are_not_retried`
- `test_queued_payload_is_immutable_while_later_observation_counts_change`
- `test_concurrent_dispatchers_attempt_a_queued_intent_once`
- `test_replay_recovery_and_new_review_do_not_activate_old_route`
- `test_only_owner_configures_but_authenticated_members_can_read`
- `test_dependency_versions_csrf_and_scope_are_enforced`
- `test_capacity_preserves_monitor_reading_and_reserves_policy_disable`
- `test_dispatch_refuses_other_schema_without_migration`
- `test_conflicting_configuration_cancels_unclaimed_work_without_transport`
- `test_old_event_expires_even_when_latest_monitor_observation_is_fresh`
- `test_worker_cli_requires_explicit_scope_and_mode`
- `test_worker_cli_unavailable_does_not_claim_no_external_attempt`

</details>

<details>
<summary>backend/tests/test_answer_evaluation.py — 21 named declarations; local review source</summary>

- `test_demo_is_bilingual_and_never_model_acceptance`
- `test_failures_are_counted_per_language_even_with_other_positive_labels`
- `test_positive_labels_do_not_prove_semantics`
- `test_refusals_must_not_cite_unavailable_documents`
- `test_incomplete_or_mismatched_runs_fail_closed`
- `test_changed_answer_requires_new_review`
- `test_all_review_labels_are_required_strict_booleans`
- `test_ambiguous_or_malformed_json_is_rejected`
- `test_bounded_file_read`
- `test_duplicate_citations_rejected`
- `test_cli_demo_does_not_replace_reports_or_expose_text`
- `test_cli_supplied_reviews_reports_quality_failure`
- `test_fixture_export_is_portable_ascii_with_arabic_preserved`
- `test_prompt_export_excludes_reference_answers_rubric_and_scenario_ids`
- `test_response_template_contains_no_canned_answer_or_preselected_behavior`
- `test_preparation_binds_answers_but_never_supplies_reviewer_decisions`
- `test_invalid_quality_is_not_silently_approved_or_removed_by_preparation`
- `test_prepare_review_rejects_invalid_response_files`
- `test_cli_exports_utf8_without_replacing_existing_files`
- `test_cli_prepare_then_review_with_changed_response_requires_fresh_labels`
- `test_cli_disallows_ambiguous_preparation_and_scoring_flags`

</details>

<details>
<summary>backend/tests/test_answer_reviews.py — 11 named declarations; local review source</summary>

- `test_independent_saved_answer_review_is_read_only_until_confirmed_and_idempotent`
- `test_author_role_csrf_and_tenant_boundaries`
- `test_review_rechecks_source_at_record_time`
- `test_retention_or_lost_source_does_not_leave_labels_current`
- `test_document_acl_revocation_withholds_source_and_review_labels`
- `test_review_labels_use_explicit_bounded_values`
- `test_review_requires_confirmation_and_valid_intent_key`
- `test_changed_answer_marks_recorded_assessment_stale_without_rewriting_labels`
- `test_capacity_does_not_block_recovery_of_existing_assessment`
- `test_cancel_unrecorded_intent_fences_late_submission_and_is_recoverable`
- `test_cancelling_an_already_recorded_intent_recovers_without_deleting_review`

</details>

<details>
<summary>backend/tests/test_audit_retention.py — 13 named declarations; local review source</summary>

- `test_default_is_off_and_expiry_does_not_remove_payload`
- `test_preview_and_confirmed_apply_preserve_audit_and_replay_receipt`
- `test_active_hold_blocks_selection_and_requires_versioned_release`
- `test_hold_added_then_released_still_invalidates_existing_preview`
- `test_stale_plan_never_partially_purges`
- `test_newly_eligible_snapshot_is_not_added_to_saved_plan`
- `test_only_old_expired_current_scope_payloads_are_eligible`
- `test_policy_and_plan_recovery_are_own_scoped_and_never_apply`
- `test_only_owner_can_manage_retention`
- `test_retention_minimum_and_strict_integer_bound`
- `test_csrf_stale_policy_and_revoked_environment_block_changes`
- `test_purging_frees_payload_capacity_but_keeps_receipts`
- `test_final_policy_history_slot_is_reserved_for_disabling`

</details>

<details>
<summary>backend/tests/test_authorized_neural_search.py — 12 named declarations; local review source</summary>

- `test_disabled_by_default_and_explicit_operator_settings`
- `test_real_client_checks_digest_before_text_and_after_embedding`
- `test_api_filters_before_embedding_pins_model_and_recovers_without_repeating`
- `test_completion_rechecks_source_and_operator_configuration`
- `test_empty_corpus_no_provider_calls_and_worker_failure_is_not_zero_calls`
- `test_corpus_limit_and_server_only_model_fields`
- `test_worker_groups_before_top_k_and_parent_rejects_wrong_model_protocol`
- `test_legacy_request_fingerprint_and_defaults_remain_unchanged`
- `test_embedding_settings_load_from_environment_without_operator_file`
- `test_neural_worker_dispatch_uses_hard_parent_deadline_without_real_process`
- `test_real_child_rejects_unpinned_payload_before_any_http`
- `test_operator_configuration_rejects_unsupported_inputs`

</details>

<details>
<summary>backend/tests/test_billing_reviews.py — 9 named declarations; local review source</summary>

- `test_matching_fields_snapshot_and_recovery_never_contact_provider_or_adjust_ledger`
- `test_discrepancy_sign_and_optional_coverage_are_explicit`
- `test_unknown_calls_are_not_zero_cost_matches_and_reservations_stay_held`
- `test_saved_report_remains_historical_when_local_usage_is_reconciled`
- `test_invalid_statement_shapes_fail_before_creating_receipt`
- `test_micro_usd_amounts_are_strict_bounded_integers`
- `test_duplicates_cross_scope_month_and_permission_boundaries`
- `test_changed_payload_conflicts_and_capacity_is_bounded`
- `test_same_workspace_other_environment_cannot_read_or_reference_calls`

</details>

<details>
<summary>backend/tests/test_business_reference.py — 16 named declarations; local review source</summary>

- `test_atomic_purchase_replay_changed_body_and_read_only_reconciliation`
- `test_supplier_read_receipt_and_cross_action_key_conflict`
- `test_request_headers_cannot_expand_credential_scope`
- `test_body_scope_must_match_bound_headers`
- `test_missing_receipt_never_creates_an_effect`
- `test_same_key_is_independent_across_authorized_scopes`
- `test_receipts_survive_store_reopen_and_app_recreation`
- `test_concurrent_duplicate_requests_create_one_synthetic_purchase`
- `test_effect_failure_rolls_back_the_authoritative_receipt`
- `test_immutable_wire_arguments_are_not_silently_normalized`
- `test_validation_errors_do_not_echo_inputs`
- `test_request_bounds_duplicate_headers_contract_and_capacity`
- `test_existing_missing_or_unrelated_workspaces_and_ambiguous_credentials_are_rejected`
- `test_developer_example_ignores_operator_config_and_cleans_its_workspace`
- `test_developer_example_publication_failure_cannot_report_completion`
- `test_existing_http_adapter_works_with_reference_api_and_recovers_committed_timeout`

</details>

<details>
<summary>backend/tests/test_collector_metrics.py — 9 named declarations; local review source</summary>

- `test_disabled_by_default_and_owner_status_contains_no_binding_values`
- `test_cookie_free_token_reads_only_fixed_scope_and_ignores_no_browser_selection`
- `test_machine_token_cannot_replace_owner_session_or_legacy_metrics_token`
- `test_valid_credential_cannot_choose_another_scope`
- `test_live_authorizing_binding_is_checked_for_every_scrape`
- `test_revocation_during_read_withholds_the_pending_response`
- `test_partial_or_invalid_configuration_fails_without_echoing_inputs`
- `test_token_must_be_distinct_and_pilot_binding_is_staging_only`
- `test_mounted_credential_is_resolved_at_startup_without_showing_path`

</details>

<details>
<summary>backend/tests/test_cost_groups.py — 11 named declarations; local review source</summary>

- `test_default_unassigned_report_is_read_only_and_redacted`
- `test_group_and_unassigned_totals_partition_all_states_and_exact_scope`
- `test_amounts_above_javascript_integer_precision_remain_exact_decimal_strings`
- `test_mapping_changes_reattribute_historical_month_without_touching_calls`
- `test_archived_routes_can_be_attributed_without_changing_the_route`
- `test_invalid_mappings_rejected_before_write`
- `test_stale_model_policy_missing_route_and_permission_checks`
- `test_invalid_periods_rejected`
- `test_history_receipts_and_totals_do_not_cross_workspace_or_environment`
- `test_final_history_slot_can_clear_mapping_without_deleting_costs`
- `test_ambiguous_persisted_mapping_fails_instead_of_double_counting`

</details>

<details>
<summary>backend/tests/test_csv_intake.py — 7 named declarations; local review source</summary>

- `test_csv_preserves_literal_cells_quoted_commas_multiline_bom_and_bilingual_text`
- `test_csv_bounds_and_invalid_inputs_fail_without_partial_text`
- `test_csv_exact_row_column_cell_bounds_and_blank_records`
- `test_csv_normal_api_requires_review_and_preserves_provenance_acl_and_literal_formula`
- `test_malformed_csv_worker_records_fixed_failure_and_archive_discards_source`
- `test_csv_capabilities_and_ocr_rejection_without_enabling_any_worker`
- `test_csv_protocol_rejects_false_or_unbounded_metadata`

</details>

<details>
<summary>backend/tests/test_docker_recovery_tooling.py — 19 named declarations; local review source</summary>

- `test_docker_unicode_output_and_undecodable_diagnostics_do_not_break_success`
- `test_build_progress_is_discarded_without_decoding_arbitrary_bytes`
- `test_invalid_machine_response_has_fixed_error_without_raw_decode_failure`
- `test_git_response_uses_binary_capture_and_explicit_utf8`
- `test_runtime_invalid_docker_metadata_fails_before_start_without_decoder_thread`
- `test_local_docker_socket_endpoints`
- `test_remote_and_ambiguous_docker_endpoints_refused`
- `test_container_user_matches_nonroot_unix_fixture_owner`
- `test_root_or_invalid_fixture_user_refused`
- `test_environment_does_not_inherit_operator_runtime_or_remote_host`
- `test_workspace_cleanup_requires_matching_marker_and_preserves_neighbors`
- `test_workspace_cleanup_rejects_parent_itself`
- `test_image_cleanup_refuses_wrong_owner_without_remove`
- `test_source_export_rejects_unsafe_members`
- `test_source_gate_refuses_dirty_checkout_before_archive`
- `test_check_mode_never_contacts_engine_or_creates_fixture`
- `test_orchestration_preserves_uncertain_runtime_mounts_and_redacts_password`
- `test_real_disposable_fixture_preparation_without_env_or_docker`
- `test_gateway_preserves_http_and_never_uses_client_selected_destination`

</details>

<details>
<summary>backend/tests/test_document_copies.py — 7 named declarations; local review source</summary>

- `test_exact_text_across_metadata_and_read_only_receipt`
- `test_only_visible_copies_are_counted_and_paged`
- `test_scope_status_and_hash_collision_are_excluded`
- `test_stale_source_and_inconsistent_source_fail_closed`
- `test_replaced_and_deleted_candidates_disappear`
- `test_query_bounds`
- `test_normal_auth_and_required_version`

</details>

<details>
<summary>backend/tests/test_durable_attention.py — 6 named declarations; local review source</summary>

- `test_normal_queued_and_successful_work_does_not_enter_attention_queue`
- `test_independent_review_and_pending_business_approval_are_both_visible`
- `test_unknown_and_cancelling_effects_stay_visible_without_replay`
- `test_filtered_pagination_and_workspace_environment_isolation`
- `test_old_step_actions_do_not_raise_attention_for_a_later_cursor`
- `test_filter_uses_existing_auth_and_rejects_invalid_values`

</details>

<details>
<summary>backend/tests/test_durable_conditions.py — 9 named declarations; local review source</summary>

- `test_match_keeps_both_independent_approval_gates_and_one_purchase`
- `test_nonmatch_skips_purchase_and_reports_route_without_supplier_values`
- `test_condition_refuses_inconsistent_verified_sources`
- `test_nonmatch_cannot_skip_submitted_or_missing_steps`
- `test_invalid_conditions_are_rejected_before_creating_runs`
- `test_condition_rule_is_pinned_by_idempotency_and_recovery`
- `test_paused_condition_does_not_select_a_route_until_resumed`
- `test_uncertain_supplier_cannot_choose_a_route_until_original_action_is_reconciled`
- `test_evidence_rejects_false_branch_or_skip_claims`

</details>

<details>
<summary>backend/tests/test_durable_evidence.py — 8 named declarations; local review source</summary>

- `test_completed_snapshot_is_checksummed_private_and_read_only`
- `test_checkpoint_review_and_pending_purchase_remain_separate`
- `test_unknown_cancelled_and_reconciled_snapshots_never_dispatch`
- `test_export_permissions_workspace_environment_and_missing_run`
- `test_inconsistent_ledgers_cannot_export_valid_evidence`
- `test_recorded_connector_mode_is_not_replaced_by_current_configuration`
- `test_dispatch_blocked_action_can_be_reported_without_claiming_completion`
- `test_normalized_purchase_and_completed_business_approval_are_exportable`

</details>

<details>
<summary>backend/tests/test_durable_schedule.py — 10 named declarations; local review source</summary>

- `test_persisted_schedule_survives_new_app_and_never_starts_early`
- `test_pause_resume_retry_and_lease_recovery_keep_scheduled_floor`
- `test_cancel_before_start_stays_cancelled_after_due_time`
- `test_scheduled_replay_and_recovery_keep_original_time_even_after_it_passes`
- `test_new_out_of_window_schedules_are_rejected_without_records`
- `test_schedule_requires_a_strict_integer`
- `test_seven_day_boundary_and_immediate_legacy_fingerprint`
- `test_due_scheduled_run_still_requires_independent_and_business_approval`
- `test_authorization_is_rechecked_at_due_time`
- `test_scheduled_time_is_in_unsigned_evidence`

</details>

<details>
<summary>backend/tests/test_environment_background_guards.py — 7 named declarations; local review source</summary>

- `test_new_unfinished_work_blocks_pause_and_preserves_records`
- `test_terminal_history_and_collection_metadata_do_not_block_idle_pause`
- `test_completed_indexed_intake_is_terminal_and_not_deleted`
- `test_new_busy_counts_are_target_scoped_and_cannot_be_overridden_by_owner_reports`
- `test_retire_rechecks_new_work_in_suspended_legacy_state`
- `test_inactive_environment_workers_leave_existing_records_unchanged`
- `test_actual_inflight_mock_notification_blocks_pause_until_transport_finishes`

</details>

<details>
<summary>backend/tests/test_identity_bindings.py — 16 named declarations; local review source</summary>

- `test_binding_deactivates_revokes_sessions_and_preserves_role_assignments`
- `test_replay_and_recovery_do_not_deactivate_a_later_reactivated_account`
- `test_workspace_receipt_survives_environment_context_without_reapplying`
- `test_clearing_binding_leaves_member_inactive_and_pilot_activation_requires_binding`
- `test_owner_self_foreign_targets_and_other_receipt_owners_are_protected`
- `test_duplicate_identity_returns_generic_error_without_changing_target`
- `test_stale_sessions_and_issuer_changes_block_without_mutation`
- `test_invalid_identity_review_is_rejected`
- `test_clear_allowed_without_issuer_but_binding_requires_configured_issuer`
- `test_misconfigured_issuer_credentials_are_never_returned`
- `test_writes_require_csrf_and_current_environment_access`
- `test_pilot_oidc_denies_unbound_active_account_without_email_autolinking`
- `test_pilot_oidc_accepts_exact_prebound_identity`
- `test_reviewed_member_binding_and_separate_activation_support_mock_pilot_signin`
- `test_another_owner_cannot_recover_the_original_actors_intent`
- `test_receipt_capacity_preserves_active_target_and_existing_history`

</details>

<details>
<summary>backend/tests/test_index_collections.py — 8 named declarations; local review source</summary>

- `test_larger_corpus_partitions_without_dispatch_and_publishes_complete_searchable_set`
- `test_collection_readiness_never_returns_a_partial_index_set`
- `test_failed_admission_rolls_back_entire_collection`
- `test_cancel_only_unfinished_jobs_and_require_fresh_collection_token`
- `test_source_change_makes_collection_stale_and_hides_full_set_selection`
- `test_scope_permissions_source_versions_and_empty_selection`
- `test_eight_snapshot_boundary_and_oversized_selection_are_explicit`
- `test_incompatible_child_dimensions_cannot_be_selected_as_complete_collection`

</details>

<details>
<summary>backend/tests/test_indexed_review_comparison.py — 8 named declarations; local review source</summary>

- `test_normal_api_uses_saved_measurements_and_keeps_query_identity_private`
- `test_mismatched_or_legacy_evidence_fails_closed`
- `test_same_review_or_same_search_cannot_appear_as_independent_comparison`
- `test_access_and_staleness_apply_to_both_sides`
- `test_query_identity_is_keyed_and_scope_bound`
- `test_model_change_is_reported_without_claiming_causal_improvement`
- `test_reversed_expected_order_and_notes_do_not_change_label_compatibility`
- `test_negative_comparisons_keep_metrics_not_applicable`

</details>

<details>
<summary>backend/tests/test_indexed_search_reviews.py — 10 named declarations; local review source</summary>

- `test_normal_api_metrics_replay_recovery_and_no_model_execution`
- `test_negative_and_missing_expected_sources_are_measured_without_optimism`
- `test_precision_uses_complete_expected_set_not_only_recall`
- `test_access_revocation_filters_history_and_hides_saved_review`
- `test_review_staleness_and_recovery_survive_index_removal`
- `test_invalid_or_query_bearing_reviews_are_rejected`
- `test_stale_failed_and_direct_searches_cannot_be_relabelled_as_index_reviews`
- `test_changed_saved_run_cannot_silently_change_review_metrics`
- `test_reader_revocation_hides_review_and_recovery_for_its_author`
- `test_changed_source_marks_saved_review_stale_and_blocks_new_measurement`

</details>

<details>
<summary>backend/tests/test_inference_retention.py — 13 named declarations; local review source</summary>

- `test_default_disabled_and_preview_read_are_not_deletion`
- `test_preview_apply_removes_only_answer_and_citations_with_tombstone`
- `test_actual_inference_replay_recovery_and_history_never_redispatch_after_removal`
- `test_age_status_scope_and_hold_boundaries`
- `test_changed_or_expired_preview_removes_nothing`
- `test_hold_versions_and_release_invalidate_earlier_preview`
- `test_explicit_confirmation_owner_csrf_and_foreign_plan_boundaries`
- `test_policy_and_plan_recovery_are_scoped_and_do_not_reapply`
- `test_inventory_pagination_and_bounded_batches_do_not_expand_saved_preview`
- `test_last_policy_slot_can_disable_and_receipts_are_not_deleted`
- `test_strict_policy_input_rejects_unreviewed_values`
- `test_paginated_policy_history_and_plan_receipts_are_redacted_and_scoped`
- `test_revoked_environment_blocks_inventory_recovery_and_apply`

</details>

<details>
<summary>backend/tests/test_lexical_source_diversity.py — 5 named declarations; local review source</summary>

- `test_document_grouping_precedes_top_k_without_changing_scores`
- `test_grouping_keeps_distinct_records_even_when_text_matches`
- `test_acl_before_ranking_revocation_and_other_tenant`
- `test_internal_scope_and_stale_chunks_still_filter_before_grouping`
- `test_search_query_validation`

</details>

<details>
<summary>backend/tests/test_local_embeddings.py — 17 named declarations; local review source</summary>

- `test_exact_unicode_batch_no_truncation_no_redirects_no_proxies`
- `test_remote_or_nonembedding_metadata_blocks_text_before_transmission`
- `test_input_limits_are_checked_before_network`
- `test_invalid_model_and_cloud_tags_never_make_requests`
- `test_invalid_vectors_fail_closed`
- `test_model_binding_and_usage_require_supported_types`
- `test_bad_json_is_bounded_and_does_not_echo_provider_values`
- `test_oversized_response_no_retries_and_late_completion`
- `test_http_errors_do_not_follow_redirects_retry_or_echo`
- `test_transport_timeout_is_sanitized`
- `test_cosine_ranking_filters_negative_and_zero_and_breaks_ties_by_position`
- `test_cosine_threshold_and_top_k_are_applied_to_real_vectors`
- `test_invalid_ranking_controls_do_not_make_requests`
- `test_default_exercise_has_no_network_and_receipt_contains_no_text_or_vectors`
- `test_publication_failure_leaves_no_success_or_temporary_receipt`
- `test_validated_batch_is_snapshotted_before_metadata_request`
- `test_ranker_corpus_count_uses_the_same_snapshot_as_its_vectors`

</details>

<details>
<summary>backend/tests/test_local_reranking.py — 13 named declarations; local review source</summary>

- `test_protocol_checks_local_identity_before_sending_text_and_returns_only_permutation`
- `test_malformed_duplicate_or_hallucinated_positions_are_rejected`
- `test_free_text_extra_fields_and_ambiguous_json_are_rejected`
- `test_normal_api_reorders_only_original_hits_and_recovery_never_repeats_model`
- `test_disabled_and_different_query_fail_before_dispatch`
- `test_completion_fences_discard_all_reordered_hits`
- `test_review_comparison_can_measure_rank_change_and_discloses_reranking`
- `test_scope_and_recursive_reranking_are_rejected`
- `test_operator_config_validation_and_default_are_explicit`
- `test_deadline_and_response_byte_limit_are_enforced`
- `test_digest_change_after_chat_discards_otherwise_valid_order`
- `test_caller_list_mutation_during_metadata_cannot_change_authorized_input`
- `test_isolated_child_rejects_unpinned_reranking_before_http`

</details>

<details>
<summary>backend/tests/test_model_spending.py — 12 named declarations; local review source</summary>

- `test_default_has_no_new_limit_and_checked_policy_is_preserved_in_call`
- `test_projection_blocks_before_provider_and_rolls_back_new_reservation`
- `test_unknown_reservations_count_and_usage_settlement_retains_policy_evidence`
- `test_required_mode_blocks_unassigned_new_route_and_does_not_replay_old_calls`
- `test_cap_applies_across_model_versions_and_lowering_does_not_change_history`
- `test_policy_replay_recovery_and_stale_version_cannot_reactivate_old_limits`
- `test_owner_write_export_read_and_workspace_scope`
- `test_limits_are_bounded_strict_micro_usd`
- `test_server_workspace_budget_still_applies_under_a_larger_route_cap`
- `test_pending_request_reservation_blocks_overlapping_model_admission`
- `test_zero_dollar_cap_allows_zero_provider_cost_local_inference`
- `test_policy_and_usage_are_isolated_between_environments`

</details>

<details>
<summary>backend/tests/test_model_uncertainty.py — 10 named declarations; local review source</summary>

- `test_default_has_no_added_guard_and_configured_receipt_preserves_admission_context`
- `test_unknown_outcome_blocks_next_admission_without_new_reservation_or_retry`
- `test_owner_reconciliation_reopens_admission_and_preserves_spend_and_uncertainty_context`
- `test_counts_span_periods_but_exclude_pending_completed_other_routes_and_scopes`
- `test_limits_follow_route_id_across_versions_and_policy_changes_do_not_settle_outcomes`
- `test_strict_limits_reject_without_policy_write`
- `test_duplicate_models_owner_permission_csrf_and_archived_rules`
- `test_recovery_and_replay_preserve_superseded_receipt_and_scope`
- `test_final_history_slot_can_clear_all_guards`
- `test_inconsistent_active_policy_fails_closed_before_provider`

</details>

<details>
<summary>backend/tests/test_multi_index_search.py — 10 named declarations; local review source</summary>

- `test_combined_query_embeds_once_deduplicates_passages_and_replays_canonical_selection`
- `test_invalid_selections_cannot_dispatch_a_partial_search`
- `test_all_selected_snapshots_are_rechecked_after_query_embedding`
- `test_combined_search_review_and_comparison_keep_every_snapshot`
- `test_other_actor_and_workspace_cannot_query_selected_indexes`
- `test_global_document_diversity_and_top_k_apply_after_union`
- `test_legacy_single_index_request_fingerprint_remains_replayable`
- `test_eight_snapshots_are_supported_with_one_embedding_request`
- `test_combined_corpus_can_exceed_one_snapshot_without_resending_passages`
- `test_incompatible_model_snapshots_fail_before_any_query_call`

</details>

<details>
<summary>backend/tests/test_neural_index_jobs.py — 14 named declarations; local review source</summary>

- `test_enqueue_is_nonexecuting_replayable_and_worker_publishes_searchable_index`
- `test_pause_resume_reuses_committed_batches`
- `test_expired_batch_requires_acknowledged_resume_and_old_result_cannot_publish`
- `test_cancel_during_batch_waits_for_worker_then_discards_staging_vectors`
- `test_source_change_before_first_batch_invalidates_empty_stage`
- `test_scoped_controls_stale_versions_and_build_removal_guard`
- `test_pause_during_batch_keeps_the_checkpoint_and_resumes_remaining_work`
- `test_startup_recovers_expired_lease_without_implicit_model_retry`
- `test_checkpoint_corruption_fails_before_dispatch_and_purges_stage`
- `test_worker_can_claim_another_job_while_first_lease_is_active`
- `test_requester_revocation_after_dispatch_blocks_publication`
- `test_cancelled_expired_batch_is_purged_without_retry`
- `test_lease_expiring_during_finalization_rolls_back_only_uncommitted_batch`
- `test_index_worker_shares_inflight_capacity_with_search`

</details>

<details>
<summary>backend/tests/test_neural_index_runtime.py — 8 named declarations; local review source</summary>

- `test_build_query_and_recover_use_vectors_without_resending_source_text`
- `test_deleted_snapshot_cannot_repeat_a_completed_build_intent`
- `test_completion_rechecks_sources_configuration_and_worker_protocol`
- `test_permissions_preflight_invalidation_and_reviewed_removal`
- `test_build_and_search_share_concurrency_admission`
- `test_disabled_model_and_stale_sources_do_not_dispatch`
- `test_client_cannot_supply_embedding_results_or_model_identity`
- `test_timeout_receipt_recovers_without_repeating_and_counts_are_unknown`

</details>

<details>
<summary>backend/tests/test_neural_index_storage.py — 14 named declarations; local review source</summary>

- `test_persisted_index_ranks_current_sources_without_exposing_vectors`
- `test_normal_document_updates_atomically_purge_all_vectors_and_invalidate_snapshot`
- `test_failed_document_update_keeps_index_and_vectors`
- `test_invalidation_purges_whole_affected_snapshot_and_preserves_other_indexes`
- `test_persistent_ranking_groups_documents_before_top_k`
- `test_workspace_capacity_requires_explicit_removal`
- `test_owner_account_environment_and_source_revocation_are_enforced`
- `test_inactive_actor_and_model_or_storage_tampering_fail_closed`
- `test_purge_and_invalidation_roll_back_with_failed_source_transaction`
- `test_removal_requires_version_and_can_remove_invalidated_metadata`
- `test_vector_bounds_reject_invalid_values_before_storage`
- `test_schema11_upgrade_preserves_accounts_sources_and_is_idempotent`
- `test_failed_schema12_upgrade_rolls_back_new_tables_and_marker`
- `test_synthetic_backup_restores_stored_index_and_functioning_source_api`

</details>

<details>
<summary>backend/tests/test_notification_reviews.py — 10 named declarations; local review source</summary>

- `test_read_and_owner_report_preserve_transport_and_are_not_verified_delivery`
- `test_corrections_append_revisions_and_old_intent_replay_does_not_replace_latest`
- `test_transport_settlement_marks_old_pending_review_stale`
- `test_review_eligibility_uses_actual_claim_age_and_excludes_settled_or_unsent_intents`
- `test_stale_transport_snapshot_and_review_version_prevent_unreviewed_write`
- `test_owner_permission_required_for_inventory_history_and_record`
- `test_scope_csrf_recovery_and_revocation_boundaries`
- `test_capacity_preserves_original_transport_and_all_prior_reports`
- `test_concurrent_reports_cannot_create_duplicate_review_versions`
- `test_invalid_assertions_or_snapshot_fields_do_not_record_a_review`

</details>

<details>
<summary>backend/tests/test_operational_alerts.py — 12 named declarations; local review source</summary>

- `test_default_disabled_gets_do_not_record_history`
- `test_threshold_boundary_snapshot_is_immutable_and_policy_history_is_explicit`
- `test_fixed_metrics_scope_cutoff_and_expired_lease_boundaries`
- `test_only_owner_changes_policy`
- `test_sample_requires_operate_permission`
- `test_operators_can_record_disabled_sample`
- `test_invalid_rules_rejected`
- `test_duplicate_rules_and_missing_csrf_or_key_rejected`
- `test_idempotency_stale_version_and_own_recovery_never_reactivate`
- `test_all_disabled_rules_remain_disabled_and_unconfigured_metrics_do_not_fire`
- `test_bounded_history_refuses_new_writes_without_removing_old_receipts`
- `test_alert_receipts_reject_conflicting_context_and_revoked_environment`

</details>

<details>
<summary>backend/tests/test_operational_metrics.py — 6 named declarations; local review source</summary>

- `test_owner_preview_and_plaintext_are_fixed_private_read_only_gauges`
- `test_metrics_require_owner_and_do_not_merge_workspace_or_environment_counts`
- `test_selected_local_environment_and_stale_context_headers_are_enforced`
- `test_read_failure_is_not_a_healthy_zero_sample`
- `test_malformed_counts_do_not_emit_invalid_or_injected_samples`
- `test_render_rejects_unexpected_labels_fields_and_nonfinite_timestamp`

</details>

<details>
<summary>backend/tests/test_operational_monitor.py — 18 named declarations; local review source</summary>

- `test_default_disabled_and_gets_do_not_create_state_or_sample`
- `test_periodic_sample_interval_freshness_and_coarse_redaction`
- `test_threshold_change_blocks_immediately_and_requires_new_pinned_monitor_review`
- `test_revoked_configuring_owner_cannot_continue_sampling`
- `test_disabling_stops_work_and_preserves_historical_observation_as_not_current`
- `test_only_owner_can_configure_but_members_can_read_coarse_state`
- `test_invalid_configuration_is_rejected`
- `test_enabled_rules_stale_versions_key_and_csrf_are_required`
- `test_replay_and_own_recovery_do_not_reactivate_old_configuration`
- `test_worker_observations_and_configuration_are_environment_scoped`
- `test_transitions_are_bounded_and_manual_history_is_untouched`
- `test_concurrent_ticks_record_one_state_and_do_not_resample_before_due`
- `test_last_configuration_slot_is_reserved_for_disable`
- `test_duplicate_current_state_fails_without_sampling`
- `test_cli_requires_explicit_scope_and_execution_mode`
- `test_future_check_timestamp_is_not_fresh`
- `test_cli_once_uses_only_injected_disposable_database_and_sanitizes_failure`
- `test_monitor_refuses_schema_mismatch_without_migration_or_state_write`

</details>

<details>
<summary>backend/tests/test_pilot_feature_integration.py — 1 named declarations; local review source</summary>

- `test_copy_review_keyword_diversity_and_saved_quality_share_current_acl`

</details>

<details>
<summary>backend/tests/test_plan_proposals.py — 7 named declarations; local review source</summary>

- `test_preview_is_read_only_and_queue_is_recoverable_with_independent_gate`
- `test_untrusted_answers_fail_closed_without_echoing_contents`
- `test_queue_rechecks_preview_dependencies`
- `test_unavailable_source_cannot_be_queued_after_preview`
- `test_own_source_role_csrf_and_environment_boundaries`
- `test_every_purchase_requires_its_own_preceding_approval`
- `test_small_purchase_also_stops_for_independent_workflow_review`

</details>

<details>
<summary>backend/tests/test_policy_promotion.py — 9 named declarations; local review source</summary>

- `test_preview_and_apply_pin_versions_preserve_source_and_history_and_do_not_switch`
- `test_apply_rechecks_current_policy_and_environment_bindings`
- `test_new_background_work_blocks_previously_reviewed_promotion`
- `test_selected_target_session_and_non_staging_initiator_are_blocked`
- `test_boundary_failure_and_invalid_source_leave_target_unchanged`
- `test_cancel_fences_late_apply_and_is_recoverable`
- `test_owner_csrf_target_and_local_reference_only_controls`
- `test_invalid_policy_history_fails_before_mutation`
- `test_promotion_receipt_requires_current_target_membership`

</details>

<details>
<summary>backend/tests/test_recovery_evidence_verifier.py — 19 named declarations; local review source</summary>

- `test_consistent_fixture_is_not_authenticated_or_executed`
- `test_recomputed_hashes_do_not_replace_required_proof`
- `test_rehashed_authorization_success_cannot_pass`
- `test_required_reproduction_sources_cannot_be_omitted_after_rehashing`
- `test_mapped_reproduction_windows_references_are_supported`
- `test_reproduction_reference_aliases_are_ambiguous`
- `test_windows_receipt_references_normalize_without_relaxing_zip_paths`
- `test_optional_external_pins_must_match`
- `test_changed_artifact_is_rejected`
- `test_missing_report_is_rejected`
- `test_rehashed_junit_counts_cannot_hide_a_failure`
- `test_xml_entities_are_not_processed`
- `test_unsafe_zip_names_are_rejected_without_extraction`
- `test_duplicate_zip_entry_is_rejected`
- `test_duplicate_json_key_is_rejected`
- `test_truncated_zip_is_a_fixed_error`
- `test_large_member_is_refused_before_parsing`
- `test_ordinary_drill_report_is_not_a_version_two_pack`
- `test_cli_runs_in_isolation_without_app_settings_and_has_failure_exit`

</details>

<details>
<summary>backend/tests/test_retrieval_diversity_evaluation.py — 5 named declarations; local review source</summary>

- `test_mode_is_measured_and_saved_while_default_hash_remains_legacy`
- `test_matching_mode_comparison_and_mixed_mode_rejection`
- `test_saved_mode_tampering_fails_closed`
- `test_legacy_missing_fields_stay_passage_mode_and_acl_is_rechecked`
- `test_mode_requires_a_json_boolean`

</details>

<details>
<summary>backend/tests/test_route_draft_copy.py — 4 named declarations; local review source</summary>

- `test_route_copy_resets_target_config_and_revision_without_mutating_source`
- `test_copied_hosted_model_cannot_execute_draft_or_reuse_source_secret`
- `test_route_copy_requires_exact_versions_and_rejects_workflow_mappings`
- `test_replay_preserves_original_reset_receipt_after_target_is_edited`

</details>

<details>
<summary>backend/tests/test_run_evidence_verifier.py — 7 named declarations; local review source</summary>

- `test_actual_run_exports_verify_without_claiming_authenticity`
- `test_changed_checksum_is_detected_but_recomputed_file_is_still_unsigned`
- `test_invalid_or_extended_run_formats_fail_even_with_recomputed_checksum`
- `test_condition_and_skip_inconsistencies_are_rejected`
- `test_optional_scope_checks_match_the_report_exporter`
- `test_cli_stays_standard_library_only_without_database_settings_network_or_writes`
- `test_invalid_run_cli_does_not_echo_report_text_or_private_path`

</details>

<details>
<summary>backend/tests/test_secret_inputs.py — 11 named declarations; local review source</summary>

- `test_direct_and_mounted_values_are_explicit_and_file_newline_is_bounded`
- `test_invalid_file_content_fails_without_leaking_value_or_path`
- `test_nonregular_relative_missing_and_reserved_name_fail`
- `test_symlink_is_not_accepted`
- `test_inode_swap_between_preflight_and_open_fails`
- `test_startup_secret_fields_resolve_files_without_exporting_values_to_environment`
- `test_provider_file_rotation_is_used_once_per_dispatch_without_changing_reference`
- `test_inference_uses_the_credential_rechecked_under_admission_lock`
- `test_provider_secret_failure_blocks_before_network_and_reservation`
- `test_business_file_rotation_and_failure_never_resend`
- `test_status_is_owner_only_and_reports_sources_without_reading_files`

</details>

<details>
<summary>backend/tests/test_service_objectives.py — 16 named declarations; local review source</summary>

- `test_default_disabled_no_data_and_reads_do_not_record_history`
- `test_enabled_no_data_and_insufficient_volume_never_pass`
- `test_recorded_statuses_all_contribute_to_denominator_and_invalid_timing_is_not_fast`
- `test_half_open_window_maturity_cutoff_and_scope_are_exact`
- `test_unrounded_integer_comparison_handles_values_above_javascript_safe_integer`
- `test_exact_target_boundary_and_lower_target_not_rounded_to_met`
- `test_saved_measurements_are_immutable_and_earlier_policy_is_explicit`
- `test_answer_retention_does_not_change_recorded_objectives_or_accounting`
- `test_only_owner_changes_policy_while_members_can_read`
- `test_operating_members_can_save_disabled_measurement`
- `test_readers_cannot_record_measurements`
- `test_csrf_keys_replay_and_own_recovery_do_not_reactivate_or_resample`
- `test_scope_and_revoked_environment_are_enforced`
- `test_duplicate_active_policy_refuses_measurement_without_writing_receipts`
- `test_bounded_history_and_last_disable_slot`
- `test_invalid_policy_inputs_do_not_create_rules`

</details>

<details>
<summary>backend/tests/test_signed_audit.py — 13 named declarations; local review source</summary>

- `test_disabled_by_default_and_invalid_key_does_not_disclose_path`
- `test_signed_metadata_is_verifiable_scoped_bounded_and_omits_detail`
- `test_offline_verifier_rejects_mutation_and_malformed_envelopes`
- `test_trusted_key_and_expected_scope_are_independent_requirements`
- `test_retries_and_recovery_return_original_snapshot_after_rotation_or_disable`
- `test_export_permission_owner_and_environment_boundaries`
- `test_expired_or_scope_modified_evidence_is_not_downloaded`
- `test_rsa_private_key_is_rejected_and_no_private_material_is_returned`
- `test_offline_cli_needs_no_settings_database_or_private_key`
- `test_capacity_preserves_existing_evidence`
- `test_invalid_bounds_and_notes_do_not_create_snapshots`
- `test_mutating_endpoints_require_csrf_and_create_requires_intent_key`
- `test_browser_json_roundtrip_preserves_signature_and_near_equal_times`

</details>

<details>
<summary>backend/tests/test_source_diversity.py — 9 named declarations; local review source</summary>

- `test_diversity_keeps_best_chunk_per_document_without_changing_scores`
- `test_worker_rejects_invalid_requested_document_groups`
- `test_real_child_process_honors_document_grouping`
- `test_api_records_diversity_mode_and_retains_legacy_default_fingerprint`
- `test_parent_refuses_worker_results_that_repeat_a_document`
- `test_acl_filtering_and_history_revocation_apply_to_diverse_searches`
- `test_source_revision_change_during_diverse_ranking_fails_closed`
- `test_public_option_requires_a_boolean_and_cannot_supply_worker_groups`
- `test_mode_does_not_store_query_text_or_internal_grouping`

</details>

<details>
<summary>backend/tests/test_text_intake.py — 8 named declarations; local review source</summary>

- `test_literal_bilingual_source_preserves_markup_links_and_commands`
- `test_text_bounds_and_invalid_inputs_fail_without_partial_output`
- `test_exact_byte_limit_and_line_normalization`
- `test_subprocess_review_publication_provenance_and_reader_isolation`
- `test_malformed_text_is_fixed_failure_without_source_leak_and_can_be_archived`
- `test_capabilities_and_forced_ocr_rejection`
- `test_text_protocol_rejects_inconsistent_metadata`
- `test_text_protocol_rejects_control_characters_even_from_a_forged_worker`

</details>

<details>
<summary>backend/tests/test_xlsx_intake.py — 9 named declarations; local review source</summary>

- `test_stored_values_sparse_positions_shared_rich_strings_and_bilingual_literals`
- `test_unsupported_or_ambiguous_content_rejects_whole_workbook`
- `test_container_xml_and_relationship_rejections_do_not_expose_parser_details`
- `test_archive_expansion_duplicate_members_and_invalid_zip_are_rejected`
- `test_exact_row_column_cell_sheet_limits_and_total_output_bound`
- `test_real_child_extraction_requires_review_and_preserves_acl_provenance_recovery`
- `test_rejected_workbook_has_fixed_failure_no_partial_publication_and_archive_discards_bytes`
- `test_xlsx_capabilities_and_api_format_mode_csrf_role_boundaries`
- `test_xlsx_protocol_rejects_unbounded_or_contradictory_metadata`

</details>

<details>
<summary>frontend/tests/alertNotification.test.ts — 4 named declarations; local review source</summary>

- `delivery policy reviews a server binding without accepting URLs or secrets`
- `explicit send requires a saved current firing check and review reason`
- `notification recovery does not share manual-check or policy keys`
- `a duplicate-sample refusal clears the rejected new intent without sending again`

</details>

<details>
<summary>frontend/tests/answerRetention.test.ts — 3 named declarations; local review source</summary>

- `answer removal requires its own explicit confirmation and current policy`
- `answer removal rejects missing previews and unreviewed reasons`
- `answer and signed-audit retention recoveries remain separately scoped`

</details>

<details>
<summary>frontend/tests/answerReview.test.ts — 2 named declarations; local review source</summary>

- `an unacknowledged answer review retains one recovery intent within its reviewer scope`
- `changed or unavailable answer evidence releases a rejected assessment intent`

</details>

<details>
<summary>frontend/tests/auditRetentionRequest.test.ts — 2 named declarations; local review source</summary>

- `retention confirmation binds the saved policy and accepts no new target list`
- `retention policy, preview and signed snapshot recovery scopes stay separate`

</details>

<details>
<summary>frontend/tests/automaticAlertRouting.test.ts — 4 named declarations; local review source</summary>

- `automatic route review pins both enabled dependency revisions without starting a process`
- `automatic routing cannot enable with missing dependencies or an unreviewed reason`
- `route recovery is separate from delivery and monitor review keys`
- `changed dependencies clear only a definitively rejected route intent`

</details>

<details>
<summary>frontend/tests/billingStatementRequest.test.ts — 3 named declarations; local review source</summary>

- `USD conversion preserves integer micro-units without floating-point amount parsing`
- `statement request snapshots selected rows and omits unchecked optional fields`
- `lost billing replies preserve their own scoped intent without storing statement fields`

</details>

<details>
<summary>frontend/tests/collectionSelection.test.ts — 3 named declarations; local review source</summary>

- `complete collection selection copies the whole set without executing search`
- `partial, mismatched, duplicate and over-capacity collections cannot become query selection`
- `lost collection replies retain a separate scoped queue intent`

</details>

<details>
<summary>frontend/tests/collectorStatus.test.ts — 2 named declarations; local review source</summary>

- `collector authorization is presented as binding status rather than a tested monitoring connection`
- `collector status rejects secrets, paths and unknown endpoint metadata`

</details>

<details>
<summary>frontend/tests/costGroupRequest.test.ts — 4 named declarations; local review source</summary>

- `cost mapping pins route versions and assigns a route to one selected group`
- `invalid groups and unavailable assignments are rejected before submission`
- `group money display preserves integer micro-USD values above floating precision`
- `group recovery is distinct from route limits, other actors and environments`

</details>

<details>
<summary>frontend/tests/documentCopies.test.ts — 3 named declarations; local review source</summary>

- `copy preview accepts the pinned authorized source and empty visible results`
- `copy preview rejects other account, workspace, environment and source versions`
- `copy preview rejects mismatched pages and repeated source records`

</details>

<details>
<summary>frontend/tests/hybridSearchRequest.test.ts — 3 named declarations; local review source</summary>

- `default search preserves the existing request fingerprint fields`
- `neural mode omits LSA controls and cannot supply server model configuration`
- `reviewed source versions are copied into the body used for intent and API`

</details>

<details>
<summary>frontend/tests/identityBindingRequest.test.ts — 3 named declarations; local review source</summary>

- `identity review pins member revision and trusted issuer without activation`
- `identity recovery is workspace wide but separated by actor and operation kind`
- `lost binding response retains recovery key without subject or note`

</details>

<details>
<summary>frontend/tests/indexedComparisonRequest.test.ts — 2 named declarations; local review source</summary>

- `comparison preserves baseline/candidate order and submits only saved IDs`
- `missing or identical review selections cannot request a misleading comparison`

</details>

<details>
<summary>frontend/tests/indexedReviewRequest.test.ts — 4 named declarations; local review source</summary>

- `review intent contains labels and saved search ID without query or model inputs`
- `negative expectations cannot carry hidden positive labels or precision targets`
- `lost review replies preserve their own scoped intent without storing labels`
- `preflight stale evidence permits a new reviewed intent`

</details>

<details>
<summary>frontend/tests/indexedSearchRequest.test.ts — 3 named declarations; local review source</summary>

- `single snapshot keeps the legacy query payload`
- `combined selection is copied, deduplicated and canonical regardless of click order`
- `missing primary or more than eight snapshots cannot submit a partial selection`

</details>

<details>
<summary>frontend/tests/indexJobRequest.test.ts — 2 named declarations; local review source</summary>

- `queued build pins copied source versions and sends no text, model or vectors`
- `lost queue replies retain a separate environment-bound intent`

</details>

<details>
<summary>frontend/tests/inferenceObjectives.test.ts — 4 named declarations; local review source</summary>

- `percentage input converts exactly without floating-point target drift`
- `reviewed objective policy submits bounded integers and no execution instruction`
- `objective input rejects fractional bounds and unreviewed reasons`
- `objective policy and measurement recoveries remain separate and scoped`

</details>

<details>
<summary>frontend/tests/metricsExport.test.ts — 3 named declarations; local review source</summary>

- `metrics preview checksum binds downloaded bytes to the selected context`
- `metrics download rejects invalid format, size and timestamps`
- `a recomputed checksum cannot hide wrong environment labels or unexpected series`

</details>

<details>
<summary>frontend/tests/modelSpendingRequest.test.ts — 3 named declarations; local review source</summary>

- `reviewed policy pins model versions and omits deliberately unassigned caps`
- `zero is an explicit cap and large aggregate displays retain every micro-unit`
- `spending policy recovery namespace never overlaps another actor/environment or billing review`

</details>

<details>
<summary>frontend/tests/modelUncertaintyRequest.test.ts — 3 named declarations; local review source</summary>

- `route failure request pins current model versions and blank removes the guard`
- `invalid limits and unavailable routes cannot enter a reviewed request`
- `route failure recovery is separate from spend policy, actor and environment`

</details>

<details>
<summary>frontend/tests/notificationReview.test.ts — 4 named declarations; local review source</summary>

- `owner report pins the reviewed receipt and review version without altering transport status`
- `investigation cannot claim independent verification or omit a reviewed snapshot`
- `investigation recovery is separate from delivery intents and environments`
- `a changed transport receipt clears a definitively rejected investigation intent`

</details>

<details>
<summary>frontend/tests/operationalAlertRequest.test.ts — 3 named declarations; local review source</summary>

- `fixed alert rules preserve version and copy reviewed inputs`
- `reject unknown, duplicate, fractional and out-of-range alert thresholds`
- `policy and sample recovery keys are separate across users and environments`

</details>

<details>
<summary>frontend/tests/operationalMonitor.test.ts — 4 named declarations; local review source</summary>

- `monitor review pins both current revisions and does not request process startup`
- `monitor input rejects invalid schedule, revision and review reason`
- `monitor recovery is separate from manual samples, account and environment`
- `a changed alert-policy rejection clears only the rejected monitor intent`

</details>

<details>
<summary>frontend/tests/planProposal.test.ts — 2 named declarations; local review source</summary>

- `an interrupted proposal queue keeps its original key for read-only run recovery`
- `a rejected stale proposal releases its key so a new preview can be reviewed`

</details>

<details>
<summary>frontend/tests/policyPromotion.test.ts — 2 named declarations; local review source</summary>

- `uncertain policy promotion preserves its original intent and rejects changed targets`
- `rejected stale, busy or cancelled policy promotions release their intent for a new review`

</details>

<details>
<summary>frontend/tests/rerankRequest.test.ts — 3 named declarations; local review source</summary>

- `reranking submits only saved search identity and the explicit repeated query`
- `lost reranking replies retain a separate key without storing private query text`
- `definitive preflight query mismatch permits a corrected explicit intent`

</details>

<details>
<summary>frontend/tests/runEvidence.test.ts — 4 named declarations; local review source</summary>

- `run report retains unknown effect and verifies checksum`
- `run evidence rejects tampering and stale account or environment`
- `signed claims, unbounded steps and false verification claims are rejected`
- `condition report validates the fixed route and boolean outcome`

</details>

<details>
<summary>frontend/tests/runListRequests.test.ts — 3 named declarations; local review source</summary>

- `slow response survives repeated poll ticks and can populate the list`
- `changing view rejects an old response without releasing a newer request`
- `explicit refresh replaces pending work and errors can release the next poll`

</details>

<details>
<summary>frontend/tests/runSchedule.test.ts — 2 named declarations; local review source</summary>

- `immediate runs retain their exact request and scheduled local time becomes an absolute timestamp`
- `invalid dates, past and out-of-window starts are rejected`

</details>

<details>
<summary>frontend/tests/signedAuditIntent.test.ts — 2 named declarations; local review source</summary>

- `uncertain signed snapshot retains one recovery key without storing the note`
- `confirmed key rotation clears an uncommitted intent for a fresh review`

</details>

<details>
<summary>frontend/tests/supplierCondition.test.ts — 2 named declarations; local review source</summary>

- `condition pins source and allowlist while preserving review and purchase steps`
- `invalid, duplicate, empty and oversized allowlists are rejected`

</details>

<details>
<summary>frontend/tests/xlsxIntake.test.ts — 2 named declarations; local review source</summary>

- `XLSX is admitted only through bounded queued extraction`
- `XLSX selection rejects paths, macro formats and oversized source bytes`

</details>

### Changed shared local files

For these paths the local declaration names are listed separately to avoid silently mixing revisions.

<details>
<summary>backend/tests/test_durable.py — 16 named declarations; local review source</summary>

- `test_durable_procurement_waits_for_two_independent_gates_and_finishes`
- `test_run_idempotency_pins_payload_and_requires_csrf_role_tenant`
- `test_pause_resume_and_cancel_do_not_dispatch_new_steps`
- `test_expired_worker_claim_recovers_persisted_cursor_without_duplicate_action`
- `test_unknown_purchase_is_not_retried_and_can_finish_after_reconciliation`
- `test_cancel_queued_action_cancels_pending_approval_without_effect`
- `test_agent_revocation_blocks_the_next_unsubmitted_step`
- `test_expired_independent_review_cannot_be_reactivated`
- `test_schema_five_upgrade_preserves_users_and_existing_assets`
- `test_recovery_is_author_scoped_csrf_protected_and_never_dispatches`
- `test_cancel_unknown_preserves_effect_until_reconciliation`
- `test_cancel_pending_purchase_revokes_the_pending_business_approval`
- `test_waiting_action_polls_do_not_change_the_review_version`
- `test_independent_checkpoint_rejects_self_review_even_if_role_has_approval_permission`
- `test_tampered_definition_never_dispatches_a_business_action`
- `test_concurrent_flow_workers_do_not_create_duplicate_governed_intents`

</details>

<details>
<summary>backend/tests/test_environment_asset_copy.py — 11 named declarations; local review source</summary>

- `test_copy_creates_only_a_new_target_draft_and_origin_revision`
- `test_replay_recovery_and_cancel_completed_copy_return_one_immutable_outcome`
- `test_cancellation_tombstone_fences_delayed_submission_and_recovery`
- `test_competing_copy_and_cancel_have_one_terminal_receipt`
- `test_competing_identical_copies_do_not_duplicate_target_drafts`
- `test_source_and_target_versions_and_review_are_rechecked`
- `test_target_must_be_active_assigned_and_in_the_same_workspace`
- `test_copy_and_receipts_require_owner_csrf_local_mode_and_actor_source_scope`
- `test_copy_is_atomic_if_revision_storage_fails`
- `test_reverse_copy_and_same_key_in_a_different_source_are_isolated`
- `test_copy_capacity_is_bounded_without_creating_a_partial_draft`

</details>

<details>
<summary>backend/tests/test_environments.py — 12 named declarations; local review source</summary>

- `test_default_environment_preserves_current_runtime_and_members`
- `test_registered_environment_cannot_activate_or_switch_runtime`
- `test_inventory_is_owner_only_and_writes_require_csrf`
- `test_owner_write_without_csrf_is_rejected`
- `test_inventory_and_assignments_are_tenant_scoped`
- `test_archive_restore_versions_default_protection_and_audit`
- `test_cannot_archive_an_environment_with_existing_business_data`
- `test_invalid_environment_records_are_rejected`
- `test_newly_provisioned_member_receives_only_staging_assignment`
- `test_database_rejects_cross_organization_assignment`
- `test_environment_capacity_is_bounded_per_workspace`
- `test_schema_eight_upgrade_preserves_accounts_sessions_and_existing_contexts`

</details>

<details>
<summary>backend/tests/test_request_key_migration.py — 6 named declarations; local review source</summary>

- `test_populated_upgrade_preserves_all_records_receipts_sessions_and_budget`
- `test_each_runtime_namespace_allows_other_environment_but_rejects_same_context_duplicates`
- `test_mid_upgrade_failure_rolls_back_tables_constraints_and_version`
- `test_sqlite_rebuild_preserves_operator_index_trigger_and_does_not_replay_them`
- `test_custom_sqlite_layout_is_rejected_without_changing_existing_data`
- `test_custom_old_unique_index_cannot_leave_a_partially_upgraded_namespace`

</details>

<details>
<summary>frontend/tests/environmentAssetCopy.test.ts — 8 named declarations; local review source</summary>

- `route copying pins the source and target without sending configuration or credentials`
- `route receipts must confirm required resets before acknowledgement`
- `workflow review requires every referenced step exactly once and pins target versions`
- `standalone copy payloads preserve their original protocol and workflow outcomes are accepted`
- `uncertain workflow copying cannot silently replace a reviewed target mapping`
- `copy review pins source and target versions and requires a new draft name`
- `copy and cancellation outcomes must match the original source and safe result contract`
- `uncertain copies retain one key until recovery or server-fenced cancellation is acknowledged`

</details>

<details>
<summary>frontend/tests/liveRequests.test.ts — 13 named declarations; local review source</summary>

- `procurement requests preserve the independent gate and governed payload boundaries`
- `real document intake rejects PDF, path names and oversized files`
- `uncertain and terminal runs expose no blind retry`
- `reload recovery retains only a scoped key and fingerprint and reuses that key`
- `a changed uncertain intent is blocked and definite input rejection clears it`
- `document updates and retrieval checks have isolated recovery scopes`
- `a stale revision rejection clears only the rejected update intent`
- `customer supplier references are bounded and never become URL paths`
- `queued file intake accepts only bounded plain supported files`
- `queued intake recovery is isolated by request kind, organization and author`
- `reviewed text intake accepts plain TXT and Markdown names without changing direct text limits`
- `Search and member recovery stay scoped; definitive pre-admission conflicts allow revised intent`
- `stored-index preflight conflicts retire only their own recovery key`

</details>
