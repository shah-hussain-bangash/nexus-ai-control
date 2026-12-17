# Governed procurement candidate — 10 December 2026

> Publication update: [GitHub review record](GITHUB_PUBLICATION_2026_12_10.md). PR120 and security PR2 are published; earlier local-only statements retain their historical preparation scope. No merge or deployment.

> Latest local UI and combined package: [Procurement form readability](PROCUREMENT_FORM_READABILITY.md), source 41d8cc0 with 23 browser passes. This report retains its original source/result scope.

[Later UI follow-up](CONSOLE_DIALOG_HEADER.md) at `bdfd66c` resolves the scrolled-header overlap recorded below. It passed 219 frontend checks/build and 17 browser scenarios. This dated record and receipt retain their original 1b8ea07 source scope; independent accessibility/image/security/external acceptance remains open.

**Tested candidate `1b8ea07dda765fe624620be0d5f3fc0a37369643`, tree `1aad2bf16df795de9f98509241ca9f14d565f5a3`, schema 12, console 0.16.2. Adoption HOLD.** This isolated local branch integrates the hardening/procurement stack and PR119's dispatch-reviewer fix while preserving the earlier local history, supervision and UI work. The fresh observed main is `1497dbc58aa9e571400b753679ba149e14e9ec54`. [Exact receipt](evidence/procurement-candidate-2026-12-10/receipt.json) binds 635 tracked non-documentation paths, actual results, sanitized captures and retained unsuccessful attempts. A later evidence-only commit does not claim another application run; its patch/tree are in the external review manifest.

## Release compatibility and disposition

| PR | Fresh observation | Candidate treatment / recommended disposition |
| --- | --- | --- |
| [115](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/115) | Open, head c0dd930, based on main 1497dbc; 10-job run 47309028693 succeeded | Required execution fencing, deterministic receiver cleanup and operational/image evidence are inherited. Keep its review until the combined change is accepted; do not discard its fixes. |
| [116](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/116) | Draft, head 4e42cad, based on 115; 11-job run 47766528240 succeeded | Required PyJWT/XML fixes and experimental image boundary are inherited. The experimental recipe remains HOLD, not adopted as default. |
| [118](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/118) | Draft, head 624c410, based on 116; 11-job [run 47774681432](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47774681432) succeeded | Procurement/portfolio base inherited and superseded locally by this broader candidate. Its pending-CI paragraph is stale; a corrected body is prepared locally, not posted. |
| [119](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/119) | Draft, head d721c21, separately based on main; 10-job run 48000984778 succeeded | Exact two worker guard lines and original test are ported without conflict. Its standalone base omits116's hardening. Once a combined PR is accepted, recommend marking119 superseded rather than applying it again. |

Git ancestry confirms 115/116/118 are included. Direct Git network fetch failed; live GitHub connector metadata/patch/files supplied 119. Its original test is canonically identical and both guard lines match the source; this is an attributed port, not a claim that the original 119 commit was fetched/merged. Additional receiver-backed cases prove reviewer inactivity, permission loss, membership loss, missing reviewer and self-review produce no receiver purchase or HTTP dispatch and record `execution.blocked`.

The local candidate can be proposed against the fresh observed main as one coherent review. Do not merge the stack and then blindly replay its combined patch. Keep existing PRs open until reviewers choose a disposition; none was rebased, closed, edited or merged here. PR118's CI checkout was test merge 1935cc4c96b16114d6fc264a7c1752558860744e with tree be3d21310e5e4f5ceac9f9eede16bac04881c849, identical to 624c410's tree. The fetched Python3.12 job reports 2,624 passes/ 21 skips. That success and its image gates belong to that older tree, not this candidate. Current candidate hosted CI is pending.

## Current observed checks

| Scope | Observed result |
| --- | --- |
| Full local backend | 2,722 passed /31 skipped / 0 failures/errors, 1328.531s; exact source above |
| Business-critical subset | 206 passed / 2 skipped / 0 failed; overlaps full run and is not added to it |
| Frontend | 219 passed / 0 failed/skipped, serialized file execution; TypeScript and production build passed with bounded V8 pool/heap |
| Browser | 13 passed / 0 failures/errors/skips, 76.875s; production-built UI, disposable API/receiver and owned OS workers |
| Native supervision |2 Ctrl+C modes passed in the final full run; direct-worker identity and ownership checks retain their strict assertions |
| Actual local model | 4 sequential generated answers; 25 narrow control checks passed; independent quality acceptance false |
| Mock answer harness | 25 control checks passed; canned transport results are separate from actual model output |
| Backup / encrypted recovery | 34 backup and 39 isolated recovery checks passed; no operator data or deployment cutover |
| Bounded workload | 32 actions / 4 workers / 0 recorded action errors; below-approval-threshold synthetic workload |
| Current image |Not built/scanned; no current image digest, no risk acceptance |

The original earlier Windows shutdown failure remains historical and its cause is unconfirmed. Current native passes neither erase it nor establish universal shutdown reliability; representative platform acceptance stays open. The [earlier handoff](LOCAL_REVIEW_HANDOFF.md) and [7 December integrated retest](INTEGRATED_RETEST_2026_12_07.md) retain that separate investigation.

The full report retains each skip name/reason. PostgreSQL, OPA/Keycloak/OCR/platform or other unavailable acceptance are not promoted by unrelated passes. Python 3.14.8, SQLite 3.50.4, Node v24.21.0; all 10 installed direct backend distributions match `backend/requirements.txt`, including PyJWT 2.15.0. Runtime dependency and recipe hashes are in the snapshot. The default Dockerfile pins Python 3.12.16; local test Python is a distinct scope. A fresh offline npm install failed cache permissions, so existing dependencies were reused. Installed frontend package-version metadata matches 71 lockfile entries; 50 absent entries are optional. This does not prove file integrity/publisher authenticity or a clean installation; fresh dependency installation remains for CI.

### Unsuccessful attempts retained

Disk exhaustion interrupted the initial full attempt with partial failures/errors and no valid final total. A later full attempt returned a 392-case partial XML with 1 assertion failure (isolated Arabic worker),1 internal MemoryError and 7 skips, exit 3. Concurrent frontend execution exited 134 with V8 memory failures; the first focus build also failed memory allocation. The initial strengthened keyboard attempt failed to start a thread before its intended assertion. These are retained separately, not overwritten or counted as passes. The exact Arabic test and all final checks subsequently passed under the documented resource bounds. The cause of every individual earlier outcome is not independently established. One empty-output full retry was stopped and establishes no result. Final resource limits change scheduling/thread allocation only; assertions/deadlines/gates were preserved. [Unavailable-access observations](evidence/procurement-candidate-2026-12-10/unavailable-access.json) separately record direct Git, Docker, npm-cache, CIM and artifact-byte limits; unavailable access was not silently promoted to verification.

## Procurement and recovery evidence

| Required behavior | Current evidence and boundary |
| --- | --- |
| Authenticated requester and authorized documents | `test_flagship_purchase_authorized_evidence_review_and_reopened_reconciliation`: real local login/session/CSRF; operate-only requester; allowed retrieval, denied auditor/foreign/environment access |
| Policy, exact independent approval and queue | Same journey plus control-plane cases: immutable fingerprint, policy version, independent reviewer, expiry and permissions; no receiver call before approval |
| Reviewer eligibility at persisted dispatch cutoff | Original 119 tests plus nine receiver-backed revalidation variants in `test_flagship_purchase_workflow.py`; revoke membership/permission/activity before dispatch and assert zero purchases/calls plus block audit |
| Receiver acknowledgement and audit | Reference gateway stores its actual operation/purchase rows; matching result/receipt and original action identity are checked along with correlated audit events |
| Committed purchase and lost response | Reference adapter commits one effect, loses the response, stays unknown, reopens components and reconciles by authoritative original-operation lookup; no automatic second write |
| Duplicate/conflicting key | Receiver replay returns the same receipt for identical arguments; changed arguments conflict; actual operation/purchase counts remain one |
| Competing/stale workers | Conditional claims and completion fences preserve reconciliation and ignore stale late results; actual stored effect/audit counts asserted |
| Rejection, expiry, changed payload/policy/grant | Existing control-plane and receiver-backed tests block dispatch; expired approval is not renewed implicitly |
| Cancellation | Durable procurement cases cancel queued/pending actions and approval without a new effect; cancellation of an unknown effect preserves uncertainty until reconciliation, not rollback |
| Worker restart | Three browser outcomes stop the owned worker before submission and restart a different OS PID after approval; verified, failed-before-commit and unknown→reconciled paths checked |

The flagship API journey uses HTTPBusiness with a deliberate in-process reference transport. Full-suite loopback TLS protocol checks are separate; the browser uses the built-in synthetic connector. None is a customer sandbox. The reviewer check establishes the documented transactional cutoff. Later revocation cannot undo an already sent effect; deployed PostgreSQL/concurrency acceptance remains separate. The reference gateway's deduplication contract and observed one-effect recovery do not establish universal exactly-once execution. See the [workflow contract](FLAGSHIP_PURCHASE_WORKFLOW.md) and [incident runbook](operations/governed-execution-incident-runbook.md).

![Independent approval](evidence/procurement-candidate-2026-12-10/approvals-normal.png)

![Uncertain effect retained](evidence/procurement-candidate-2026-12-10/candidate-unknown-timeline.png)

![Reconciled original action](evidence/procurement-candidate-2026-12-10/candidate-reconciled-timeline.png)

The paired uncertain/reconciled timeline captures come from one focused rerun of the already counted timeout scenario, with unchanged source/assertions and scrolling to show the relevant event. That is not a fourteenth unique browser scenario. Independent approval is shown from its separate normal-success fixture.

## Usability and operations

The built console's requester/reviewer/operator paths cover the three outcomes, identity-preserving history and recovery. Keyboard checks verify skip navigation, dialog names/autofocus, Shift+Tab, Escape/focus return and mobile review navigation. Navigation now focuses content rather than leaving focus in the closed drawer. The final capture waits until that drawer is outside the viewport. Existing review-heading/explanation contrast assertions meet 4.5:1, and 390px checks assert no horizontal overflow. Accessible role/name checks are not an actual assistive-technology run: real screen-reader, broader contrast/zoom, representative devices and Arabic/RTL review remain pending.

![390px keyboard review entry after drawer closure](evidence/procurement-candidate-2026-12-10/candidate-keyboard-mobile.png)

The scrolled action-dialog capture also exposes a remaining visual issue: the sticky heading overlaps some scrolled request metadata. The outcome timeline remains readable, but header layering needs correction and a follow-up check before broad accessibility acceptance. The passing browser assertions do not establish that every rendered state is visually correct.

The clean tracked candidate is isolated from the primary workspace. Local dependency reuse is disclosed above; temporary Git object sharing does not grant a fresh-install claim. The final 32-action/ 4-worker exercise ran after other heavy checks, with elapsed 3.088s, end-to-end p95 2252.36ms, submission p95 800.302ms, throughput 10.361actions/s and 0 recorded action errors. These are one bounded in-process SQLite run, excluding seed/auth/fault probes; no HTTP network latency, approval turnaround, representative load/soak or capacity claim. Fault probes retain actual effects through uncertainty and stale claims; the report records receiver counts and claim distribution.

Backup 34 and encrypted recovery 39 checks preserve source records/sessions and reopen a separate recovered API with authorization checks and the synthetic receiver receipt. This is not primary restore, PostgreSQL restore, cutover or measured production RPO/RTO. Browser OS worker replacement and native shutdown are distinct restart scopes. See [AI evaluation](BOUNDED_AI_EVALUATION_2026_12_10.md) and [image reconciliation](acceptance/IMAGE_RECONCILIATION_2026_12_10.md) for their separate boundaries.

## Reproduction and release decision

From an isolated checkout of the recorded candidate: install pinned backend/browser requirements in a dedicated environment and frontend dependencies from its lockfile when approved cache/network access is available. In frontend run `node --experimental-strip-types --test --test-concurrency=1 'tests/*.test.ts'`; run TypeScript/build normally, or use the bounded V8 options recorded in the logs. In backend set numerical-library thread limits to 1, then `python -m pytest tests -q -o tmp_path_retention_policy=failed --junitxml=backend.xml`. Set `NEXUS_TEST_CHROMIUM` to trusted installed Chrome and run `python -m pytest browser_tests -q -o tmp_path_retention_policy=failed --junitxml=browser.xml` for all 13 browser scenarios. Commands, original failed attempts and helper source hashes are retained in the receipt. Use synthetic disposable state; never copy an operator environment/database.

Retained measurement/capture helpers preserve their original invocation layout: `<root>/work/release-20261210/` alongside `<root>/outputs/nexus-procurement-candidate/`. They are historical evidence rather than installed portable entry points; copying them out of that layout requires adapting their repository/output paths and recording the resulting new helper hash. Ordinary application checks use the portable repository commands above.

| Gate | Current state | Next dependency |
| --- | --- | --- |
| Integrated local functionality | Results above, tied to candidate 1b8ea07 | Review code/evidence; rerun exact proposed merge tree in hosted CI |
| Final image/digest/dependency/native evidence | **Blocked / HOLD**, Docker engine denied | Authorized Docker-capable runner; rebuild both intended/default scope and experimental scope separately; preserve new digest/SBOM/feed/scan; no severity suppression |
| Vendor and independent security review | Existing findings/native build inputs remain open | Supported vendor fixes/applicability and qualified provenance/security assessment; no invented risk owner/waiver |
| AI acceptance | Frozen developer fixtures and actual local calls only | Qualified English/Arabic labels, entailment/citation/refusal assessment and representative corpus; no quality acceptance |
| Accessibility | Bounded keyboard/roles/contrast/narrow checks only; scrolled dialog-header overlap remains | Correct and recheck header layering; actual screen reader, bilingual/RTL, zoom/device review |
| Customer/identity/operations/production | Pending and separate | Approved sandbox/tenant, real IdP, managed-secret/egress, cloud/load/recovery owners and authorization |
| Prior platform restriction | Earlier unnamed “This content can’t be shown” checks pending/unverified | No broader-access retry or inferred clearance; cannot name commands absent from handover |

No source merge, push, external PR/body edit/closure, paid resource, deployment or primary schema upgrade. Existing credentials, databases, settings and services remain untouched. Testing is still archived; its update and NEXUS security evidence are prepared locally against fresh remote heads. Cloud/MLOps and System Design drafts stay local and unchanged. The next decision is whether to authorize publishing the prepared candidate/draft PR and running exact-tree image/CI checks on an approved runner; this is not a merge or deployment approval.
