# Unknown-outcome attention shortcut

Local UI source `4adb5ace7a52b4ed84314e0165aebfdb550e6528`, tree `b412f3606539df29227db196f5ea7277c5350ebc`, extends `6f924159901cd3be139dd183e0b7591552594c80` on 7 December 2026. [Receipt](evidence/unknown-shortcut-2026-12-07/receipt.json) binds precommit test/build bytes to committed source. Local only; no primary workspace/database change or deployment.

Both the overview hero's **Inspect unknown outcomes** button and its unknown-outcome attention card now open `#executions?status=outcome_unknown`, with **Outcome unknown** selected in the bounded server-side ledger. The previous links opened all outcomes, requiring a second filter selection. The older unresolved request counted by the overview can now be inspected directly.

This is an entry shortcut: manual text/reference/outcome controls remain local to the view and do not rewrite the URL. Reloading or revisiting the shortcut reapplies its initial unknown filter. The ordinary sidebar ledger link opens all outcomes. A fresh accepted navigation entry resets the ledger's local page/search state; automatic data refresh does not create a navigation entry. Existing navigation guards decide whether the entry is applied. The fragment parser recognizes only one `status=outcome_unknown` value on the executions page; missing, duplicate and unsupported statuses seed all outcomes, and other pages ignore the shortcut. This is UI navigation, not authentication or a workspace/environment selector; existing server permissions and scope checks still apply.

## Observed verification

211 frontend checks passed, including three new route-parser cases covering the supported/encoded shortcut, normal/default routes and invalid/duplicate values. Production build passed, retaining the existing bundle-size warning. Seven disposable browser scenarios passed with zero failures/errors/skips. The extended attention scenario checks both overview entry buttons, the automatically selected filter, the older request outside the recent 100 cap, authenticated reload, browser back/forward and ordinary ledger navigation restoring all outcomes. Prior missing-versus-zero and 390px reflow checks remain. No browser page errors or downstream effects occurred in that attention case.

The display corpus is one API-denied proposal plus 110 newer storage-only denied clones, with the oldest original changed to a synthetic unknown fixture. It does not claim worker-produced uncertainty. Separate existing purchase scenarios retain their synthetic failure/recovery coverage. Backend runtime is unchanged from 97f2faa; earlier 244 backend checks and overview measurements keep their historical scope and were not rerun. No new latency or security acceptance is claimed.

![Unknown filter selected on entry](evidence/unknown-shortcut-2026-12-07/attention-older-unknown-ledger.png)

![Overview shortcut](evidence/unknown-shortcut-2026-12-07/attention-full-history.png)

Reproduce from frontend with `npm.cmd test` and `npm.cmd run build`, then from backend with browser dependencies/trusted Chromium using `python -m pytest browser_tests -q --junitxml=shortcut-browser.xml`. `NEXUS_BROWSER_EVIDENCE_DIR` captures images; `NEXUS_TEST_CHROMIUM` selects an installed trusted browser. Use disposable fixtures; never operator settings or an existing database.

PostgreSQL remains not run under the prior Docker access denial; no expanded-access retry or new hosted CI was attempted. Exact intended integration-tree CI, PostgreSQL, independent security/native provenance, external business sandbox and deployment acceptance remain open. Prior unnamed restricted checks remain pending/unverified. Companion updates stay local and testing stays archived. [Full-history count evidence](OVERVIEW_ATTENTION.md) and [backend aggregation](OVERVIEW_AGGREGATION.md) retain their own source scopes.
