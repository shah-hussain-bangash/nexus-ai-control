# Procurement UI evidence and pending human acceptance

Assessed product **b1446b761433e6b5e4e0bcd75f51127e37aa7c4b**, schema **12** / console **0.16.2**. [Current release](RELEASE_CANDIDATE_2026_12_16.md) · [Pinned evidence](https://github.com/shah-hussain-bangash/ai-security-governance/blob/365e4395c33fe6a6495d9734f63764740e8a773e/projects/nexus-ai-control/evidence/review-entrypoints-b1446b7-2026-12-16/README.md). Later documentation revisions preserve product/build inputs; they are not another CI/image/model run.

This checklist covers the requester, independent reviewer and operator journeys for one procurement workflow. It does not certify all 18 modules,216 design functions, WCAG conformance or customer/device accessibility. [Release gates](PRODUCTION_ACCEPTANCE.md) remain unaccepted.

## Retained automated and visual evidence

| Scope | Observed evidence | Boundary |
| --- | --- | --- |
| Requester/reviewer/operator | [14 guarded keyboard journeys and 4 controlled stale-command cases](acceptance/RUNTIME_FOCUS_PROCUREMENT_2026_12_16.md),320/1440 light/dark with synthetic accounts | Distinct scenarios and scopes, not summed unique workflows or human signoff; refer to original protocols |
| Current-source browser suite | Retained CI 49746730370 has 88 browser passes | That hosted source/tree and suite only; no new browser run in this documentation update |
| Light runtime-dialog focus | Two supported light baseline failures retained; fix and two permanent regressions,1.4172→6.7016 against white | Selected Close/Cancel controls at supported dimensions; not all-control/gradient contrast |
| Dark focus | [Two revised cases,16 nominal points/48 labelled comparisons](acceptance/DARK_FOCUS_PIXELS_2026_12_16.md),initial two measurement-guard failures retained | Selected rendered pixels only; no whole-gradient/perimeter or conformance claim |
| Unmatched lookup → recovery | [Four guarded keyboard cases](acceptance/UNMATCHED_LOOKUP_UI_2026_12_16.md),0 failures/errors/skips/warnings,12 inspected raw captures | Explicit synthetic first lookup; uncertain warning/audit, focus return and later verified receipt; not real TLS or human acceptance |
| Raw screenshots | Source-bound original synthetic captures in the linked packets | Selected viewport/scroll position; DOM assertions and whole-page/human assessment remain separate |

## Human and intended-environment review still pending

- [ ] Independently complete the requester, reviewer and operator tasks, including denied, expired, cancelled, uncertain and recovered outcomes; record usability defects rather than equating HTTP200 with success.
- [ ] Use actual screen readers and record spoken names, roles, status/error announcements, focus order and restoration. DOM/ARIA assertions are not spoken output.
- [ ] Review complete keyboard tasks, all-control/text contrast, focus visibility and occlusion, zoom/reflow, forced colors, reduced motion and intended device/browser/touch coverage.
- [ ] Check loading/error/timeout and stale-state recovery against the actual approved identity/receiver environment; synthetic timing hooks and simulated lookup returns do not replace it.
- [ ] Record qualified reviewer, exact source/build/assets, device/browser/assistive-technology versions, date, findings, evidence and disposition. No reviewer or acceptance owner is assigned by this page.

An execution.reconciled event can retain unknown status; verify its saved status and receipt. Queue/approval/dispatch events do not prove a receiver effect. Disabled reviewer/operator controls have server permission checks behind them. Refresh history and reopen existing details after another actor changes a request; recovered rows can leave the unknown filter. Keep customer-sensitive screenshots private if future authorized customer work exists.

[Earlier UI checklist](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/6928fcc5d39cdca33afd52ad02c240b2ee53f17e/docs/UI_ACCEPTANCE_CHECKLIST.md) preserves its 0.9.0/409cf90-era checked boxes and design-preview claims. Its 18-module/216-function counts are historical design/runtime-preview scope, not fresh delivered-service or acceptance counts. The [generated roadmap](PRODUCTION_ROADMAP.md) remains source-delivery metadata; it does not set this checklist's results.

Both image holds/all findings OPEN, independent bilingual review by user decision, human accessibility, representative operations/native review and authorized customer/production gates remain pending. This documentation-only reconciliation adds no browser/model/runtime/CI/build/scan test, no primary state/service/settings/schema change, merge, paid resource or deployment. Synthetic local/hosted evidence is not production acceptance.
