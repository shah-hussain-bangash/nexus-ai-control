# Procurement accessibility acceptance — current source and pending manual gates

Assessed application **1d4543386d4da6818c2dd55799a99fab01c95cd4**, schema 12, console 0.16.2. [Current source/CI/image release map](../RELEASE_EVIDENCE_MAP_2026_12_12_IMAGE_APPLICABILITY.md) · [Current local probe, report and limits](https://github.com/shah-hussain-bangash/ai-security-governance/blob/3950fb0183d96a454f85ef9c4d5ad8bfebd2d73c/projects/nexus-ai-control/evidence/procurement-keyboard-semantics-1d45433-2026-12-12/README.md) · [Screenshot receipt](../evidence/procurement-keyboard-semantics-1d45433-2026-12-12/receipt.json). This page records partial local verification and the remaining manual work; it grants no full accessibility or production acceptance.

## Observed automation — 12 December 2026

Four local light/dark × 390/1440px cases pass, zero failures/errors/skips, against the existing production build. No runtime/schema/dependency change, clean install, new build, hosted CI or image scan. All 14 asset hashes match the existing 1d45433 receipt; five runtime subtrees equal that assessed source. The existing eleven successful hosted jobs and 68 browser cases remain separate. Do not add these overlapping cases to unique-operation or hosted totals.

| Check | Observed result | Boundary |
| --- | --- | --- |
| Creation, workflow review, exact-purchase business review | 12 dialog observations; initial focus inside, Escape closes/returns focus, keyboard reopening | These three dialogs on the default completion path; no scheduled/conditional/error/cancel/reject/operator path acceptance |
| Bounded Tab and Shift+Tab | 576 events: 514 inside, 62 native browser-interface boundaries, no background page controls focused | BODY/document.hasFocus=false boundary is allowed only with next same-direction Tab returning inside; not all controls/paths |
| Keyboard entry/submission | Native workflow/agent/supplier selection, amount/purpose/reviewer notes, create/workflow/business decisions | Sign-in/navigation and initial trigger focus use existing helpers, so this is not an entirely keyboard-only journey |
| Chromium accessibility tree | 56 selected exact role/name matches, including 16 required-state observations | Browser semantics, not spoken output, reading order, virtual cursor or dynamic announcement acceptance |
| Effect and audit | Per case: five completed checkpoints, independent reviewer, one supplier result, one purchase attempt/result, two stored mock calls, correlated audit | Disposable synthetic fixture, not customer integration or an external purchase table |
| Narrow layout and captures | Final document horizontal overflow absent in four cases; 20 sanitized screenshots, two selected captures actually viewed | 390px emulation is not a real-device, zoom/reflow, full overflow or all-screenshot manual pass |
| Computed focus styles | 498 inside samples have :focus-visible; 16 false flags and 11 outer-outline/shadow exceptions at native date/time input | Native subfield highlight not represented by outer metrics; manual visual inspection required, no invisible-focus defect or pass inferred |

Earlier 7649459 keyboard preparations, with three probe failures, remain historical and separate. Earlier ce64528 contrast/setup measurements keep their own source/scope; they are not fresh measurements here. No screen reader was enabled and no existing OS accessibility setting changed.

## Manual acceptance still pending

Use a new disposable workspace and the production build pinned above. Record the exact application revision, asset receipt, OS/browser/assistive-technology versions, viewport/zoom/theme, reviewer identity/qualification, date, observed result and sanitized evidence. Keep real credentials and business payloads out of captures. A completed row requires an actual observation and reviewer; no qualified reviewer has accepted these rows.

| Pending gate | Required manual observation | Status |
| --- | --- | --- |
| Full keyboard journey | Sign in and navigate without mouse/programmatic focus; create, inspect evidence, review, decline, cancel and recover with understandable focus order and no trap | PENDING |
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

[Draft application PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120) · [Draft security PR2](https://github.com/shah-hussain-bangash/ai-security-governance/pull/2). Both images remain HOLD. Default 58 High findings and three proposed experimental scan/vendor discrepancies still require qualified security review and supported remediation. Native build provenance, independent English–Arabic labels/answers, customer sandbox/real IdP/managed-secret/cloud and production acceptance remain pending. No model/load/backup/security disposition is added by this UI check.

Testing repository remains archived, with only the NEXUS-specific proposed update in application docs. Cloud/MLOps and System Design drafts remain local. Existing workspaces/credentials/settings/services and primary schema/database are preserved. No merge, paid resource or deployment. The next accessibility decision is to assign qualified manual/assistive-technology review of the rows above; automatic checks do not approve them.
