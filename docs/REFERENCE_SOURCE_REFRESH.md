# Document write acknowledgement and source refresh

The broader browser suite exposed a timing race after source replacement:
the upload dialog closed after the successful content PUT, while the document
list/detail GETs were still pending. A fast reference-revision review could
therefore request a citation using the previous selected version. The server
correctly refused that stale read, leaving no passage available for review.

The document UI now separates write acknowledgement from source refresh:

- A successful write clears the selected document and prior search results.
- The existing dialog remains busy through the list and detail refresh, with
  **Write acknowledged. Refreshing indexed source details before review.**
- Only after that refresh attempt settles does the dialog close. If detail
  refresh fails, the committed write stays acknowledged and no source remains
  selected; the operator must select the source again.
- Successful deletion also advances the detail-read ticket before clearing the
  selected source. A successful GET delayed from before deletion cannot refill
  deleted content or re-enable review controls. Deletion still uses its existing
  version check; it does not withdraw historical reference metadata automatically.
- Detail reads have a monotonic request ticket and current-context check. A
  read started before mutation or superseded by another inspection cannot
  overwrite the later selected source or its error state.

The change does not retry a content write, replace an original idempotency key,
upgrade a recorded citation automatically, publish reference metadata, restore
withdrawn evidence or approve a workflow. A new reference revision still needs
an explicit current passage read, recipient selection and review confirmation.
Current-source checks and both independent approval gates remain in force.

## Verification

[Deterministic browser cases](../backend/browser_tests/test_reference_source_refresh.py)
hold a version-2 detail reply after successful replacement, simulate a failed
detail refresh after acknowledgement and deliver a pre-mutation version-1 reply
late. They require one content PUT, explicit version-2 passage review, unchanged
recorded reference revision and zero purchases. The deletion case captures a
successful version-1 GET, deletes the source through the UI, then delivers that
old reply. It requires the details and review controls to stay empty, the current
citation to return 404, unchanged historical metadata, one DELETE and zero
purchases.

The previously failing
[withdraw/replace/review/new-workflow lifecycle](../backend/browser_tests/test_reference_revision.py)
remains unchanged. It must continue refusing old workflow pins, then allow only
a fresh reviewed revision and two simulated independent approvals to reach one
verified synthetic purchase.

The [reference workflow](../.github/workflows/reference-handoff.yml) retains its
existing Linux/Windows/PostgreSQL backend cases and connected browser scope,
adding the three refresh cases and a delayed-reply deletion case. Read the
exact-head Actions results before claiming a pass. This synthetic UI repair does not accept native NAWA/customer
integration, representative document quality, consenting-human review or target
deployment.


## Reload readiness for original metadata recovery

The full browser run on PR #155 reached the new page during reload but timed
out waiting for the browser's global `load` event before checking recovery.
The logs do not identify which resource held that event open. The focused
reference run passed, so the full-run failure remains recorded separately.

The two existing later-revision recovery cases now wait for
`DOMContentLoaded` and the authenticated workspace navigation. A document-start
script registers an eager, test-only hidden image at DOMContentLoaded. Its image
request must be observed and the element must remain incomplete. Its response
stays deliberately pending through producer revocation, original-delivery recovery/retry,
receipt identity, exactly one revision and zero-purchase assertions. Both cases
require the document to remain in the `interactive` state until those checks
finish, then release the image.

The first fixture revision rewrote the intercepted HTML response to insert the
image. The focused run then timed out waiting for the image request in the
not-arrived case, although the full browser job passed. The logs do not explain
the missing request. The document-start fixture removes HTML interception,
conditional-header handling and response-length rewriting; the recovery and
pending-resource assertions remain required. Read the final source's CI result
before reporting this repair as verified.

This establishes the test's readiness condition without raising timeouts,
retrying the failed job, skipping recovery checks or changing application code.
It does not establish the original stalled resource or accept application-wide
performance, accessibility, customer integration or production deployment.
