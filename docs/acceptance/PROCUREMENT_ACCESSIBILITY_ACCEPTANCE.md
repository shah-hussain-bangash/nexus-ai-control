# Procurement accessibility acceptance — current source and pending manual gates

Assessed application **7d9b010ccf1f366c03af475cf9291d08a00dfe60**, schema 12, console 0.16.2. [Current release map](../RELEASE_EVIDENCE_MAP_2026_12_12_PROCUREMENT_REFLOW.md) · [Raw current reports and limits](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5d44c15716dfa23848a285c042627f99d0fa3b85/projects/nexus-ai-control/evidence/procurement-reflow-7d9b010-2026-12-12/local-validation.json). This grants no complete accessibility or production acceptance.

## Current bounded observations — 12 December 2026

Two 320px complete requester/reviewer/worker journeys pass with three dialogs each, 288 Tab/Shift+Tab events, six horizontal-fit observations, 28 selected Chromium AX role/name matches and 14 native date/time Tab samples. Twelve native samples match :focus-visible and all 14 match :focus-within; native values remain empty. Selected year-highlight/cyan styling is visible, but native focus styles were not changed and full manual focus acceptance remains pending. Four separate 320/390px checkbox cases pass Space toggling/allowlist show-hide and Escape/focus return with no admission/effect. Four 390/1440px completions and four 320px rejections also pass, with stored mock effects/audit. All 14 local cases pass, zero final failures/errors/skips.

CI has 76 browser passes including 12 rejection cases with reflow assertions at 320/390/1440px, plus four checkbox cases and existing bounded contrast/keyboard controls. Five preparation/control failures and a passing precursor retain their original sources/results; unexecuted combinations are not skips. Fifty-eight current captures have fresh 14-asset receipts; six selected visual reviews retain viewport limits. Older 1d45433 keyboard/captures remain historical. These are local CSS viewports and browser semantics, not actual browser zoom, physical devices, spoken output, virtual cursor, reading order, dynamic-announcement or full contrast/keyboard acceptance. Those earlier cases used existing sign-in/navigation/trigger-focus helpers. A separate current-source supplement now verifies two automated keyboard-input-only completion routes from local sign-in/navigation onward; this does not grant full human keyboard acceptance.


## Additional complete keyboard-input route

[Two additional current-source light/dark completion routes](COMPLETE_KEYBOARD_ROUTE_2026_12_12.md) pass with no locator mouse/focus/form-fill helpers. Separate requester/reviewer sessions and a natural worker verify actual stored synthetic effects and audit. Initial one-pass/one-failure preparation and all viewport limits are retained. Sixteen new captures remain separate from the earlier 58; four selected views were reviewed. Full human keyboard, rejection/cancellation/recovery keyboard routes, visual focus and screen-reader gates below remain pending.


## Settled outcome visibility diagnosis

[Outcome-capture diagnosis](OUTCOME_VIEW_DIAGNOSIS_2026_12_12.md): two unchanged-source light/dark journeys reproduce transient scroll geometry and show succeeded/checkpoint 5 of 5 after settled keyboard framing. Six diagnostic views retain the original failure and corrected observation. This corrects the evidence method, not a confirmed product defect; prior captures remain unchanged and full accessibility stays pending.


## Bounded keyboard rejection/cancellation and open native issue

[Six keyboard type-ahead stop routes](KEYBOARD_STOP_ACCEPTANCE_2026_12_12.md) pass at 320px in light/dark: workflow rejection, exact-purchase rejection and pending cancellation each preserve supplier lookup and produce no purchase attempt/result. Initial 3-pass/1-failure preparation and two unexecuted cases remain; recurring **UI-KEYBOARD-AGENT-HOME-001 is OPEN**, despite prior option-readiness waits. Type-ahead is a tested route, not a Home/Arrow fix or full keyboard acceptance. Product source/CI/images are unchanged; both images HOLD.

## Manual acceptance still pending

Use a new disposable workspace and the production build pinned above. Record the exact application revision, asset receipt, OS/browser/assistive-technology versions, viewport/zoom/theme, reviewer identity/qualification, date, observed result and sanitized evidence. Keep real credentials and business payloads out of captures. A completed row requires an actual observation and reviewer; no qualified reviewer has accepted these rows.

| Pending gate | Required manual observation | Status |
| --- | --- | --- |
| Full keyboard journey | Sign in and navigate without mouse/programmatic focus; create, inspect evidence, review, decline, cancel and recover with understandable focus order and no trap | PENDING |
| Native agent Home/Arrow selection | Diagnose UI-KEYBOARD-AGENT-HOME-001; compare selected value/focus/events and qualify native keyboard behavior. Passing type-ahead does not close this issue. | OPEN |
| Native date/time focus | Inspect focus in every date/time subfield and picker, light/dark, both widths and keyboard directions; inspect error and close behavior | PENDING |
| Screen-reader requester | Read navigation, dialog title, labels, required/invalid state, selected values, purpose/amount, errors and queue/review state using actual assistive technology | PENDING |
| Screen-reader independent reviewer | Read supplier, exact amount/purpose, policy version, expiry, fingerprint/references, decision note and approval boundary; verify Escape/focus return and reading order | PENDING |
| Screen-reader operator/outcomes | Observe queued, denied/rejected, expired, cancelled, uncertain and recovered states, notification timing and recovery instructions; verify uncertain purchase is not described as safe to repeat | PENDING |
| Dynamic announcements | Observe actual spoken status/error changes after polling, reviewer decisions and recovery, including avoiding duplicate/missing announcements and disruptive focus moves | PENDING |
| Contrast and focus appearance | Measure representative text, controls, borders, icons, focus indicators and error/status states in both themes; retain foreground/background/state and method, including native controls | PENDING |
| Zoom, reflow and real devices | Inspect 200%/400% zoom, narrow reflow, dialog scrolling, clipping/sticky regions, long references and real supported device/browser behavior | PENDING |
| Language and RTL | Review actual English–Arabic text/language/direction, reading order, number/currency/reference handling and useful translated outcomes; independent reference/answer review remains separately pending | PENDING |
| Independent disposition | Review findings, fixes, regressions, remaining issues and acceptance scope with a qualified reviewer | PENDING |

For screen-reader rows, save the observed spoken output or reviewer notes with the tool/version and action sequence. A browser AX snapshot cannot substitute for those observations. If an issue is reproduced, retain its failing sequence before changing the product and rerun the affected journey. Testing a synthetic purchase does not establish production readiness.

## Review and release gates

Both images remain HOLD; [current CI/image/source evidence](../RELEASE_EVIDENCE_MAP_2026_12_12_PROCUREMENT_REFLOW.md) supersedes older whole-candidate headings without relabelling old tests. Independent security/native applicability, English–Arabic reference/answer review and authorized external/production gates remain pending. Assign qualified manual/assistive-technology review for the table above. No screen reader or existing OS accessibility setting was changed. No merge, primary upgrade, paid resource or deployment. [Draft PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120) · [security PR2](https://github.com/shah-hussain-bangash/ai-security-governance/pull/2).
