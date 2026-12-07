# Full-history unknown-outcome attention count

Local UI milestone, 7 December 2026. Source `5d901c3cc64c5fd4d7a1653213b698e5084d9977`, tree `28d27014ba21f3726934a416c6fbe8639e4d10ed`, extends `ee4d41eeeabd0376ddfc9f0c73fd6b04032e632e`. Tests/build ran before commit; the [receipt](evidence/overview-attention-2026-12-07/receipt.json) binds tested checkout bytes to committed source. No source publication, deployment or primary workspace/database change.

The overview hero and Attention & assurance panel previously counted unknown outcomes from the legacy latest 100-action list. An unresolved request older than that list was absent from the attention count. Both now use `overview.unknown`, which the server computes over the full authenticated workspace/environment history. The hero states this scope explicitly. Missing, nonnumeric, negative or unsafe-integer values display “Unknown outcome count unavailable”; a recorded zero displays zero. This prevents an older/incompatible or incomplete response being treated as an empty backlog.

The existing inspection links still open the execution ledger with all outcomes. Select **Outcome → Outcome unknown** to narrow its server-side pages and find an older request. This change does not add a deep link, automatic filter, new expiry/reconciliation action or business write. Counts describe the latest loaded overview response and refresh on the existing schedule/manual refresh; they are not a live guarantee or an instruction to retry an uncertain effect.

## Observed verification

208 frontend checks and the production build passed. Seven disposable loopback browser scenarios passed with zero failures/errors/skips: the six prior purchase/history/reference scenarios plus the new attention case. It creates one API-denied proposal and 110 storage-only denied clones, then converts the oldest original into a synthetic unknown display fixture. The actual recent 100 response contains no unknown request while the actual overview reports one. Both UI panels show one, the existing ledger filter finds the older request, and 390px layout has no horizontal overflow.

A controlled response removes the `unknown` field to verify the unavailable message; removing the mock and changing the storage fixture to failed verifies an actual zero. The new scenario records zero downstream effects and no browser page errors. This is display evidence, not a claim that the fixture's unknown state came from worker execution. The existing purchase scenarios separately exercise real synthetic uncertain-outcome handling and recovery.

Backend runtime is unchanged from `97f2faa`; its prior 244 checks and overview query measurements retain their original source scope and were not rerun. The frontend build still emits its existing bundle-size warning. The first seven-scenario browser run had one failure: the new exact-text locator expected a separate count element, while the browser snapshot showed the correct count inside the pending/unknown paragraph. Only that test selector was corrected to check the paragraph contents; the final same assertion and full seven-scenario suite passed. The earlier JUnit report is retained with its original test-version scope. Separately, an initial command redirection used a nonexistent log directory and prevented those commands starting; the corrected final frontend/build commands both exited 0.

![Full-history count](evidence/overview-attention-2026-12-07/attention-full-history.png)

![Older unknown in the filtered ledger](evidence/overview-attention-2026-12-07/attention-older-unknown-ledger.png)

![Missing server count](evidence/overview-attention-2026-12-07/attention-unavailable.png)

![Narrow-screen overview](evidence/overview-attention-2026-12-07/attention-mobile.png)

From frontend: `npm.cmd test` then `npm.cmd run build`. From backend with installed browser dependencies and trusted Chromium: `python -m pytest browser_tests -q --junitxml=attention-browser.xml`. The fixture uses fresh local databases, owned workers and synthetic credentials; never point it at an existing operator workspace. `NEXUS_BROWSER_EVIDENCE_DIR` saves screenshots and `NEXUS_TEST_CHROMIUM` can select installed trusted Chrome.

PostgreSQL remains not run under the prior Docker access denial. No expanded-access retry, hosted CI or external service was started. Exact intended integration-tree CI, PostgreSQL, independent security/native provenance, external business sandbox and deployment acceptance remain open. Earlier unnamed content-restriction checks remain pending/unverified. Companion changes are local drafts and the testing repository remains archived. [Backend aggregation evidence](OVERVIEW_AGGREGATION.md) and [request-reference lookup](HISTORY_REFERENCE_LOOKUP.md) keep their dated scopes.
