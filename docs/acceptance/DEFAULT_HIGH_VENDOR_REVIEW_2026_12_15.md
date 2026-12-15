# Current default image — fresh vendor status

Assessed product **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, full tree **64aa045abbedf0624efa37441db7382c0135002f**, schema **12** / console **0.16.2**. Current default image receipt **sha256:7ee1d627749876813ab71bee07cfa3f093acf120b460e706785037712c06ef4b**, actual image checkout **16869acc6e3b329f461dc1aab02c24a7fb3d3795**. Vendor tables were retrieved for **15 December 2026, Asia/Dubai**; retrieval UTC times, response hashes and HTTP metadata are retained. This is fresh vendor evidence joined to the current image's frozen 14 December scan, not a new image build, scan, scanner-database refresh, runtime/native reproduction or adoption.

## Selected default High findings

All **17 official Debian tracker pages returned HTTP 200 and parsed**, zero selected fetches blocked/unmapped. The scan's **58 High package/advisory matches** join to **21 binary packages / 7 source-package mappings / 17 distinct advisory IDs**. All 58 matching version strings remain listed vulnerable;**zero fixed Trixie rows** are reported for these selected mappings. All findings remain **OPEN**, both images **HOLD**. No suppression, severity downgrade, accepted VEX/risk or finding closure is supplied.

| Source mapping | High matches | Binary packages | Explicit sourceVersion rows | Binary-version fallback rows |
| --- | ---: | ---: | ---: | ---: |
| acl | 2 | 1 | 2 | 0 |
| gcc-14 | 6 | 3 | 0 | 6 |
| glibc | 4 | 2 | 0 | 4 |
| ncurses | 4 | 4 | 0 | 4 |
| perl | 3 | 1 | 0 | 3 |
| sqlite3 | 3 | 1 | 0 | 3 |
| util-linux | 36 | 9 | 8 | 28 |

Only **10** rows have explicit SBOM sourceVersion;**48** compare the exact binary-version string as fallback. Four source-name fallbacks are for util-linux. This is string equality against vendor source-package tables, not Debian version ordering, independent source-to-binary provenance, native input reachability or proof of exploitability/unreachability. SBOM artifact IDs, package versions, mapping basis and each comparison are retained in JSON/CSV.

**13** advisory pages have selected other-suite rows labelled fixed. They are not verified supported Trixie updates for this image; fixed labels can encode not-affected rather than a patch. Vendor no-dsa/postponed markers do not waive scanner findings. No alternative base, other-suite install, native rebuild or unsupported package mixing is proposed or performed here.

Direct primary examples: [SQLite CVE-2026-119373](https://security-tracker.debian.org/tracker/CVE-2026-119373) still lists Trixie 3.46.1-7+deb13u2 vulnerable while different suites have fixed rows;[GCC14 CVE-2026-95619](https://security-tracker.debian.org/tracker/CVE-2026-95619) lists selected Trixie 14.2.0-19 vulnerable. These examples do not replace the 17-source evidence set or establish native applicability. Public records contain factual rows/source URLs only; full advisory HTML stays local, no reproduction payload or advisory narrative is published.

## Comparison and exact image binding

Compared with the **14 December e2835ac** vendor review, selected Trixie rows and policy markers have **zero changes**;**12 raw HTML response hashes changed**. A changed page hash is not a target-suite fix. The older source/image/scan identity remains separate:907c8e2f…/74e1e0fb… versus current 7ee1d627…/9635b45c…. Current 58 rows were freshly joined to the current scan/SBOM; the older scan is not carried forward as proof for 6a9e50b.

Default config **sha256:7852b7fc419b1fc80f29d1b68208e8808a86898e20bb0a2be5f6b5e621521232**, manifest **sha256:f34ae924cc36f606aaa008170fa2197549b993d2915bb47fffc6dba3cd4b9f19**. Scan captured **2026-12-14T11:40:15.583756406Z**, SHA-256 **9635b45c9bfde618cfe8fd27d16a87e4230cc5137fbfe55ed0b0881770e69873**; SBOM SHA-256 **88727208c6bcb0545d4a519c39ea702e96de777bf5c5fcd942b9b29ad5f12f4d**. Syft **1.57.2**, Grype **0.122.1**, DB **v6.1.10** built **2026-12-14T06:33:18Z**, archive checksum **934b2a8d3c38fa469767447e401aecb5860e99f94863c8513a009cea21f63bb1**. Exact archive URL and native-facts hash are retained. Frozen scan counts remain **58 High /68 Medium /14 Low /55 Negligible**. This 15December review does not claim a 15December scanner/database update or coverage of new advisories outside that frozen scan.

Experimental receipt **sha256:e28d85bcdb587bc15147fdd7f472dde6a07acf2a9f32de857f60db72c079ab94**,**187 Medium /6 Low**, remains separately bound to the same product's own scan/native records and **HOLD**. Its vendor findings were **NOT REVIEWED THIS INCREMENT**. No transfer from the default High review to experimental applicability or adoption is inferred.

## Unperformed checks and required decisions

| Check | Current scope |
| --- | --- |
| Configured-image APT candidates | **NOT_RUN**:public vendor tables are not apt-cache output or verified installable updates |
| New exact-image execution | **NOT_RUN**:no new Docker access/pull/start/build or package installation |
| Local image availability | **NOT_DETERMINED_THIS_INCREMENT**:no absence claim; historical lookup/access observations retain dates/scopes |
| Native applicability/provenance | **PENDING**:retained native facts are not independent source/compiler/header/binary or input-reachability proof |
| Supported remediation | No selected Trixie fixed row identified; qualified supported-remediation/security/native review still required |
| Default/experimental adoption | **HOLD/HOLD**, all findings OPEN, no accepted risk |

The public verifier recomputes 58 scan/SBOM/version/table bindings offline. With --raw-vendor-pages pointing to the task-owned capture directory it additionally verifies/reparses all 17 stored HTML responses; without it, raw-HTML verification is explicitly NOT_RUN. Local validation passed for all 17 responses, eight packet file hashes and 58 joins. Hashes are consistency evidence, not independent attestation. No runtime test was run or failed/skipped here; pytest pass/fail/skip counts do not apply to this document/data audit. No CVE reproduction or malformed-input probe occurred.

All five product/build subtrees, dependencies, current 14-asset build and existing CI 49277467252 remain unchanged. Earlier keyboard/AI/TLS/setup/backup/restart/load records keep their executed source/protocols; no totals or scan results are relabelled. Independent English–Arabic reference/answer review stays PENDING by user decision, no new model calls/labels/scores. Full human/AT accessibility, qualified security/native/supported remediation, representative operations and authorized customer/real-IdP/managed-secret/cloud/production acceptance remain pending.

Next decision remains maintainer scope/preservation review of coherent draft PR120; older-PR supersession remains conditional, no PR merged/closed. Both app/security reviews stay draft. Testing remains archived with NEXUS-only proposal in app docs; Cloud/MLOps/System Design drafts local. Primary workspace/schema/state/settings/credentials/services preserved. No primary upgrade, paid resource or deployment. Vendor-table review and synthetic checks are not production acceptance.

[Immutable factual evidence and offline verifier](https://github.com/shah-hussain-bangash/ai-security-governance/tree/5ef478acb4c624f7747272bdf9f829e1fdf5c301/projects/nexus-ai-control/evidence/vendor-review-6a9e50b-2026-12-15) · [Current source/CI/image map](../RELEASE_EVIDENCE_MAP_2026_12_14_APPROVAL_EXPIRY.md).
