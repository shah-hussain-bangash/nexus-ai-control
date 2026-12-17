# Procurement submission recovery — 10 December 2026

> Latest local UI and combined package: [Procurement form readability](PROCUREMENT_FORM_READABILITY.md), source 41d8cc0 with 23 browser passes. This report retains its original source/result scope.

Tested UI source `a08a15983609b552a1a3644f54fcc9cc05885549`; tree `6e1a78de7ed94ae823e5ad49fbf8dc7ed093b2f6`. [Receipt and artifact hashes](evidence/submission-recovery-2026-12-10/receipt.json).

The purchase form now explains recovery after a submission error: entered values remain available, an unchanged retry reuses its request key, edited values create a separate intent, and a page reload clears local retry state. Check Execution ledger before replacing an uncertain request. The existing inline error alert remains visible. This is guidance over the existing in-memory intent-key registry, not persistent recovery across reloads.

A second defect was reproduced: a successful acknowledgement closes the form and shows its reference before workspace refresh finishes; the later automatic route change could override a requester's newer choice of Execution ledger. Submission now captures the navigation generation and session context. Its delayed navigation/filter reset runs only if both still match. Ordinary successful auto-navigation remains available when the requester has not moved elsewhere.

## Observed checks

- 219 frontend checks passed, zero failed/skipped; TypeScript and production build passed. Existing bundle-size warning remains.
- 19 unique production-built browser scenarios passed, zero failures/errors/skips. The focused two are a repeated subset, not additional scenarios.
- At 1440px and 390px, native amount validation blocks an invalid amount without any submission. A real disposable API stores the valid USD 12,500 request before the browser loses its acknowledgement. Entered amount/purpose and recovery guidance remain visible; the unchanged retry sends the same key/body and returns the same action ID.
- API readback asserts exactly one stored action, one approval, one `policy.require_approval` audit event and one `approval.required` audit event. The worker is stopped and actual synthetic receiver effects remain zero. Browser page errors and horizontal dialog overflow are absent.
- The test deliberately holds the overview refresh, navigates to Execution ledger, releases that response, and asserts the ledger remains selected with the original request visible.

This tests lost admission acknowledgement, not a committed downstream purchase with a lost response. The latter retains the separate [integrated procurement recovery evidence](PROCUREMENT_RELEASE_CANDIDATE_2026_12_10.md). Neither establishes universal exactly-once execution.

## Retained failures

The original two cases failed because recovery guidance was absent. The first guidance run then failed because the test sought an action reference inside approval cards; that selector was corrected to the ledger. The next two failures exposed late automatic navigation. A deterministic held-refresh baseline reproduced two failures after release of the held response. All original reports and earlier test versions are retained beside the receipt. The final focused two and full nineteen passed; assertions and deadlines were retained.

![Retained form and recovery guidance on desktop](evidence/submission-recovery-2026-12-10/submission-recovery-1440.png)

![Retained form and recovery guidance at narrow width](evidence/submission-recovery-2026-12-10/submission-recovery-390.png)

## Reproduction and limits

Run serialized frontend tests and `npm run build` in frontend, then `python -m pytest browser_tests -q --junitxml=browser.xml` in backend with trusted installed Chrome and disposable fixture state. Focused selection: `browser_tests/test_submission_recovery.py`. Set `NEXUS_TEST_CHROMIUM` and `NEXUS_BROWSER_EVIDENCE_DIR` for the browser and sanitized captures. Numerical-library threads were limited to one; frontend V8 heap was bounded to 1536MiB.

Backend runtime, backend/tests, pinned requirements and workflows are unchanged from `1b8ea07dda765fe624620be0d5f3fc0a37369643`, whose full run passed 2,722 with 31 skips. That full backend suite was not rerun for this UI/browser follow-up. Earlier model, load, backup/restore and receiver-reconciliation measurements keep their original source scopes.

Exact-tree hosted CI, integrated image build/SBOM/scan/digest, independent security/native provenance, qualified bilingual review, actual screen-reader/RTL/device testing and customer identity/secrets/cloud/deployment acceptance remain pending. Current image adoption stays on HOLD; no findings were suppressed and no risk acceptance invented. Previously restricted unnamed checks remain unverified. No primary schema upgrade, merge, publication or deployment. Only local NEXUS testing/security drafts are updated; testing remains archived and Cloud/MLOps/System Design drafts are unchanged.

The next release decision is whether to authorize a fresh remote-state reconciliation and publication of this combined candidate for hosted CI/review, plus an approved runner for image evidence. This local synthetic acceptance is not production acceptance.
