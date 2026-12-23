# Quotation browser-engine verification

The focused [quotation workflow](../.github/workflows/quotation-review.yml)
runs the same eight regression files in three independent Linux jobs:
Chromium, Firefox and WebKit. No assertion is skipped or weakened by engine.
The scope is typed-numeral preview/apply, quotation arithmetic, comparison, private downloads, the actual-file
offline CLI round trip, keyboard focus and the 320 px/640 px viewport checks.

| Configuration | Behavior |
| --- | --- |
| `NEXUS_TEST_BROWSER` absent | Chromium, preserving existing local/default CI behavior. |
| `NEXUS_TEST_BROWSER=chromium` | Playwright Chromium. |
| `NEXUS_TEST_BROWSER=firefox` | Playwright Firefox. |
| `NEXUS_TEST_BROWSER=webkit` | Playwright WebKit. |
| Any other value | Fail rather than silently using another engine. |
| `NEXUS_TEST_CHROMIUM` supplied | Existing optional Chromium executable override, accepted only for Chromium. |

The shared [launcher](../backend/browser_tests/quotation_browser.py) checks
the returned browser type against the selection. The workflow pins Playwright
through `backend/requirements-browser.txt`, installs the selected engine and
publishes separate `quotation-browser-chromium`, `quotation-browser-firefox`
and `quotation-browser-webkit` JUnit artifacts. The matrix continues after an
individual engine fails so all outcomes remain reviewable.

The [same 38 synthetic journeys](../.github/workflows/quotation-review.yml)
include eight keyboard cases and six narrow-viewport cases. When all jobs pass,
that is 114 browser-journey executions, rather than 114 distinct scenarios.
Read the exact-head run and JUnit results before claiming a pass.

## Reproduce a selected subset on Linux

Build the frontend first, then install the browser requirements and selected
engine. For example, from `backend`:

```sh
python -m pip install -r requirements-browser.txt
python -m playwright install --with-deps firefox
NEXUS_TEST_BROWSER=firefox python -m pytest browser_tests/test_quotation_keyboard.py
```

Use the exact eight-file pytest command in the workflow for the complete scope.
Choose a new disposable workspace through the existing test fixture; tests
must not use a customer database, identity provider or procurement account.

## Acceptance boundary

These are automated checks against Playwright's Linux browser builds. They do
not accept installed Safari, real iOS/Android hardware, all operating systems,
touch interaction, browser zoom, actual screen-reader output, representative
user tasks or application-wide browser/accessibility behavior. They use the
synthetic reference system and create no customer-integration or production
acceptance.

The fixed eight-phase backend selection stays version 9 / 53 files. Workstream
delivery states, default accepted counts and production-readiness flags are
unchanged. Browser coverage is additional source verification.

[Keyboard review](QUOTATION_KEYBOARD_REVIEW.md) ·
[Walkthrough](QUOTATION_REVIEW_WALKTHROUGH.md) ·
[Remaining phases](REMAINING_DEVELOPMENT_PHASES.md)
