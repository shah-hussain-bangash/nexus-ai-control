# Console footer version and snapshot scope

Local UI source `a72d74c1e263ad1be897a37cdf3048e049498d05`, tree `d1b313a84760a23ddefbebd0769d9e6dbec41920`, extends `6ff65914984ae813ddd6280b5b4e0d3cde70d1c0` on 7 December 2026. [Receipt and raw evidence](evidence/footer-metadata-2026-12-07/receipt.json) bind final UI bytes and distinguish the full selection from the final footer-only assertion recheck. No backend runtime change, publication or deployment.

The footer previously hardcoded “Engineering workspace v0.16.0” and labelled the overview response timestamp “Updated” on every page. It now shows **Console v0.16.2** from `frontend/package.json` and **Overview snapshot** with the response's full browser-local date/time. The semantic `time` element carries its UTC ISO value. This identifies the console package release, not an API release, Git revision or production/CI acceptance state.

A missing, nonnumeric, nonfinite, nonpositive or out-of-range timestamp shows **Overview snapshot unavailable**. The client does not invent a timestamp from its own clock. A retained snapshot still describes the last loaded overview if a later refresh fails; this footer is not a freshness claim for every view or live data. The metadata stays visible and wraps on 390px screens, overriding the old mobile rule that hid the footer's last span. Existing typography/theme colors and page data flows are retained.

## Observed verification

213 frontend checks and production build passed; the existing bundle-size warning remains. Eight browser scenarios passed with zero failures/errors/skips, including the new footer case and seven existing purchase/history/reference scenarios. Build completion preceded that full browser run. The final test-only strengthening verifies a visible unavailable->real-server recovery transition; the footer scenario was rerun alone and passed. That follow-up is the same unique footer scenario, not a ninth independent scenario. Its current test bytes are bound to the focused report; the preceding full selection exercised the same final UI bytes.

The footer case checks package version, fixed valid timestamp/ISO/local display, explicit overview wording while on the ledger, missing/string/overflow payloads with distinct visible transitions, real-API recovery, visible metadata after the sidebar closes at 390px, no horizontal overflow, no browser page errors and zero downstream effects. Timestamp overrides are controlled browser responses, not claims that the real API emits malformed values. API/account/workspace behavior is unchanged.

![Console version and scoped snapshot](evidence/footer-metadata-2026-12-07/footer-version-snapshot.png)

![Mobile metadata](evidence/footer-metadata-2026-12-07/footer-mobile.png)

![Unavailable overview timestamp](evidence/footer-metadata-2026-12-07/footer-unavailable.png)

The [integrated full regression](INTEGRATED_RETEST_2026_12_07.md) at 9cecca6 remains 2,715 backend passes/31 skips with both native modes and real worker identity passing. Backend runtime is unchanged and that full suite was not rerun for this UI-only change. Its older failure's cause remains unconfirmed; no native acceptance gate is closed here.

Reproduce from frontend with `npm.cmd test` and `npm.cmd run build`, then backend with trusted Chromium/browser requirements: `python -m pytest browser_tests -q --junitxml=browser-results.xml`. The focused recovery assertion is `python -m pytest browser_tests/test_workspace_footer.py -q`. Use disposable fixtures, not operator databases/settings. `NEXUS_BROWSER_EVIDENCE_DIR` saves screenshots and `NEXUS_TEST_CHROMIUM` selects trusted installed Chrome.

Hosted CI/platforms, PostgreSQL, independent security/native provenance, external business sandbox and deployment/load acceptance remain pending. Original primary data/credentials are untouched; its running revision remains unverified. Earlier restricted checks remain pending; no expanded-access retry/bypass. Companion updates remain local, testing stays archived and unrelated project/root ordering is preserved.
