# Quotation review keyboard behavior

Single-quotation arithmetic and two-quotation comparison now move focus to their
result heading after a current valid response, including an arithmetic mismatch
or incompatible comparison. The heading is programmatically focusable and has
a visible outline. Its accessible description links to the source/value/approval
boundary below the result.

This makes a newly calculated outcome reachable without searching past the
entire form. Headings stay outside normal tab order; after reaching the result,
Tab continues to its next available control. Editing values clears the old
result and still requires renewed confirmation before another calculation.
Existing error alerts and download status messages retain their roles.

| Keyboard action | Behavior |
| --- | --- |
| Focus an enabled calculation button and press Enter. | Submit the reviewed input; focus the new outcome heading once the current response is accepted. |
| Press Tab from the focused result heading. | Continue through controls within the open native dialog. |
| At the close button, press Shift+Tab and then Tab. | Move through the native dialog's end/start boundary. |
| Press Escape. | Close the dialog and return focus to the control that opened it. |
| Close with Escape while a response is delayed. | The late reply cannot reopen the dialog, display a result or steal restored focus. |
| Export a displayed result. | Existing private-export behavior remains; a status message reports the completed download. |

The change uses the existing native `dialog` and close lifecycle, with React
refs for the result heading and generated IDs for its description. It does not
add a second focus trap or new keyboard shortcuts.

## Verification and limits

The [connected Chromium tests](../backend/browser_tests/test_quotation_keyboard.py)
cover eight outcomes: single-quote matching/differing arithmetic; comparable and
currency-incompatible comparison; and both dialog types for Tab/Escape/return
and delayed-response focus protection. They use the real console/API and
disposable synthetic workspace. All new cases require zero synthetic purchases.

The focused workflow also retains the quotation export/offline round trips.
The fixed backend eight-phase selection remains version 9 / 53 files; these
keyboard cases are additional browser coverage.

This is a bounded accessibility implementation and automated Chromium check.
It is not WCAG conformance or completed accessibility acceptance. Actual
screen-reader announcements and reading order, other browsers/platforms,
representative keyboard tasks, contrast, zoom/reflow, responsive devices and
the rest of the application still need target review. The accessibility
workstream remains partial with no default acceptance.

[Quotation walkthrough](QUOTATION_REVIEW_WALKTHROUGH.md) ·
[Remaining phases](REMAINING_DEVELOPMENT_PHASES.md) ·
[Generated roadmap](PRODUCTION_ROADMAP.md)
