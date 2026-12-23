# Quotation review keyboard behavior

Single-quotation arithmetic and two-quotation comparison now move focus to their
result heading after a current valid response, including an arithmetic mismatch
or incompatible comparison. The heading is programmatically focusable and has
a visible outline. Its accessible description links to the source/value/approval
boundary below the result.

This makes a newly calculated outcome reachable without searching past the
entire form. Headings stay outside normal tab order; after reaching the result,
Tab continues to a named amount-table region or the next available control.
Amount tables have explicit row/column headers and a visible focus outline.
At narrow widths, their overflow scrolls inside the region rather than widening
the dialog. Focus the region and use the left/right arrow keys to read additional
columns, then Tab to continue. Editing values clears the old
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

## Narrow quotation layouts

Both quotation forms constrain nested fieldsets, legends and inputs to the
dialog width. Long entered labels and source text wrap. Arithmetic amounts keep
their decimal text intact inside a horizontal scroll region.

The [responsive browser cases](../backend/browser_tests/test_quotation_reflow.py)
exercise 320 px and 640 px viewports for single arithmetic, comparable quotes
and an incompatible quote's expanded arithmetic. They check that visible form
controls stay inside the dialog, amount regions expose row/column headers and
focus indicators, narrow tables scroll with ArrowRight, and Escape restores
the opening control. All six cases require zero synthetic purchases.

The [browser-engine matrix](QUOTATION_BROWSER_MATRIX.md) applies these same cases
to Chromium, Firefox and WebKit on Linux. These are viewport checks, rather than
mobile hardware or browser-zoom acceptance. Actual installed browsers/platforms,
touch, zoom/reflow and assistive technology review remain open.

## Verification and limits

The [connected browser tests](../backend/browser_tests/test_quotation_keyboard.py)
cover eight outcomes: single-quote matching/differing arithmetic; comparable and
currency-incompatible comparison; and both dialog types for Tab/Escape/return
and delayed-response focus protection. They use the real console/API and
disposable synthetic workspace. All new cases require zero synthetic purchases.

The focused workflow also retains the quotation export/offline round trips.
The fixed backend eight-phase selection remains version 9 / 53 files; these
keyboard cases are additional browser coverage.

This is a bounded accessibility implementation with an automated
[three-engine verification entry point](QUOTATION_BROWSER_MATRIX.md).
It is not WCAG conformance or completed accessibility acceptance. Actual
screen-reader announcements and reading order, other browsers/platforms,
representative keyboard tasks, contrast, zoom/reflow, responsive devices and
the rest of the application still need target review. The accessibility
workstream remains partial with no default acceptance.

[Quotation walkthrough](QUOTATION_REVIEW_WALKTHROUGH.md) ·
[Remaining phases](REMAINING_DEVELOPMENT_PHASES.md) ·
[Generated roadmap](PRODUCTION_ROADMAP.md)
