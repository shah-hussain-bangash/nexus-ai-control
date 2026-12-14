# NEXUS AI Control: governed procurement case study

Shah Hussain Bangash · [Draft PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120)

The engineering problem is preserving decision authority while executing a purchase and recovering an uncertain remote effect. The candidate demonstrates a typed synthetic USD 12,500 purchase through authenticated requester, policy, independent approval, queued execution, acknowledgement and audit. Model output neither approves purchases nor automatically enters an approval fingerprint.

Assessed product source **e15a012bf47a52e615ccb10ca7828acea7be7f2e**, schema 12 / console 0.16.2. [Fresh 11-job CI](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/49219699893) · [Source, image, report and acceptance evidence](../RELEASE_EVIDENCE_MAP_2026_12_14_RUNTIME_CLOSE.md). Documentation commits are not newly tested images. [Concise review status and unresolved gates](../RELEASE_REVIEW_STATUS_2026_12_14.md).

## Decisions that define the system

The default workflow has five checkpoints: input validation, supplier lookup, independent workflow review, governed purchase and output. The exact purchase separately requires business approval. Dispatch rechecks current requester/reviewer authority, fingerprint, policy, scoped permission/tool version, destination and expiry. Revocation after dispatch cannot undo an already-sent effect.

FastAPI records intent in a durable SQL outbox and audit; a separate worker claims work and fences stale completion. This keeps local operation inspectable without a broker. SQLite is the bounded default; PostgreSQL, OPA and the fixed HTTPS Business v1 adapter have separately tested scopes. SQL durability does not provide arbitrary external exactly-once execution. A lost/ambiguous response remains uncertain until authoritative original-operation lookup and strict receipt/effect verification establish its outcome.

React/TypeScript presents requester, reviewer and operator state. A document-backed workflow filters authorized sources and preserves citation/provider/API traces. It supports the requester but does not give model text approval authority. Backend controls and useful UI states are necessary; neither grants customer or production acceptance.

## Current observed results

All 11 hosted jobs pass on the exact assessed tree. The browser report has 82 passed / 0 failed / 0 skipped, including two close-icon regressions. Exact Python/PostgreSQL/Windows counts/skips and raw reports remain linked above; overlapping suites are not summed into unique business operations.

Sixteen local production-built cases pass with no failures/errors/skips: four 320/1440 light/dark completions, six narrow rejection/cancellation routes, four native agent-selection controls and two light close-icon measurements. Requester/reviewer sessions use keyboard sign-in/navigation/form/decision input, natural OS workers and read-only SQL assertions. Completed routes verify the exact synthetic payload, five completed checkpoints, one supplier and one purchase result, one purchase attempt, two stored MockBusiness calls and audit. Stopped routes preserve the supplier result without a purchase attempt/result. MockBusiness is not an independent external receiver; cancellation before dispatch is not undo of uncertain effects.

The earlier native-default bug silently replaced a deliberate Home/empty choice; the one-time default fix remains and four current regressions pass. The new close-icon issue measured 1.27:1 against the light dialog. Scoped foreground/hover colours now measure 10.86:1 initial/focused and 9.72:1 hover at 320/1440. Four preparation-assumption failures, two baseline contrast failures and two foreground-only hover failures are preserved. This is icon-stroke/background measurement, not focus-ring or dark-gradient/full accessibility acceptance.

![Current synthetic procurement completion](../evidence/runtime-close-e15a012-captures-2026-12-14/keyboard-route-1440-dark-final.png)

[Six current-source views and 14-asset receipt](../evidence/runtime-close-e15a012-captures-2026-12-14/receipt.json) are individually inspected. Narrow lower checkpoints/footer and desktop topbar/run-card edges are outside selected frames. The queued notice records earlier admission while current status is succeeded. Assertions supply stored-effect/audit proof; screenshots alone do not establish every checkpoint or reading order. Existing >500kB build warning remains; local dependencies were reused.

## Security and release limits

Fresh default image: **58 High / 14 Low / 68 Medium / 55 Negligible**. Fresh experimental image: **6 Low / 187 Medium**. The release map records distinct new digests, scanner/database dates, raw SBOM/scan hashes and native/runtime records. Both paths HOLD; no suppression, accepted VEX/risk or finding closure. Earlier source-specific vendor comparisons, SQLite 3.50.4 host observations and wheel/archive verification are historical, with native compiler/header/trust limitations; this UI fix does not establish qualified applicability or remediation.

Earlier 1d45433 actual English–Arabic outputs retain their original source/environment, with no new model quality score. Frozen approved bursts at 8/2 and 16/4 were separately rerun at e15a012; current and historical component timings do not establish representative latency or safe capacity. The original encrypted-copy records remain historical; a separate three-case current-source repeat is documented below. Neither establishes arbitrary older-snapshot safety or production RPO/RTO. Independent English–Arabic reference/answer review remains pending by user decision.

Required decisions remain supported image remediation and qualified security/native review; full manual accessibility; independent bilingual review; and authorized customer sandbox/real identity-provider/managed-secret/cloud/production acceptance. The 216-function catalogue is design scope. PR115/116/118 ancestry and the separately based PR119 guard/test port are preserved; recommend superseding overlaps after coherent candidate review. Testing stays archived with its NEXUS proposal in application docs; Cloud/MLOps and System Design drafts stay local. No main/primary upgrade, merge, paid resource or deployment. Synthetic acceptance is not production acceptance.

## Fresh installation check

[A separate fresh Windows setup](../acceptance/FRESH_LOCAL_SETUP_2026_12_14.md) passes at e15a012: eight setup stages, new dependency install/build/schema-12 init, denied self-approval, independent review, one in-process synthetic dispatch and audit continuity. Pip check passes; npm audit reports zero findings in its dated frontend/dev/build scope. The 14 frontend assets match the previous build; full UI cases were not rerun under the new backend installation. Generated state and caches were removed. This adds local setup evidence, not independent/native/production acceptance or a new image scan.

## Current-source recovery repeat

[Three encrypted SQLite purchase-copy cases](../acceptance/PROCUREMENT_RECOVERY_ACCEPTANCE.md) pass at e15a012. The receiver stays outside the snapshot: an approved queue dispatches once after recovery, a revoked reviewer blocks with no receiver calls, and a committed unknown outcome uses GET only with original receiver rows unchanged. Exact receiver arguments/receipt and audit continuity are asserted alongside wrong-key/no-overwrite guards. This is a quiesced API/MockTransport/synchronous-worker drill using existing host dependencies, not OS restart, live key custody/cutover, arbitrary older-snapshot safety or production RPO/RTO. Older recovery and unchanged model/load records retain their original scopes.

## Current-source worker replacement

[Four controlled worker-replacement routes](../acceptance/WORKER_REPLACEMENT_2026_12_14.md) pass at 320/1440 light/dark using the source-built UI. An approved purchase stays queued with zero attempts after its owned worker is terminated. A distinct replacement resumes and completes five checkpoints with one purchase attempt, independent review, unchanged fingerprint, stored supplier/purchase results and audit. The four selected final captures are reviewed with viewport limits. This is before-dispatch replacement, not an in-flight crash or full service restart; the encrypted-copy/GET-only and hosted fault cases remain separate. No production RTO/SLO or unique-operation sum is claimed.

## Current-source native shutdown check

[Two native Windows console tests](../acceptance/NATIVE_WINDOWS_SHUTDOWN_2026_12_14.md) pass after a verified synthetic supplier read. Normal/inherited-ignore Ctrl+C cases leave no survivors in the new held launcher family and close its loopback port. Identity/console membership checks confine the signal and cleanup to newly owned processes. This uses a stub frontend and existing dependencies; it is not a production-UI purchase test, whole-service restart, distributed supervision or production recovery acceptance.

## Coupled local supervision and fixture topology

[Two owned-worker exit tests](../acceptance/WORKER_EXIT_SUPERVISION_2026_12_14.md) pass after a verified supplier read: injected worker exit 0/23 triggers the actual local launcher diagnostic, API shutdown and exit 1, with no held survivors or changed completed action/audit. An observation-only wrapper records the worker identity before a held-handle fault; the supervisor itself is unmodified. Unlike the separately started production-UI fixture, the coupled local launcher does not deliberately leave the API serving without its child worker. These stub-frontend observations are not an instantaneous admission fence, distributed heartbeat, in-flight purchase recovery or production SLO.

## Same-state local service restart — 14 December

[Two same-state local service restart cases](../acceptance/SAME_STATE_SERVICE_RESTART_2026_12_14.md) pass at e15a012: a completed purchase keeps its result and audit IDs without redispatch; a pending approval retains its identity/hash/audit and still requires an independent reviewer. Both end verified with one attempt and one stored MockBusiness call. Four owned launcher lifetimes exit 130 with closed ports and no held survivors. Stub frontend and API purchase, existing test dependencies; no in-flight/uncertain external purchase, backup restore, production cutover or SLO acceptance. No new product/CI/image/model changes; both image holds and independent review gates remain.

## Current-source bounded approved-purchase bursts — 14 December

[Two current-source approved-purchase burst cases](../acceptance/APPROVED_PURCHASE_BURST_2026_12_14.md) pass at e15a012: frozen 8-action/2-thread and 16/4 batches verify 24 independent approvals and exact stored receiver arguments/receipts/audit. One committed lost response per batch reconciles with one GET and no additional purchase POST. Worker-phase observations 0.187449/0.610979s end with one unknown and are not final verified throughput or safe capacity; reconcile API 20.191/31.716ms is separately measured. Zero recent_execution_failures coexists with uncertainty. In-process API/MockTransport/threaded components, existing dependencies, no real network/UI/OS worker/representative load or production acceptance. Two passes, zero failures/errors/skips, one retained warning; disposable state removed. No product/CI/image/model change; image holds and independent gates remain.
