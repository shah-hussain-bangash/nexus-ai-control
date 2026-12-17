> **Historical release snapshot.** For the active candidate, use the [current release entry](RELEASE_CANDIDATE_2026_12_16.md) and [review map](PROCUREMENT_REVIEW_MAP_2026_12_17.md). Older uses of “current” below belong to their recorded revision/date. This annotation does not rerun, relabel or replace any earlier result or acceptance decision.

---

# Current procurement release evidence — uncertain-purchase warning

Assessed product **e2835acc22cedd68d0dd5addcfc11785fc08da57**, full tree **cb643b5871c9ed2a53bc13d821db45776c39bace**, schema 12 / console 0.16.2. Actual CI checkout **7fba6638e82ddb794257f024bade684b63bbb1bb** has the same tree. [CI 49247258094](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/49247258094) has **11 successful jobs**. [Immutable packet](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5714f9403df9ab403cd1fb74cd4a5f7b018e77cd/projects/nexus-ai-control/evidence/operator-warning-e2835ac-2026-12-14/README.md) retains seven verified archive hashes, all job source guards, raw JUnits, source/environment/local build/capture bindings, fresh SBOMs/scans and native/runtime image records. Later documentation commits are not new images.

[Review status and remaining gates](RELEASE_REVIEW_STATUS_2026_12_14_OPERATOR_WARNING.md) · [Operator behavior, exact contrast measurements and retained failures](acceptance/OPERATOR_RECONCILIATION_2026_12_14.md).

## Current observed results

Light warning heading/body 1.045734/1.747688:1 → 7.775176:1 at 320/1440; dark 9.382703/7.382803:1 remains. Final four role/recovery/contrast cases plus six retained close-icon/native controls pass locally, zero failures/errors/skips/warnings. Frontend 219 passes and production build passes with existing >500kB warning/dependencies reused. Functional-only initial four passes are not visual acceptance; baseline and wrong-selector intermediate each retain two passes/two failures. Final new CSS/probe bytes match the committed source. Eight individually inspected final captures and 14 assets have their own receipt.

Approver/auditor reconciliation controls are disabled and valid authenticated requests return 403 without changing action audit/business rows. Owner with operate recovers via UI/200; repeated verified reconciliation returns 409. Original fingerprint/audit IDs and exact stored MockBusiness result/call bytes remain; one attempt and one result/call. Reconciled event produces the verified UI style without a separate execution.verified audit event. No independent remote receiver/GET transport count or full five-checkpoint local rerun is claimed.

## Hosted regression results

| Report | Passed | Skipped |
| --- | ---: | ---: |
| postgresql-tests/postgresql-ci-results.xml | 2746 | 17 |
| postgresql-tests/postgresql-recovery-ci-results.xml | 24 | 0 |
| browser-tests/browser-results.xml | 86 | 0 |
| backend-tests-3.12/test-results.xml | 2765 | 22 |
| backend-tests-3.14/test-results.xml | 2765 | 22 |
| windows-local-tests/windows-local-results.xml | 22 | 1 |

Zero failures/errors. Node 22/24 each 219 passes are retained in exact successful job logs/source guards. Browser86 includes all four new cases. Exact skip names/reasons remain in raw JUnits and ci-completion.json; overlapping suites are not unique operations. Duplicate push49247249393 cancelled/excluded.

## Fresh images — both adoption HOLD

- **default** receipt `sha256:907c8e2fd9bce1e8526217b9e8400ac7243ba594dfccab3a72e8a8d804c5b95d`; config/manifest {"imageID": "sha256:f0acae439a79b458e17c0ed54750a33a4a81b6b7019af55408a9850a43436b3c", "manifestDigest": "sha256:ca5efb4885bf94a52ac412c28eb6ba0c064273ba9c65fec8ce4dc62a269967e6", "repoDigests": ["nexus-pilot-smoke@sha256:907c8e2fd9bce1e8526217b9e8400ac7243ba594dfccab3a72e8a8d804c5b95d"]}; findings {"High": 58, "Low": 14, "Medium": 68, "Negligible": 55}; scan 2026-12-14T08:48:10.350199823Z; scanner {"name": "grype", "version": "0.122.1"}; database {"schemaVersion": "v6.1.10", "built": "2026-12-14T06:33:18Z", "from": "https://grype.anchore.io/databases/v6/vulnerability-db_v6.1.10_2026-12-14T00:26:31Z_1797229998.tar.zst?checksum=sha256%3A934b2a8d3c38fa469767447e401aecb5860e99f94863c8513a009cea21f63bb1", "valid": true}.
- **experimental** receipt `sha256:97c3444c1feea1fdfe32a9f09f73f77456b27232e42bf5e47996c3cadfaccdf5`; config/manifest {"imageID": "sha256:d48725e3cbdf0bb635468b8297d66fa7915c2e9c98edc5d1616f68f268136577", "manifestDigest": "sha256:4c742bf84ec33be2a60e2035e0713c49ba885f0d2b3b08c0d6643bde48ed0e04", "repoDigests": ["nexus-candidate-ci@sha256:97c3444c1feea1fdfe32a9f09f73f77456b27232e42bf5e47996c3cadfaccdf5"]}; findings {"Low": 6, "Medium": 187}; scan 2026-12-14T08:47:45.165039443Z; scanner {"name": "grype", "version": "0.122.1"}; database {"schemaVersion": "v6.1.10", "from": "https://grype.anchore.io/databases/v6/vulnerability-db_v6.1.10_2026-12-14T00:26:31Z_1797229998.tar.zst?checksum=sha256%3A934b2a8d3c38fa469767447e401aecb5860e99f94863c8513a009cea21f63bb1", "built": "2026-12-14T06:33:18Z", "path": "/home/runner/work/_temp/nexus-candidate-image-evidence/private-scan-cache/6/vulnerability.db", "valid": true}.

Each image passes 21 governed checks; the experimental encrypted recovery report keeps its own scope. Raw scan/SBOM SHA-256, runtime dependencies and scanner/database/date are retained. The new database yields no added/removed stable advisory rows or package identities versus e15a012. No older scan proves these images, no supported remediation/applicability/native provenance verdict follows, and Critical-only policy success is not adoption. All findings OPEN; no suppression or accepted VEX/risk. Historical vendor/native/SQLite host and publisher limitations remain.

## Historical evidence and boundaries

[Prior e15a012 map](RELEASE_EVIDENCE_MAP_2026_12_14_RUNTIME_CLOSE.md) and [prior review ledger](RELEASE_REVIEW_STATUS_2026_12_14.md) retain actual source/date/scopes: fresh local setup, encrypted copies, UI worker replacement, native lifecycle, same-state restart, approved bursts and captures. They were not rerun by this CSS fix. [Actual AI outputs](acceptance/AI_REPLAY_ACCEPTANCE_2026_12_12.md) remain at 1d45433, with independent English–Arabic reference/answer review pending and no quality score. Runtime, requirements/lockfiles, schema, build scripts/workflows and infrastructure are unchanged; byte identity is not a new operational/model result or production SLO/RPO/RTO.

Both images HOLD. Qualified security/native/supported remediation, full manual accessibility, independent bilingual and authorized customer/IdP/managed-secret/cloud/production gates remain. PR115/116/118 ancestry and PR119 port stay preserved; recommend supersession after coherent review only. Testing stays archived with its NEXUS-only proposal in app docs; other-project drafts remain local. No primary schema upgrade, merge, paid resource or deployment; synthetic evidence is not production acceptance.

## Current-source document-answer fixture controls — 14 December

[Current-source document-answer fixture replay](acceptance/AI_FIXTURE_REPLAY_2026_12_14.md) passes 36 controls, six complete source/provider/API trace bindings and three offline tamper-rejection checks. Six canned dispatches, zero actual model calls and zero real network attempts; one existing TestClient warning. Authorized retrieval and missing/deleted-source application withholding are controls, not model grounding/citation/refusal/language quality. Artificial fixture usage 600/72 and raw timings are not model usage/latency. Historical six actual outputs and unfilled review worksheets remain at 1d45433; independent English–Arabic review stays pending, with no quality score or new CI/image/model run. Disposable state removed; both image holds and external gates remain.

## Current-source loopback HTTPS and stale-claim verification — 14 December

[Eight current-source local recovery cases](acceptance/LOOPBACK_HTTPS_RECOVERY_2026_12_14.md) pass with zero failures/errors/skips and one existing TestClient warning. The governed real loopback HTTPS case requires independent approval, rejects an untrusted CA, preserves a committed purchase after connection loss and recovers via one POST/one GET with original stored receiver bytes and action audit. Separate raw receiver contract deliberately uses three POSTs/one GET to check duplicate 200/conflict 409; it is not the recovery algorithm. Six unchanged in-process stale-worker cases force disposable row lease expiry and fence late success/timeout/rejection before/after reconciliation; they are not real-TLS or OS-crash tests. Suite 134.300s/runner 136.550s includes fixture/TLS/thread/SQL overhead,not latency/SLO/RPO/RTO. Certificates/private keys/state removed. No product/CI/image/model change or customer/production acceptance; both image holds and independent gates remain.

## Coherent release review handoff — 14 December

[Coherent candidate review handoff](RELEASE_REVIEW_HANDOFF_2026_12_14.md) records exact PR dependencies/overlaps, conditional older-PR dispositions, canonical PR119 guard/test preservation, clean original worker-file text compatibility, correctly scoped PR118/current CI and a pinned release manifest. This is a read-only review audit,not new product tests or merge/adoption authorization. Maintainer review is the next decision; both image holds and independent/external gates remain.

## Current default High vendor follow-up — 14 December

[Current default-image High vendor review](acceptance/DEFAULT_HIGH_VENDOR_REVIEW_2026_12_14.md) fetched/reparsed 17 official Debian tables and bound 58 High matches across 21 binary packages/7 source mappings to the existing e2835ac scan/SBOM. All matching version strings remain listed vulnerable; no selected Trixie fixed row. Only 10 rows have explicit sourceVersion; 48 use binary-version string fallback and 4 source-name fallbacks are util-linux. Target rows/policy unchanged versus 12 December ce64528,while 12 raw page hashes changed. APT candidates/new exact-image execution NOT_RUN; native applicability/provenance and supported remediation pending. No findings resolved/suppressed/accepted,no new build/scan/runtime or experimental vendor review; both images HOLD.

## Expired approval UI verification — 14 December

[Four current-source forced-expiry cases and one overlapping screenshot confirmation](acceptance/EXPIRED_APPROVAL_UI_2026_12_14.md) passed with zero failures/errors/skips/warnings,zero attempts/business calls and one expiry audit each. Four initial cases are not added to existing hosted totals. The former incomplete-capture interpretation is withdrawn by raw pixel comparison; original images retained; eight selected images have source/build receipts. Generic disabled controls lack requester next-step guidance: expired-outcome usability remains OPEN. No product/build/CI/image/model change or full accessibility/production acceptance.

[Correction to prior blank-panel interpretation](acceptance/REVIEW_PANEL_PIXEL_CORRECTION_2026_12_14.md): both stored review-panel pairs have identical RGB pixels. Prior product-rendering gate withdrawn; 12 local cases pass, 60 probe-local Pillow warnings retained. No product/image/CI/model or independent/production gate change.
