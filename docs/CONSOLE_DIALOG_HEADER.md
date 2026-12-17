# Opaque, readable evidence-dialog headers

> Latest local UI and combined package: [Procurement form readability](PROCUREMENT_FORM_READABILITY.md), source 41d8cc0 with 23 browser passes. This report retains its original source/result scope.

> Superseding local review: [Submission recovery](PROCUREMENT_SUBMISSION_RECOVERY.md) records the later UI source and 19 browser scenarios. This record retains its historical revision and package scope.

UI source `bdfd66ce1187b45eb388f44760ce28fc7266a980`, tree `75a949e881a28a03fd0ed2283a838eb04e6e6574`, extends `8a559befdc78081482e3596038798edf8a7cc445` on 10 December 2026. [Receipt and raw reports](evidence/dialog-header-2026-12-10/receipt.json). Frontend/build/focused checks preceded the commit on the same final working bytes; the full 17 browser selection ran on this clean committed source. No backend runtime changes.

The later neon theme set `.dialog-head` to transparent, overriding its original white background. Since the heading is sticky, request metadata scrolled visibly through it. The clarity layer now gives headers an opaque navy background and an opaque white background in the light theme. Light-theme eyebrow/close colors are also readable. Existing dialog geometry, stacking, close behavior and body scrolling remain unchanged.

## Observed verification

219 frontend checks, TypeScript and production build passed. 17 unique browser scenarios passed with zero failures/errors/skips: the existing 13 procurement/history/recovery/focus cases and four new theme/width cases. Focused 4 is a repeated subset, not additional unique cases. The existing bundle-size warning remains. Resource bounds retain serialized frontend files, a bounded V8 pool/heap and numerical-library thread limits.

The new cases create actual disposable denied requests, open the persisted action evidence, scroll beneath the sticky header, check opaque alpha 1 and stable header position, and assert title/eyebrow contrast≥4.5:1 and close-icon contrast≥3:1. They cover light/dark at 1440px and 390px, no horizontal page overflow, keyboard close and focus return, zero browser page errors and zero downstream effects. Semantic/contrast checks are not an actual screen-reader run or complete accessibility acceptance.

| Theme / width | Title contrast | Eyebrow contrast | Close contrast | Header alpha |
| --- | --- | --- | --- | --- |
| light.1440 | 12.16 | 8.29 | 8.29 | 1 |
| dark.1440 | 14.77 | 11.18 | 10.28 | 1 |
| light.390 | 12.16 | 8.29 | 8.29 | 1 |
| dark.390 | 14.77 | 11.18 | 10.28 | 1 |

Four baseline cases failed at the opaque-background assertion (alpha 0). After the CSS fix, the first focused run passed the visual checks but had one close-focus assertion failure. The final test setup uses ordinary UI navigation and waits for its already-implemented content-focus transition before interacting with the row. All closing/focus assertions and deadlines remain. The final focused four and full seventeen passed. Original failed reports and earlier test bytes are retained; no failure is silently counted as a pass or attributed to an independently proven product cause.

![Light desktop header after scrolling](evidence/dialog-header-2026-12-10/dialog-header-light-1440.png)

![Dark narrow header after scrolling](evidence/dialog-header-2026-12-10/dialog-header-dark-390.png)

The [previous candidate review](PROCUREMENT_RELEASE_CANDIDATE_2026_12_10.md) retains the original overlap screenshot/finding and full backend scope at 1b8ea07: 2,722 passes/31 skips. Backend runtime, backend/tests, requirements and workflows are unchanged. That full backend suite was not repeated for a stylesheet/browser-test-only follow-up. Actual model, workload and recovery evidence retain their earlier source scopes; no new model-quality or deployment acceptance is inferred.

Reproduce with the frontend test/build commands from the candidate guide, followed by `python -m pytest browser_tests -q --junitxml=browser.xml` in backend using trusted installed Chrome. The focused selection is `browser_tests/test_dialog_header.py`; set `NEXUS_BROWSER_EVIDENCE_DIR` for sanitized screenshots. Use disposable fixtures only.

The current source has no accepted image build/SBOM/scan/digest or exact-tree hosted CI. Prior Docker denial was not retried for this CSS change. Independent security/native provenance, the original native-failure cause, qualified bilingual review, actual screen-reader/RTL/device acceptance and approved external/deployment/load/recovery remain open. Earlier unnamed restricted checks remain pending/unverified. No merge, primary schema upgrade, publication or deployment. Testing stays archived; NEXUS testing/security updates are local and Cloud/MLOps/System Design drafts are unchanged.
