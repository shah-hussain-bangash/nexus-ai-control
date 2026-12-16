# Default-image vendor findings and local access — 16 December

Assessed product **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, tree **64aa045abbedf0624efa37441db7382c0135002f**, schema **12** / console **0.16.2**. Default image receipt **sha256:7ee1d627749876813ab71bee07cfa3f093acf120b460e706785037712c06ef4b**; actual CI/image checkout **16869acc6e3b329f461dc1aab02c24a7fb3d3795**. Official vendor observations were retrieved on **16 December 2026, Asia/Dubai**. The source/image/scan/SBOM are unchanged from the 15 December review; the scan and scanner database remain dated 14 December. This is no new image, scan or native applicability verdict.

[Vendor tables and matches](https://github.com/shah-hussain-bangash/ai-security-governance/blob/8aab68e5c6b0af28fbf822a0d1b604672f91ae16/projects/nexus-ai-control/evidence/vendor-review-6a9e50b-2026-12-16/vendor-review.json) · [source/image/scan binding](https://github.com/shah-hussain-bangash/ai-security-governance/blob/8aab68e5c6b0af28fbf822a0d1b604672f91ae16/projects/nexus-ai-control/evidence/vendor-review-6a9e50b-2026-12-16/source-image-binding.json) · [15→16 December delta](https://github.com/shah-hussain-bangash/ai-security-governance/blob/8aab68e5c6b0af28fbf822a0d1b604672f91ae16/projects/nexus-ai-control/evidence/vendor-review-6a9e50b-2026-12-16/vendor-delta.json) · [58-row CSV](https://github.com/shah-hussain-bangash/ai-security-governance/blob/8aab68e5c6b0af28fbf822a0d1b604672f91ae16/projects/nexus-ai-control/evidence/vendor-review-6a9e50b-2026-12-16/high-match-review.csv) · [Docker access observations](https://github.com/shah-hussain-bangash/ai-security-governance/blob/8aab68e5c6b0af28fbf822a0d1b604672f91ae16/projects/nexus-ai-control/evidence/vendor-review-6a9e50b-2026-12-16/docker-access.json) · [offline verifier](https://github.com/shah-hussain-bangash/ai-security-governance/blob/8aab68e5c6b0af28fbf822a0d1b604672f91ae16/projects/nexus-ai-control/evidence/vendor-review-6a9e50b-2026-12-16/verify.py).

## Vendor findings and supported-fix scope

**17 official Debian pages returned HTTP 200 and parsed; zero selected fetches blocked/unmapped.** The frozen default scan's **58 High package/advisory matches** span **21 binary packages / 7 source mappings / 17 advisories**. All 58 comparison version strings remain listed vulnerable; no selected Trixie fixed row was found. Target rows and Trixie policy codes are unchanged versus 15 December; four raw HTML hashes changed. This is a review of the selected frozen High set, not discovery of new advisories outside that scan or review of other severities/experimental findings.

| Source mapping | High matches | Binary packages | Explicit sourceVersion | Binary-version fallback |
| --- | ---: | ---: | ---: | ---: |
| acl | 2 | 1 | 2 | 0 |
| gcc-14 | 6 | 3 | 0 | 6 |
| glibc | 4 | 2 | 0 | 4 |
| ncurses | 4 | 4 | 0 | 4 |
| perl | 3 | 1 | 0 | 3 |
| sqlite3 | 3 | 1 | 0 | 3 |
| util-linux | 36 | 9 | 8 | 28 |

Ten rows use explicit SBOM sourceVersion; 48 use exact binary-version string fallback and four source-name fallbacks concern util-linux. This is string comparison against source-package tables, not Debian version ordering, verified source/compiler/header/native provenance, input reachability or an exploitability verdict. Thirteen advisory pages list fixed labels in other suites; those are not verified installed/supported Trixie remediation. no-dsa/postponed policy is not a waiver. Example primary tables remain [SQLite CVE-2026-119373](https://security-tracker.debian.org/tracker/CVE-2026-119373) and [gcc-14 CVE-2026-95619](https://security-tracker.debian.org/tracker/CVE-2026-95619); all 17 URLs/timestamps/HTTP metadata and parsed factual rows are retained. Raw HTML stays local with hashes, without republishing advisory narratives.

## Docker access rechecked

The initial restricted-shell call denied Docker config/daemon-pipe access. A read-only retry outside that restriction succeeded: **Docker server 29.8.2**, platform **linux/x86_64**. No Docker service was started/restarted or configured. The earlier access observations remain historical; Docker is not described as permanently unavailable.

Three named lookups in the CLI's active context each returned No such image: the recorded default receipt 7ee1d627…, its separately recorded config 7852b7fc… and nexus-pilot-smoke@sha256:7ee1d627…. Full identifiers/exit codes are in docker-access.json. These failures are scoped to those identities in that context; no universal image-absence claim, other-context search, broad image inventory or experimental image lookup is made.

No image was pulled/built and no container started. Configured APT query and exact-image execution therefore remain **NOT_RUN** for this increment. This is an absent required identity at the observed lookup boundary, not continued daemon inaccessibility. No package, primary credentials/settings/schema/state or existing service was changed. Native/compiler/header and installed supported-fix verification remain pending.

## Frozen scanner and release evidence

Scan SHA256 **9635b45c9bfde618cfe8fd27d16a87e4230cc5137fbfe55ed0b0881770e69873**, SBOM SHA256 **88727208c6bcb0545d4a519c39ea702e96de777bf5c5fcd942b9b29ad5f12f4d**. Syft 1.57.2 / Grype 0.122.1 / database v6.1.10 built **2026-12-14T06:33:18Z**, database checksum **934b2a8d3c38fa469767447e401aecb5860e99f94863c8513a009cea21f63bb1**. Each image's receipt/config/manifest and exact scan timestamp remain in the source-image binding and original CI packet. No older-source scan is used as proof for new source; no scanner/database refresh occurred today.

Default **58 High /68 Medium /14 Low /55 Negligible**; experimental **187 Medium /6 Low**, a separate candidate. Both **HOLD**, all findings **OPEN**, risk acceptance null. No suppression, downgrade, accepted VEX/risk or finding closure. The selected 213-hash review catalog and original 15December vendor packet remain immutable; this separate nine-hash dated review does not amend them.

This increment ran vendor/source/hash/table audits and read-only Docker checks; no runtime/model/CI/build/scan campaign. Raw HTML reparse can be verified locally with --raw-vendor-pages; without those files, the public verifier explicitly reports that check NOT_RUN. Neither mode is independent attestation or qualified security acceptance. Independent English–Arabic review remains pending by user decision, along with full human accessibility, qualified security/native review, representative operations/key custody and authorized customer/real-IdP/managed-secret/cloud/production acceptance. Testing remains archived with its NEXUS-only proposal in app docs; Cloud/MLOps/System Design drafts stay local. No merge, primary upgrade, paid resource or deployment. Synthetic local/hosted and vendor consistency evidence is not production acceptance.

[Current handoff](../RELEASE_REVIEW_HANDOFF_2026_12_15.md) · [Frozen 15 December vendor review](DEFAULT_HIGH_VENDOR_REVIEW_2026_12_15.md).
