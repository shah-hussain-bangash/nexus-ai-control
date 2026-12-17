# Default-image High findings — current vendor evidence

Assessed product **e2835acc22cedd68d0dd5addcfc11785fc08da57**, tree **cb643b5871c9ed2a53bc13d821db45776c39bace**, schema 12 / console 0.16.2. This is a fresh public vendor-table review of the immutable **14 December** default-image scan/SBOM, not a new build, scan/database refresh, runtime test or applicability verdict. [Exact source/image/scanner/date binding](https://github.com/shah-hussain-bangash/ai-security-governance/blob/1f27ec23358bebb6b09796100d792e44593a22ef/projects/nexus-ai-control/evidence/vendor-review-e2835ac-2026-12-14/source-image-binding.json) · [all row observations](https://github.com/shah-hussain-bangash/ai-security-governance/blob/1f27ec23358bebb6b09796100d792e44593a22ef/projects/nexus-ai-control/evidence/vendor-review-e2835ac-2026-12-14/vendor-review.json) · [sortable High match review](https://github.com/shah-hussain-bangash/ai-security-governance/blob/1f27ec23358bebb6b09796100d792e44593a22ef/projects/nexus-ai-control/evidence/vendor-review-e2835ac-2026-12-14/high-match-review.csv) · [dated comparison](https://github.com/shah-hussain-bangash/ai-security-governance/blob/1f27ec23358bebb6b09796100d792e44593a22ef/projects/nexus-ai-control/evidence/vendor-review-e2835ac-2026-12-14/vendor-delta.json) · [offline verifier](https://github.com/shah-hussain-bangash/ai-security-governance/blob/1f27ec23358bebb6b09796100d792e44593a22ef/projects/nexus-ai-control/evidence/vendor-review-e2835ac-2026-12-14/verify.py).

## Observed vendor status

**17 official Debian pages returned HTTP 200 and parsed; zero blocked/unmapped pages.** All **58 High package/advisory matches** across **21 binary packages / 7 source mappings** retain matching version strings listed vulnerable. No fixed Trixie row is reported for the selected source/advisory mappings in the retrieved tables. All 58 dispositions remain **OPEN**; no finding is resolved, suppressed, downgraded or risk-accepted by this review. These are 58 matches, not 58 unique vulnerabilities or affected functions; 17 advisory IDs overlap across packages.

| Source mapping | High match rows | Binary packages | Advisory IDs | Explicit sourceVersion / binary-string fallback rows |
| --- | ---: | ---: | ---: | ---: |
| acl | 2 | 1 | 2 | 2 / 0 |
| gcc-14 | 6 | 3 | 2 | 0 / 6 |
| glibc | 4 | 2 | 2 | 0 / 4 |
| ncurses | 4 | 4 | 1 | 0 / 4 |
| perl | 3 | 1 | 3 | 0 / 3 |
| sqlite3 | 3 | 1 | 3 | 0 / 3 |
| util-linux | 36 | 9 | 4 | 8 / 28 |

Only **10** match rows have explicit SBOM sourceVersion; **48** compare exact binary-version strings, without Debian version ordering or independent source-build proof. Four source-name mappings use binary-name fallback, all util-linux rows. An exact string match is factual correlation, not a complete installed-source/binary/compiler/header provenance or applicability judgment.

The current [SQLite status table](https://security-tracker.debian.org/tracker/CVE-2026-119373), [GCC14 status table](https://security-tracker.debian.org/tracker/CVE-2026-95619) and [Perl status table](https://security-tracker.debian.org/tracker/CVE-2026-9538) illustrate the selected Trixie versions listed vulnerable. Thirteen advisory pages also have table rows labelled fixed for selected mappings in other suites; those rows do not establish an available/supported update for this Trixie image. A vendor fixed label can also encode a not-affected release rather than a shipped patch; source notes and suite must be reviewed before interpreting it as remediation. Vendor no-dsa/postponed policy is not a downgrade of scanner severity or organizational risk acceptance.

Compared with the **12 December ce64528** vendor snapshot, selected Trixie rows and policy codes have **zero changes**, while **12** raw HTML hashes changed. Changes elsewhere on a page do not prove a target-suite fix. The old/new vendor observations and old/new image/scan identities remain separate; older results are not transferred as new source proof. Official URLs, retrieval UTC times, response hashes and ETag/Last-Modified when supplied are retained. Full response HTML is retained locally; the public packet contains factual parsed rows/source links/hashes and no advisory narrative or reproduction payload.

## Immutable image evidence

Default receipt **sha256:907c8e2fd9bce1e8526217b9e8400ac7243ba594dfccab3a72e8a8d804c5b95d**, config **sha256:f0acae439a79b458e17c0ed54750a33a4a81b6b7019af55408a9850a43436b3c**, manifest **sha256:ca5efb4885bf94a52ac412c28eb6ba0c064273ba9c65fec8ce4dc62a269967e6**. Scan **2026-12-14T08:48:10.350199823Z**, SHA-256 **74e1e0fbc9dae3bf48846e9729ecd11bcb2b3259808d447ae97692dc2d8c7dd9**; SBOM SHA-256 **962ac8c8e4ddbac6d683372bb5af487b670715b19ce252b9415773ade6225945**. Syft **1.57.2**, Grype **0.122.1**, database **v6.1.10** built **2026-12-14T06:33:18Z**, archive checksum **934b2a8d3c38fa469767447e401aecb5860e99f94863c8513a009cea21f63bb1**. Exact archive URL and retained native facts hash remain in the binding. Counts remain **58 High / 68 Medium / 14 Low / 55 Negligible**. A passing Critical-only policy does not grant adoption.

Experimental receipt **sha256:97c3444c1feea1fdfe32a9f09f73f77456b27232e42bf5e47996c3cadfaccdf5**, **187 Medium / 6 Low**, retains its separate source/scan/native/provenance scope and **HOLD**. No experimental vendor review occurred here. This review is bounded to the default scan's frozen High set; it is not coverage of other severities or advisories outside that scan.

## Unperformed checks and required decision

| Check | Status / meaning |
| --- | --- |
| Configured image APT candidates | NOT_RUN: public tracker tables are not an exact-image apt-cache result or a verified installable upgrade |
| New exact-image execution / local availability | NOT_RUN / NOT_DETERMINED_THIS_INCREMENT: no new Docker access, image pull/build/container start, package install or image-absence claim |
| Native applicability / build provenance | PENDING: no malformed-input/CVE reproduction, loaded-symbol/input reachability, compiler/header/source-to-binary or independent publisher verdict |
| Supported remediation | No target-suite fixed row identified in this selected review; no supported installed Trixie upgrade verified. Qualified security/native and supported-remediation review remains required |
| Default / experimental adoption | HOLD / HOLD; all findings remain OPEN and risk acceptance remains null |

Historical Docker access-denied and identifier-lookup records keep their original dates and outcomes; they are not a fresh failed check, universal access prohibition or proof an image is absent. Retained CI non-root/capability/SQLite/native facts are observations, not general native unreachability or accepted VEX. This increment does not select an alternative base, mix suites, rebuild native libraries or invent a remediation/waiver.

The verifier recomputes exact scan/SBOM/source mappings and table bindings offline. With --raw-vendor-pages pointing to the task-owned local capture directory it additionally verifies/reparses all 17 response hashes/tables; without that input it explicitly reports raw HTML verification NOT_RUN. No network or runtime test is performed by the verifier. Hashes are consistency evidence, not independent attestation. All product/build subtrees and existing CI 49247258094 remain unchanged; no test totals are added.

Both PRs stay draft; older PR dispositions remain conditional on coherent candidate review. Independent English–Arabic reference/answer review stays PENDING by user decision, along with full accessibility, qualified security/native provenance and authorized customer/real-IdP/managed-secret/cloud/production acceptance. Testing stays archived with its NEXUS-only proposal in app docs; Cloud/MLOps/System Design drafts stay local. Primary installation/schema/state/settings/credentials/services and main branches are preserved. No merge, primary upgrade, paid resource or deployment. Vendor-table review and synthetic local checks are not production acceptance.

[Current source,CI and image map](../RELEASE_EVIDENCE_MAP_2026_12_14_OPERATOR_WARNING.md) · [Release review handoff](../RELEASE_REVIEW_HANDOFF_2026_12_14.md).
