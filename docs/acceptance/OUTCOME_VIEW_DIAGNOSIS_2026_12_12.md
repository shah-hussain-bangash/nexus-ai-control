# Procurement outcome visibility — settled keyboard observations

**Current assessed candidate:** `cf1ff882b316232a6066233a75f8246ba6114fcc`, schema 12 / console 0.16.2. [Source-bound 11-job CI, 80 browser passes, 16 local cases, 20 captures and image identities](../RELEASE_EVIDENCE_MAP_2026_12_12_NATIVE_AGENT_FIX.md). Native agent default reset is fixed with targeted regressions; full manual/native acceptance and both image adoption paths remain pending. This record retains its original executed revision/date/environment; older OPEN findings, captures, model/recovery/load results and receipts are historical, not relabelled as new runs or whole-candidate acceptance. No primary upgrade, merge, deployment or production acceptance.

---

Assessed application **7d9b010ccf1f366c03af475cf9291d08a00dfe60**, schema 12 / console 0.16.2, executed from documentation checkout **5b26e7d8149dd0133dcaa3778a9565be8fa232c0** on 12 December 2026. Backend/frontend/scripts/workflows/infra and the 14 local production assets are unchanged. [Raw evidence](https://github.com/shah-hussain-bangash/ai-security-governance/blob/dc36bf1dc6caced228f29145c1c5d51f6330745d/projects/nexus-ai-control/evidence/outcome-view-7d9b010-2026-12-12/README.md) · [Validation](https://github.com/shah-hussain-bangash/ai-security-governance/blob/dc36bf1dc6caced228f29145c1c5d51f6330745d/projects/nexus-ai-control/evidence/outcome-view-7d9b010-2026-12-12/validation.json) · [As-run probe](https://github.com/shah-hussain-bangash/ai-security-governance/blob/dc36bf1dc6caced228f29145c1c5d51f6330745d/projects/nexus-ai-control/evidence/outcome-view-7d9b010-2026-12-12/probe.py) · [Release map](../RELEASE_EVIDENCE_MAP_2026_12_12_PROCUREMENT_REFLOW.md).

## What was reproduced

The previous [keyboard route record](COMPLETE_KEYBOARD_ROUTE_2026_12_12.md) accurately retained large blank upper areas and missing final-header framing in selected captures. The new diagnostic reproduces the rapid keyboard loop, observes its accepted geometry, waits for scrolling to settle, then adjusts framing with keyboard input only. Two 320×800 CSS px light/dark Chromium 158.0.8127.108 journeys pass: **2 passed, 0 failures/errors/skips**, 67.64s pytest suite duration, not purchase latency/SLO.

| Phase | Light header top/bottom | Dark header top/bottom | Observed scroll position |
| --- | --- | --- | --- |
| Immediate loop acceptance | 305.42 / 461.80 px | 143.42 / 299.80 px | 1067 / 1229 |
| Settled after original loop | −1075.58 / −919.20 px | −1075.58 / −919.20 px | 2448 in both |
| Settled corrected framing | 164.42 / 320.80 px | 164.42 / 320.80 px | 1208 in both |

The original loop accepted an intermediate position while queued scrolling continued. Immediate images reproduce the blank region; preceding point hit tests return ordinary content. Once scrollY remains stable for 12 requestAnimationFrame samples, both original loops rest at the bottom with the header entirely out of view. Bounded ArrowUp inputs with the same settling condition restore the header. Its geometry and scrollY are equal immediately before and after each final screenshot. Both final images visibly show **succeeded**, **Checkpoint 5 of 5** and completed initial steps without the blank upper region.

This demonstrates a capture/assertion timing defect in this local run. It does not assign a universal Chrome compositor cause, establish that every browser/device is unaffected, or claim a product defect was fixed. No CSS, focus, clock, poll interval or input-state override was used. The earlier transient geometry assertion is insufficient proof of settled final visibility; its workflow/effect assertions retain their own scope and are not erased.

## Source-bound captures and workflow checks

[Six selected diagnostic captures](../evidence/outcome-view-7d9b010-captures-2026-12-12/receipt.json) retain immediate/transient, settled overshoot and corrected views for each theme. All six were visually inspected; the other 14 captured images are neither published nor counted as visual reviews. Prior 16/58 images and their original hashes remain unchanged. [Visual review notes](https://github.com/shah-hussain-bangash/ai-security-governance/blob/dc36bf1dc6caced228f29145c1c5d51f6330745d/projects/nexus-ai-control/evidence/outcome-view-7d9b010-2026-12-12/visual-review.json) retain limits: corrected views clip an earlier list summary at the top and leave later checkpoints below the viewport.

![Settled completed procurement at 320px in dark mode](../evidence/outcome-view-7d9b010-captures-2026-12-12/outcome-view-320-dark-settled-final.png)

Each case uses keyboard input from requester sign-in/navigation through independent reviewer sign-in, workflow checkpoint review and exact purchase approval. It verifies five completed checkpoints, the exact synthetic USD 12,500.00 payload, one purchase attempt/result, one supplier result, two stored MockBusiness calls and matching approval/execution audit. A natural separate OS worker runs against disposable SQLite state. Read-only SQL/DOM/AX observations do not submit API fixture admissions, write SQL, call workers in process or establish an independent external receiver. These two cases overlap earlier completion/hosted fixtures and must not be summed into unique-operation totals.

## Reproduction and limits

Use a new disposable source checkout, production frontend build, dev dependencies and Chromium/Playwright. Set PYTHONPATH to backend plus backend/browser_tests and run pytest on the linked probe with an explicit new temporary directory; optional NEXUS_TEST_CHROMIUM/NEXUS_BROWSER_EVIDENCE_DIR select the local browser/capture folder. The probe imports the repository's disposable workspace fixture. It waits on observed scrollY/animation frames rather than forcing time or disabling motion. The executed run reused the existing 14 hashed assets; it is not a new dependency install or image-rendered UI build.

Full human keyboard coverage, rejection/cancellation/recovery keyboard paths, complete visible focus/contrast, real zoom/device, screen-reader spoken announcements/reading order and independent accessibility acceptance remain pending. [Manual gate table](PROCUREMENT_ACCESSIBILITY_ACCEPTANCE.md#manual-acceptance-still-pending). Independent English–Arabic reference/answer review remains pending by user decision. Both images HOLD: default 58 High, experimental 187 Medium/6 Low. Existing [11 successful CI jobs](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48946709803) and image assessments retain their source/dates/scope. No new CI/image/model/native/load/backup run or finding/risk closure.

The owned fixture tree was removed after API/worker cleanup. Primary installation/schema/state, credentials/settings/services, main branches, archived testing status and other-project drafts remain unchanged. No merge, upgrade, paid resource or deployment. Synthetic automated observations are not independent or production acceptance.
