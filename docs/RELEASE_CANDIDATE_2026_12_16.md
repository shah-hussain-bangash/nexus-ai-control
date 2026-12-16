# NEXUS procurement candidate — reviewer entry point

Assessed product **803f7fdd43eeca3b5c345f15d3b7f9fc6a8750be**, full tree **7fc5472b7020d93692a9b6ffcaddd23055f27f83**, schema **12** / console **0.16.2**. [Case study](case-study/NEXUS_AI_CONTROL_CASE_STUDY.md) · [Core acceptance](acceptance/DISPATCH_CUTOFF_2026_12_16.md) · [Pinned evidence inventory and offline command](https://github.com/shah-hussain-bangash/ai-security-governance/blob/107b11e2009350eed0a0218ca1614b1931a583e5/projects/nexus-ai-control/evidence/review-entrypoints-803f7fd-2026-12-16/README.md).

The candidate implements one authenticated purchase path: requester → policy → independent exact-request approval → durable queue → current-authority dispatch → receiver acknowledgement → audit. An uncertain remote effect stays unknown until authorized original-operation lookup verifies its receipt. The production-built UI adds independent workflow review around the purchase component. AI answers document-backed questions under retrieval authority; it does not approve purchases or automatically bind citations into purchase fingerprints. The 216-function catalogue is design scope.

## What changed and why

A real PostgreSQL test reproduced reviewer revocation committing after eligibility validation but before dispatch commit. The worker now shares authenticated workspace write admission through that commit. Three fixed PostgreSQL cases and 25 focused SQLite cases pass; the old 6a9e50b baseline remains 1 pass/1 failure. Revocation before claim blocks; revocation arriving while dispatch holds admission waits; post-cutoff revocation cannot undo an authorized invocation. External execution remains outside the SQL transaction. Same-workspace contention is a trade-off without a measured representative SLO.

## Verified business and recovery evidence

| Bounded record | Observed result | Scope and retained failures |
| --- | --- | --- |
| [Core keyboard workflow](acceptance/DISPATCH_CUTOFF_2026_12_16.md) |14 production-built requester/reviewer/operator cases pass; eight inspected source/asset-bound screenshots |Initial 8 passes/1 unclassified HTTP 409 failure, then 8 passes/1 private-parser error; each leaves 5 unexecuted, not skipped. No retrospective cause assigned |
| [Stale cancellation](acceptance/STALE_CANCELLATION_2026_12_16.md) |4 controlled 409→explicit refresh/review→200 cancellations, zero purchase effects |Deliberate stale GET delivery, two sessions of same owner, different workflow reviewer; initial 2 passes/1 private capture-target failure/1 unexecuted retained |
| [TLS and core recovery](acceptance/DISPATCH_CUTOFF_2026_12_16.md) |8 passes:two real loopback HTTPS protocols plus six separate stale-worker cases |Actual stored effects/receipts/audit, duplicate/conflicting keys; deliberate contract duplicates are not the governed recovery algorithm |
| [Recorded unknown across graceful restart](acceptance/UNKNOWN_OUTCOME_RESTART_2026_12_16.md) |1 pass; two owned launcher lifetimes preserve unknown state, one stored purchase/attempt and original approval/audit |Built-in business store/stub UI; graceful stop only after unknown is persisted |
| [Worker loss after receiver commit](acceptance/INFLIGHT_WORKER_CRASH_2026_12_16.md) |1 pass; abrupt exact-owned-worker termination, natural 60s lease recovery, actual HTTPS POST 1/GET 1 and one stored purchase/claim |One controlled same-host interleaving, explicit response-hold/resolver fixture; not power loss, multi-host/customer or universal exactly-once |
| [Local operations](acceptance/DISPATCH_CUTOFF_2026_12_16.md) |Encrypted recovery 3, same-state restart 2, approved burst 2 and fresh setup 8 command stages pass |Separate disposable/quiesced/in-process/stub scopes; measured timings are descriptive, not SLO/RTO/capacity proof |
| [Document-backed AI](https://github.com/shah-hussain-bangash/ai-security-governance/tree/6d0df6e60827744903ace32fc29061a9611332ce/projects/nexus-ai-control/evidence/dispatch-cutoff-803f7fd-2026-12-16/ai/measurement-summary.json) |6 actual local-model calls/36 pipeline controls; separate 6 canned dispatches/35 controls |Authorized retrieval/source metadata/application abstention; independent semantic grounding, citation/refusal/language judgments unmeasured |

These suites and preparations overlap. Counts are not unique accepted workflows and are not added into a global score. One existing installed TestClient deprecation warning remains in relevant pytest runs; the frontend build retains its chunk-size warning. Full warning/failure/skip details remain in the original reports. The earlier blank-panel interpretation stays withdrawn; no rendering fix is claimed.

## Exact hosted source and image records

[CI 49728489635](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/49728489635) has 11 successful jobs. Original actual checkout **9f963e40af9b5c375b3550926fd6589077c4ce39** has the assessed full tree. Eleven retained source guards agree; seven archive hashes were verified at original collection. The new read-only API status recheck again found success; this consolidation does not rerun jobs, redownload archives or restore image layers. Duplicate push 49728479403 remains cancelled/excluded. Frontend Node 22/24 each 219 passed, zero failed/skipped/cancelled/todo.

| Original JUnit | Passed | Failed | Errors | Skipped |
| --- | ---: | ---: | ---: | ---: |
| backend-tests-3.14/test-results.xml | 2768 | 0 | 0 | 22 |
| postgresql-tests/postgresql-ci-results.xml | 2749 | 0 | 0 | 17 |
| postgresql-tests/postgresql-recovery-ci-results.xml | 24 | 0 | 0 | 0 |
| browser-tests/browser-results.xml | 86 | 0 | 0 | 0 |
| backend-tests-3.12/test-results.xml | 2768 | 0 | 0 | 22 |
| windows-local-tests/windows-local-results.xml | 22 | 0 | 0 | 1 |

| Image path | Recorded build receipt | Findings | Adoption |
| --- | --- | --- | --- |
| Default |`sha256:38820e08a4a53c27c30e26657e80971f1398eb680a92a0b893d9686018e86416` |58 High/68 Medium/14 Low/55 Negligible/2 Unknown |HOLD |
| Experimental |`sha256:9836ef689d3395a588cf2b41868645452d921218aeee74b2c53c256d803c10ac` |184 Medium/6 Low |HOLD |

[Full image/source/scanner identities](https://github.com/shah-hussain-bangash/ai-security-governance/tree/6d0df6e60827744903ace32fc29061a9611332ce/projects/nexus-ai-control/evidence/dispatch-cutoff-803f7fd-2026-12-16/ci-completion.json) retain distinct build receipt, SBOM config imageID and manifest digest, scan/SBOM hashes, linux/amd64, Syft 1.57.2, Grype 0.122.1 and DB v6.1.10 built 15 December 2026 at 06:25:18Z. Scans executed 16 December at 05:43Z for 803f7fd; later documentation heads do not create a new image assessment. Mutable package repositories and provenance labels require fresh receipts/scans for a new build; source identity is not proof of identical future image bytes.

All findings stay OPEN. Nineteen vendor pages join 58 High + 2 Unknown, with 60 exact strings vulnerable and zero selected Trixie fixed rows. Source-version/mapping/native/compiler/header and applicability limits remain qualified-review gates; smaller experimental counts are not accepted remediation. No suppression, waiver, VEX or risk acceptance. Last named-image lookup found neither image's selected identities in the active local Docker context; APT/local exact-image checks remain unperformed. Those are dated recorded observations, not a new Docker/vendor probe or global image-absence claim.

## One offline review check

[The verifier](https://github.com/shah-hussain-bangash/ai-security-governance/blob/107b11e2009350eed0a0218ca1614b1931a583e5/projects/nexus-ai-control/evidence/review-entrypoints-803f7fd-2026-12-16/verify.py) uses Python/Git only. From a fresh, full-history security checkout containing the review bundle, point it at a fresh candidate checkout:

```powershell
python projects/nexus-ai-control/evidence/review-entrypoints-803f7fd-2026-12-16/verify.py --security . --application ../nexus-ai-control
```

It checks 213 payload-file hashes across four pinned source 803f7fd packets and four original manifest hashes, plus the bundle's own hashes. It checks source/root build inputs, schema/release constants, stack ancestors and original PR #119 test port, retained CI/image bindings, pending AI-label metadata and eight selected application screenshot hashes. It makes no network, app/database/receiver/model calls or installs/writes. Its remote snapshot is dated preassembly evidence, not live verification. This unsigned consistency check is not 213 tests, independent review or production acceptance. The older 213-file/ten-packet 6a9e50b inventory is a different historical selection and is not reused as current proof.

## PR compatibility and decision

PR #115 (`c0dd930`) → #116 (`4e42cad`) → #118 (`624c410`) ancestry is preserved in 803f7fd. PR #119 (`d721c21`) was separately based on main; its original canonical regression is preserved, without claiming that commit is an ancestor. [Earlier detailed stack analysis](RELEASE_REVIEW_HANDOFF_2026_12_15.md) retains changed-path/text-compatibility scope; semantic confidence comes from current source's own regressions, not path intersections alone. PR #118 already records historical 11-job success at 624c410/run 47774681432; those results belong to that tree, not 803f7fd.

Next decision: maintainer preservation/scope review of [draft app PR #120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120) with [security PR #2](https://github.com/shah-hussain-bangash/ai-security-governance/pull/2), then conditional supersession of PRs #115/#116/#118/#119. None merged/closed/retargeted; no reviewer was assigned. Preassembly metadata confirms unchanged main branches and archived testing. No release/adoption approval follows from this documentation consolidation.

## Open gates

| Gate | Current state | Evidence or access still required |
| --- | --- | --- |
| Maintainer candidate review |Draft/unmerged |Preservation/scope review and conditional older-PR disposition |
| Default/experimental images |HOLD/HOLD; all findings OPEN |Supported remediation, qualified applicability/native provenance, exact-image handoff and any new-build evidence |
| Independent English–Arabic review |Pending by user decision |Qualified reference/answer judgments; no invented labels or scores |
| Human accessibility |Pending |Human keyboard, spoken screen-reader, complete contrast/accessibility acceptance beyond automated prerequisites |
| Representative operations |Pending |Operating objectives, contention/capacity, key custody/off-host recovery and representative failure drills |
| Customer and production |Pending |Authorized sandbox, real identity provider, managed secrets, egress/cloud and customer/production acceptance |

Primary workspace/schema/state/settings/credentials/services remain preserved. No merge, primary upgrade, paid resource or deployment. Testing stays archived with its NEXUS-only proposal in app docs; Cloud/MLOps and System Design drafts remain local. Synthetic local/hosted evidence is not production acceptance. [Pre-consolidation handoff](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/d1c74bc22c27c1e1190585ef4f8a22d643fd8be8/docs/RELEASE_CANDIDATE_2026_12_16.md) preserves the earlier publication layout and observations.
