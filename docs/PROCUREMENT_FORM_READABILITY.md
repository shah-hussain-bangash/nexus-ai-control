# Readable procurement form and current candidate — 10 December 2026

> Publication update: [GitHub review record](GITHUB_PUBLICATION_2026_12_10.md). PR120 and security PR2 are published; earlier local-only statements retain their historical preparation scope. No merge or deployment.

**Tested source `41d8cc0580d4c5c979affde80019ffb9557bd1b2`, tree `d11b30ee64f3cad2e766535a18df97fea4495c46`, schema 12, console 0.16.2. Adoption HOLD.** [Receipt](evidence/purchase-labels-2026-12-10/receipt.json) · [Complete source identity inventory](evidence/purchase-labels-2026-12-10/source-manifest.json).

The final screenshot review of [submission recovery](PROCUREMENT_SUBMISSION_RECOVERY.md) exposed pale purchase-form labels on a white light-theme dialog. The label text is a span inside a label; the existing light-theme rule styled its parent, while a more specific span rule retained a pale dark-theme color. A scoped `.dialog .field > span` light-theme color now makes those labels readable.

## Observed results

219 frontend checks passed with no failures/skips; TypeScript and production build passed. 23 unique production-built browser scenarios passed, zero failures/errors/skips: all 19 previous procurement/recovery/history/header/focus scenarios plus four new purchase-label checks. Focused 4 is a repeated subset. Existing bundle-size warning remains.

The baseline four contrast cases produced two light-theme failures at 1.2074:1 and two dark-theme passes. The same tests now pass at 1440px and 390px in both themes. They measure every purchase form field label's computed text color against the actual dialog background, require ≥4.5:1, assert no dialog overflow/browser errors, and check zero synthetic receiver effects. This is a bounded computed-style contrast check, not complete accessibility or actual screen-reader acceptance.

| Theme / width | Minimum field-label contrast |
| --- | --- |
| light.1440 | 12.16:1 |
| dark.1440 | 17.39:1 |
| light.390 | 12.16:1 |
| dark.390 | 17.39:1 |

![Light desktop purchase form](evidence/purchase-labels-2026-12-10/purchase-labels-light-1440.png)

![Light narrow retained form after lost acknowledgement](evidence/purchase-labels-2026-12-10/submission-recovery-390.png)

Final-candidate sanitized captures of all browser journeys are retained beside the receipt. The full run repeats lost admission acknowledgement: unchanged key/body/ID, one action/one approval, one policy-required and one approval-required audit event each, zero receiver effects, and newer ledger navigation preserved after a deliberately held refresh. Admission recovery is distinct from the separately tested committed downstream purchase/lost-response scenario. No universal exactly-once claim.

## Source and release scope

The full browser run used a clean committed checkout. Frontend/build and focused 4 used the same final bytes before commit; the canonical source inventory binds the complete tracked non-documentation tree. Commands: serialized frontend Node tests, `npm run build`, and backend `python -m pytest browser_tests -q --junitxml=browser.xml`; focused selection `browser_tests/test_purchase_form_contrast.py`. Use trusted Chrome via `NEXUS_TEST_CHROMIUM`, disposable fixtures and `NEXUS_BROWSER_EVIDENCE_DIR` for captures. Numerical-library threads were limited to 1; V8 heap bounded to 1536MiB.

Backend runtime/tests, requirements and workflows remain identical to 1b8ea07's full 2,722 passes/31 skips; that backend suite was not rerun for these UI follow-ups. [Integrated candidate](PROCUREMENT_RELEASE_CANDIDATE_2026_12_10.md) retains the PR115/116/118/119 compatibility/disposition, schema 12, runtime/dependency and image reconciliation. Local runtime scope remains Python 3.14.8, SQLite 3.50.4, Node 24.21.0; Docker recipe Python 3.12.16 is separate. Direct backend pins and frontend lockfiles are unchanged. Dependencies were reused, not freshly installed; the earlier offline clean install failed cache access. No current image digest/build/SBOM/scan or exact-tree hosted CI is available. Older scans are historical and do not prove this source safe.

Current gates remain: approved Docker-capable runner and new image evidence; exact-tree CI/clean install; independent security/native-build provenance; original native failure cause; qualified bilingual labels/review; actual assistive technology/RTL/device checks; authorized customer identity, managed secrets, sandbox/cloud/deployment and representative load/recovery. No suppressions, invented risk acceptance, merge, deployment, paid resource, primary upgrade or credential/database/settings/service changes. Existing unnamed restricted checks remain unverified. Testing stays archived; only local NEXUS testing/security drafts were updated. Cloud/MLOps and System Design drafts are unchanged.

The current combined package is `nexus-procurement-readable-review.zip`; its JSON manifest identifies the later documentation/review commit and patch hash. It starts at recorded main 1497dbc and supersedes older combined packages; do not stack them. No remote state was rechecked during this UI follow-up. Before publication, reconcile current main/PR/CI state. Next required decision: authorize publication for review/hosted CI and identify an approved runner for current image evidence. Neither authorizes merge or deployment. Local synthetic acceptance is not production acceptance.
