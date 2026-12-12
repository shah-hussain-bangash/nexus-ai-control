# Bounded approved-purchase observations — 12 December 2026

**Current assessed candidate:** `cf1ff882b316232a6066233a75f8246ba6114fcc`, schema 12 / console 0.16.2. [Source-bound 11-job CI, 80 browser passes, 16 local cases, 20 captures and image identities](../RELEASE_EVIDENCE_MAP_2026_12_12_NATIVE_AGENT_FIX.md). Native agent default reset is fixed with targeted regressions; full manual/native acceptance and both image adoption paths remain pending. This record retains its original executed revision/date/environment; older OPEN findings, captures, model/recovery/load results and receipts are historical, not relabelled as new runs or whole-candidate acceptance. No primary upgrade, merge, deployment or production acceptance.

---

**Historical component measurement preserved:** this record was executed at 1d45433, not rerun for current reflow source `7d9b010ccf1f366c03af475cf9291d08a00dfe60`. [Current release and exact backend/build compatibility](../RELEASE_EVIDENCE_MAP_2026_12_12_PROCUREMENT_REFLOW.md) retain its original source/date/environment; byte identity is not a new model, recovery, load or whole-candidate acceptance. Both current images HOLD; independent review and external acceptance stay pending.

---

Assessed application **1d4543386d4da6818c2dd55799a99fab01c95cd4**, schema 12, console 0.16.2, from documentation checkout **aab527cce3b9a69e27b5b1999d7b862c7b413092**. [Probe, final/preparation reports and source bindings](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5aebba556df2b8dc936f41a5112f18aeae4c4ac0/projects/nexus-ai-control/evidence/approved-purchase-burst-1d45433-2026-12-12/README.md) · [Per-call and operator measurements](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5aebba556df2b8dc936f41a5112f18aeae4c4ac0/projects/nexus-ai-control/evidence/approved-purchase-burst-1d45433-2026-12-12/observed-facts.json) · [Current release map](../RELEASE_EVIDENCE_MAP_2026_12_12_IMAGE_APPLICABILITY.md). Synthetic local component verification, not representative load/capacity or production acceptance.

## Observed outcomes

Two final cases pass, zero failures/errors/skips. Eight USD 12,500 purchases use two worker threads, sixteen use four; all 24 final requests require independent approvals. Each batch is fully approved and queued before worker threads start. Initial receiver operation/purchase counts are zero. Exact stored tenant/organization/action ID, supplier/amount/currency/purpose, receipt/external-reference correspondence and per-action approval/start/result audit sequences are asserted. One claim and one POST per action; no automatic re-dispatch of uncertain work.

One POST per batch commits and loses its response. At the end of the timed worker phase, the control plane has 7/15 verified plus one outcome_unknown while the actual synthetic receiver already has 8/16 purchase rows. Three idle worker calls do not resend. One authorized authoritative GET per batch verifies the original uncertain action; final control-plane verified counts and receiver rows are 8/16. Observed claim distributions are 4/4 and 4/3/5/4, not an assumed equal worker allocation.

The authenticated runtime-operation API matches queue, uncertainty and final states. recent_execution_failures remains zero throughout the controlled lost-response episode: it counts failed execution events, not unknown purchases. Zero failures, zero expired claims and ready API status do not independently establish healthy completion or worker liveness. The [incident runbook](../operations/governed-execution-incident-runbook.md) now records this example, exact pending-approval selection and claim-attempt versus external-effect distinctions.

## Measurement boundary

| Actions / worker threads | Serial admission/review phase s | Approved queue worker phase s | Consumed actions / worker-phase s | Authoritative reconcile API ms |
| --- | ---: | ---: | ---: | ---: |
| 8 / 2 | 0.419734 | 0.290147 | 27.572 | 39.39 |
| 16 / 4 | 1.111038 | 0.658461 | 24.299 | 42.872 |

One final observation per size on an existing, non-isolated Windows host. Serial admission/review includes list retrieval and one rejected self-review; per-endpoint submit/decision metrics are retained separately. Login/setup/human think time are excluded. Worker timing begins after all approvals and ends with one unknown outcome; its rate is consumed actions, not final verified throughput. Reconciliation is separately timed. Nearest-rank p95 over 8/16 endpoint samples equals their observed maximum and is not statistically supported tail-SLO evidence. The larger case has lower consumed-actions rate here; no scaling rule, optimal worker count or safe capacity is inferred.

HTTPBusiness uses MockTransport into a separately persisted synthetic ASGI receiver with real HTTP transport forbidden by the fixture. These are in-process authenticated API and synchronous worker-thread observations, not real network/TLS, UI/full five-step workflow, natural OS-worker, multi-host, user arrival-rate, sustained load/soak, CPU/RSS or cloud sizing measurements. HTTPS-shaped destination text is not TLS evidence. All 24 purchases are distinct synthetic final-case records, not money/customer effects or universal exactly-once execution.

## Preparation failure retained

The [initial probe/report](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5aebba556df2b8dc936f41a5112f18aeae4c4ac0/projects/nexus-ai-control/evidence/approved-purchase-burst-1d45433-2026-12-12/initial.xml) records 0 passed/1 failed/0 errors/skips. It assumed the approvals endpoint returned only the newest pending row; that endpoint also returns approved history. The 8/2 case stopped while building its second admission, before worker dispatch; the 16/4 combination was unexecuted, not skipped. The final probe selects pending approval by the exact admitted action ID. No product code changed. This corrected preparation is retained and not counted as a completed benchmark or hidden performance sample. Batch sizes/thread counts were not tuned after results. One existing installed Starlette/httpx deprecation warning remains.

Both checked task-owned fixture trees were removed after process/component cleanup. Host/path and memory-address substitutions in public JUnit are documented with exact raw/sanitized hashes. No primary database/.env, operator credential, real customer/model endpoint, existing service setting or deployment was changed. Local Python/package versions and immutable source dependencies are recorded. No new install, build, hosted CI, image/native/model run or independent acceptance was added.

## Remaining operational and release gates

Before selecting capacity, worker count, alert thresholds or an SLO, use a separately authorized representative workload/environment and qualified review. Sustained concurrency/arrival rate, overload/backpressure, real network/customer receiver, actual identities/secrets, process supervision, recovery/cutover, database deployment sizing and production acceptance remain pending. Existing below-threshold workload, TLS/OS restart and encrypted-recovery evidence retain original dates/sources/scopes.

Existing CI run 48935705744 remains eleven successful jobs and 68 hosted browser cases. These two local cases do not increase hosted totals. Both images HOLD: default 58 High, experimental 188 Medium/6 Low; three experimental vendor discrepancies remain proposals. Independent security/native, English–Arabic reference/answer review and full accessibility remain pending. Testing stays archived, with only the NEXUS-specific proposal in application docs. Cloud/MLOps and System Design drafts stay local. Both PRs remain drafts; no merge, primary upgrade, paid resource or deployment. This is not production acceptance.
