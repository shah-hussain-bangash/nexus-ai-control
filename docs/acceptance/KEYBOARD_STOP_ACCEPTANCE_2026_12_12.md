# Procurement keyboard rejection and pending cancellation

**Current assessed candidate:** `cf1ff882b316232a6066233a75f8246ba6114fcc`, schema 12 / console 0.16.2. [Source-bound 11-job CI, 80 browser passes, 16 local cases, 20 captures and image identities](../RELEASE_EVIDENCE_MAP_2026_12_12_NATIVE_AGENT_FIX.md). Native agent default reset is fixed with targeted regressions; full manual/native acceptance and both image adoption paths remain pending. This record retains its original executed revision/date/environment; older OPEN findings, captures, model/recovery/load results and receipts are historical, not relabelled as new runs or whole-candidate acceptance. No primary upgrade, merge, deployment or production acceptance.

---

Assessed application **7d9b010ccf1f366c03af475cf9291d08a00dfe60**, schema 12 / console 0.16.2. Executed from documentation checkout **ca75a11237a081e34ffda2d6d9bf4d4c356b202d** on 12 December 2026. Five runtime/build subtrees and 14 production asset hashes equal the assessed candidate. [Raw reports/probes](https://github.com/shah-hussain-bangash/ai-security-governance/blob/628da4e175819dd52033acd52f1f8f297fe12be5/projects/nexus-ai-control/evidence/keyboard-stop-7d9b010-2026-12-12/README.md) · [Validation](https://github.com/shah-hussain-bangash/ai-security-governance/blob/628da4e175819dd52033acd52f1f8f297fe12be5/projects/nexus-ai-control/evidence/keyboard-stop-7d9b010-2026-12-12/validation.json) · [Current release map](../RELEASE_EVIDENCE_MAP_2026_12_12_PROCUREMENT_REFLOW.md).

## Final observed routes

**6 passed, 0 failures/errors/skips**, 139.88s pytest suite duration, not purchase latency/SLO. Each route runs at **320×1000 CSS px** in light/dark. Requester and reviewer local sign-in/navigation, creation, review and stopping controls use page keyboard input only. Native selects use **type-ahead with 60ms inter-key input delay and Tab**, asserting the exact chosen option. Product-managed focus remains. There are no locator click/focus/fill/select/scroll helpers. Final outcome explanations are framed with settled keyboard scrolling, not direct DOM scrolling or a time override.

| Outcome | Final run | Purchase action / approval | Observed effects and audit |
| --- | --- | --- | --- |
| Independent workflow rejection | rejected | purchase not admitted / no purchase approval | supplier lookup retained; independent workflow rejection event; later purchase pending/unsubmitted |
| Exact-purchase rejection | failed | both rejected; zero attempts | supplier lookup retained; approval.rejected and action-stopped audit; no purchase execution |
| Requester cancels pending purchase | cancelled | both cancelled; zero attempts | supplier lookup retained; requester agent_run.cancel audit; later output cancelled; no purchase execution |

Each fixture has exactly one stored supplier result/call, no purchase result, no purchase execution.started/verified audit, unchanged workflow hash and earlier completed input/supplier steps. Admitted purchase arguments remain exact synthetic USD 12,500.00 values. Approval fingerprints and reviewer/canceller identities are checked. A natural separate OS worker continues with the existing 1.2-second observation wait; no clock/poll changes, API fixture admission, direct SQL writes or in-process worker calls. Read-only SQL inspects actual MockBusiness storage, not an independent external receiver. This bounded pre-dispatch cancellation does not prove undo of sent/uncertain effects or universal future prevention. Cases overlap prior fixtures; do not sum them into unique business-operation totals.

## Initial failure and open keyboard finding

Initial **3 passed / 1 failed / 0 errors/skipped**, with **2 cancellation combinations unexecuted**, not skipped. Dark purchase-rejection failed before admission: rapid Home/Arrow selection stayed Supplier Scout despite the Procurement Atlas option already being present. [UI-KEYBOARD-AGENT-HOME-001](https://github.com/shah-hussain-bangash/ai-security-governance/blob/628da4e175819dd52033acd52f1f8f297fe12be5/projects/nexus-ai-control/evidence/keyboard-stop-7d9b010-2026-12-12/open-keyboard-finding.json) remains **OPEN**. Both as-run probes and reports are retained.

This recurs after the earlier completion probe added an option-presence wait. That wait alone did not resolve the behavior; previous readiness-corrected passes are observations, not proof of a Home/Arrow fix. Final type-ahead passes prove those specific routes and input method only. They do not close the native-control issue, establish its root cause or grant full keyboard acceptance. Follow-up must inspect selected values, focus and native/app events and retain qualified manual review pending.

## Captures and usability observations

[Twelve selected decision/outcome captures](../evidence/keyboard-stop-7d9b010-captures-2026-12-12/receipt.json) retain source and all 14 asset hashes. [Nine selected visual reviews](https://github.com/shah-hussain-bangash/ai-security-governance/blob/628da4e175819dd52033acd52f1f8f297fe12be5/projects/nexus-ai-control/evidence/keyboard-stop-7d9b010-2026-12-12/visual-review.json) cover all six final outcomes plus three dark decision dialogs. Workflow rejection says later checkpoints will not run; purchase rejection says the action was not sent and a new request needs new review. Cancellation shows cancelled purchase/output steps and warns dispatched/uncertain effects cannot be undone. The final cancellation header is above the captured viewport; its stored approval/effect proof comes from assertions, not the screenshot alone. Decision views retain exact-request/queued-versus-dispatched boundaries and controls within the narrow dialog.

Three published light decision views were not manually inspected; the other 16 captured images remain private and are not counted as visual reviews. Earlier captures and evidence packets are unchanged. Selected views are not full focus/contrast/device/screen-reader acceptance.

## Remaining gates and preservation

Full human keyboard/native Home/Arrow behavior, keyboard-only uncertain recovery, complete focus/contrast, actual zoom/device, screen-reader spoken announcements/reading order and independent accessibility acceptance remain pending. [Manual gate table](PROCUREMENT_ACCESSIBILITY_ACCEPTANCE.md#manual-acceptance-still-pending). Independent English–Arabic reference/answer review stays pending by user decision. Both images HOLD: default 58 High/68 Medium/12 Low/55 Negligible; experimental 187 Medium/6 Low. Supported remediation and qualified security/native review remain open.

Existing [11 successful CI jobs](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48946709803) and source-bound image assessments retain their original dates/scope. No new product/CI/image/model/native/load/backup run or accepted VEX/risk/finding closure. Earlier model/recovery/burst measurements remain at 1d45433.

Both task fixture trees were removed after API/worker cleanup; probes/reports remain. Primary installation/schema/state, credentials/settings/services, main branches and archived testing status are unchanged. Other-project drafts remain local. No merge, upgrade, paid resource or deployment. Synthetic automated observations are not independent or production acceptance.
