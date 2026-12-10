# Observed configuration and cached summaries

Local UI source `b6b4663f12249a5c94ae77315d6173a55057b92e`, tree `ca7c7eca134636f193bfc5a3f06aff048b46f2fc`, extends `ec42c98af6d43fdcd1a608047d56ccf9ddb21a67` on 10 December 2026. [Raw source and artifact receipt](evidence/configuration-status-2026-12-10/receipt.json). Relevant checks ran before committing on the working source. The full browser selection used the final UI; only three element screenshot captures were added afterward to the new browser case, which passed a focused rerun on its final bytes. That is twelve unique scenarios, not thirteen.

Previously, missing workspace settings could produce Local runtime, SSO Not configured and schema version 3 through display defaults. The sidebar always said Governance is active with a green dot. The pending-approval button could announce zero before the overview loaded. These were presentation defects: an unread response did not establish those facts.

The settings summary now waits for its first valid settings read and explicitly says configuration values and implementation boundaries have not loaded. Independent member/environment/secret-input controls retain their own reads and remain mounted. After loading, missing runtime, database, SSO boolean or positive integer schema fields show **Unavailable**. Data mode comes from the authenticated session's synthetic flag. The schema display is descriptive only; no migration is performed.

The sidebar now describes **Policy configuration**, its unavailable state or its cached state; the unconditional green dot and active-enforcement claim are removed. This reports loaded configuration, not proof of live enforcement. Settings and operations summary sections include nearby last-loaded/refresh-failed notices. Operations checks and maintenance counts wait for their first valid operations response instead of displaying default values. Previously loaded counts remain visible under the cache warning after a failed refresh.

The pending-approval button's accessible name and tooltip distinguish an unavailable count from a real zero, and mark cached counts after overview failure. Positive navigation badges carry the same explanatory tooltip. Navigation to pending review remains available even when the summary count is unavailable.

## Verification and captures

219 frontend tests and production build passed, zero test failures/skips; the existing bundle-size warning remains. Twelve browser scenarios passed with zero failures/errors/skips. The new case then passed a focused screenshot recheck after three element captures were added, with no further UI/assertion changes. Full 12 and focused 1 XML/logs are retained separately.

The new scenario uses disposable real API state and controlled read responses. Initial 503 settings/operations/overview responses show no configuration table or maintenance counts, an unavailable sidebar state and an unavailable approval count. On retry, real schema/SSO values are compared with the actual settings response. Another 503 retains explicitly cached settings and controlled operations counts 7/9. A final successful response omitting optional settings fields shows Unavailable rather than false defaults and clears failed-read warnings. No browser page errors or downstream effects occur in this case. The existing eleven scenarios also pass, including synthetic workflow, history/mobile, deadlines and response ordering. Controlled 503 responses, count overrides and field omissions are test stimuli, not claims about normal server output.

![Unread settings summary](evidence/configuration-status-2026-12-10/configuration-summary-unavailable.png)

![Missing optional fields are unavailable](evidence/configuration-status-2026-12-10/configuration-summary-missing-fields.png)

![Cached configuration status in the sidebar](evidence/configuration-status-2026-12-10/configuration-cached.png)

![Retained synthetic maintenance counts](evidence/configuration-status-2026-12-10/operations-cached-counts.png)

Element crops show the configuration/maintenance cards; full viewport captures retain surrounding warnings/sidebar. These are after-change captures. No new before-change outage run was performed; the prior behavior is established by the previous source. Earlier UI evidence remains in the [deadline record](WORKSPACE_READ_DEADLINES.md).

Reproduce with `npm.cmd test` and `npm.cmd run build` in frontend, then `python -m pytest browser_tests -q --junitxml=browser-results.xml` in backend. The focused case is `browser_tests/test_configuration_status.py`. Use disposable fixtures and trusted Chrome via `NEXUS_TEST_CHROMIUM`; `NEXUS_BROWSER_EVIDENCE_DIR` saves screenshots. Never point these fixtures at operator databases/accounts.

## Acceptance and remaining work

| Area | Observed status | Remaining dependency |
| --- | --- | --- |
| Summary presentation | Implemented; 219 frontend checks/build and 12 unique browser scenarios pass | Review source-bound evidence |
| Configuration meaning | Reports loaded/cached values only | Live enforcement health requires separate operational evidence |
| Backend | Runtime unchanged; historical [integrated retest](INTEGRATED_RETEST_2026_12_07.md) at 9cecca6 remains 2,715 passes/31 skips | Future integration-tree full regression |
| Native worker | Previous native/identity cases passed; original intermittent cause unconfirmed | Representative native acceptance and provenance |
| PostgreSQL | Not run after prior engine access denial; no approved endpoint | Approved disposable endpoint without broader-access retry |
| Hosted CI / deployment / external connector | Not accepted here; business workflow remains synthetic | Exact-tree CI, approved external sandbox and authorized deployment/load acceptance |
| Independent security and earlier restriction | Acceptance open; unnamed restricted checks pending/unverified | Permitted independent review; no bypass/inferred clearance |

Optional-field display guards are not full response schemas. Cached values may be stale. Independent account/runtime panels retain their existing behavior. [Deadline and cancellation limitations](WORKSPACE_READ_DEADLINES.md) remain unchanged. No primary database/schema/credential change, expanded access, push, PR, merge, deployment or cloud write. Companion updates remain local, testing stays archived and unrelated project ordering is preserved. Original primary running revision remains unverified.
