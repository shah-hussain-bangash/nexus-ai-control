# Medium findings and dependency review — 4 December 2026

**Local review only; candidate adoption remains HOLD.**

A later [runtime build-tool boundary review](../minimal-runtime-2026-12-04/README.md) removes installation components in a new local image, reruns192 actual-image auth cases and recovery, and reports237 Medium matches. The results below remain historical to their own image/revisions. Dependency implementation revision `7d33b9bca886142e830fec5dbf55988421380aa6`; corrected verification revision `c4e5891882906d39c8933a45ad5936405afc5c30`. Candidate image `sha256:c4e5706b676cee8027f5a96d7cb1e0c4bf5300bb37cff997e292db9a5542a569`; recipe SHA256 `f5f80a2a2ea44295c2c9d9f3f2b07ebf5147f342f2e860fa514168988fbef7f5`. These local commits are not published or merged. Public PR115 remains unmerged atc0dd930. Existing-account data/settings/credentials and the default installation were not changed.

## Implemented dependency fix

The pinned PyJWT dependency changes from2.14.0 to2.15.0, the maintainer fix for [pre-verification parser error handling](https://github.com/jpadilla/pyjwt/security/advisories/GHSA-42vr-xj54-vc7v) and [inconsistent OKP public/private key identity](https://github.com/jpadilla/pyjwt/security/advisories/GHSA-x33g-cr3x-6449). [Four regression cases](../../../backend/tests/test_pyjwt_security_regressions.py) use generated synthetic keys/tokens. On the unchanged2.14.0 verification environment, three cases fail and the parser-compatibility control passes. With2.15.0, all four pass.

The parser conversion case deliberately injects RecursionError at payload parsing; this is a controlled failure-path test, not proof of a natural remote trigger on every Python build. A separate bounded-payload case follows the interpreter's actual parser behavior. Valid matching Ed25519/Ed448 JWKs round-trip, while mismatched pairs must be rejected. Source inspection finds explicit RS256/HS256 verification in NEXUS JWT consumers; no direct DPoP/OKP importer or disabled-signature/PyJWKClient payload parsing call was found in the inspected app modules. The library defects are not relabelled as proven exposed NEXUS exploits.

## Checks actually run

| Environment or check | Observed result |
|---|---|
| Windows CPython3.14.8, isolated PyJWT2.15 target, nine existing/new auth files |192 passed;0 failed/errors/skips|
| Candidate Linux CPython3.14.4, derived test-only layer with pytest9.2.0 |192 passed;0 failed/errors/skips|
| Actual runtime image governed API probe |21 passed;owned cleanup verified|
| Actual runtime native compatibility |NumPy, PDFium/Pillow rendering and cryptography roundtrip passed|
| Actual runtime in-process encrypted recovery/API drill |39 checks passed|
| Networked synthetic restore/restart/authorization |24 fixture and55 runtime checks passed;schema12;owned resources removed and port closed|

The derived Linux test image's RootFS prefix was checked against the exact runtime image; only a test layer adds pytest/tests. It is not the runtime scan target. The image carries the dependency implementation revision; corrected tests are at the later verification revision, with runtime modules/requirements unchanged between those revisions. Elapsed times, exact files, dependency wheel hash, source/module/recipe hashes and cleanup records are in [verification.json](verification.json). Overlapping checks and cross-platform runs are not summed as unique coverage.

From an isolated backend with reviewed dependencies installed:

```text
python -m pytest tests/test_pyjwt_security_regressions.py tests/test_control_plane.py tests/test_oidc_security.py tests/test_session_context.py tests/test_runtime_context.py tests/test_environment_membership.py tests/test_core_environment_context.py tests/test_completion_history.py tests/test_inference_environment_context.py -q
```

Candidate builds now require `--build-arg NEXUS_SOURCE_REVISION=<checked-out-source-sha>` with `-f infra/candidates/ubuntu2604.Dockerfile`. This supplies review provenance; rebuilding mutable package repositories later requires a fresh image/scan receipt. The bounded local assessment helpers/receipts remain in the `nexus-medium-review-20261204` run directory. They are assessment artifacts, not new supported application commands.

## All290 original Medium matches accounted for

[Per-match dispositions](dispositions.json) preserve every original advisory/package/version and next action. The same pinned Linux Syft1.57.2, Grype0.122.1 and database built2026-12-04T06:21:49Z were reused. Multiset comparison confirms exactly two removed Medium rows, both PyJWT; all other Medium advisory/package/version rows are unchanged. Current raw scan:0 Critical,0 High,288 Medium and9 Low, with148 catalog entries. No custom finding exclusion, VEX waiver or severity edit was added.

- **2 dependency findings fixed in the isolated candidate** and absent from the new scan. Existing-account/default/PR115 images are unchanged.
- **6 installed vendor fixes with scanner disagreement:** two OpenSSL advisories across three packages. Vendor release status, page hash and native dpkg comparison bind the installed fixed versions; raw Medium matches remain.
- **282 matches remain open:** four vendor-listed fixes not installed,259 vendor/runtime reviews open,18 installation-tool exposure reviews open, and one embedded Go stdlib match in the base's pebble binary. These are review decisions, not accepted risks. Some Ubuntu-listed fixes mention Pro availability; no paid service or entitlement was enabled.

Vendor fetches succeeded for67 of95 unique CVE pages.28 requests timed out or returned gateway errors; their rows remain explicitly unverified. Source-package status alone does not establish applicability. One certificate-denylist signal, [CVE-2026-115557](https://ubuntu.com/security/CVE-2026-115557), has a vendor-listed CVSS4 score9.4 while the feed/vendor priority is Medium and Python3.14 status needs evaluation. Keep the raw scanner severity, but prioritize the unresolved applicability/remediation review. Zero scanner Critical matches is not proof of zero Critical-class risk.

## Native build evidence and PBDS gap

Forty installed native binaries across NumPy, PDFium, cryptography and psycopg-binary matched their installed unsigned RECORD hashes. Exact relative paths/hashes and wheel tags are retained. NumPy self-reports GCC14.2.1; PDFium self-reports153.0.7999.0. This is installed-file consistency and self-reported build metadata, not authenticated release/build provenance. It does not identify exact transitive source, compiler headers, flags or PBDS template use. Replacing the OS shared library does not establish that native consumers embedded the corrected header implementation. PBDS applicability remains unverified.

## Failures, skips and decision

The first new parser test wrongly assumed bounded nesting must be rejected on this interpreter. Its failed report is retained separately; the corrected test distinguishes real parser behavior from controlled exception conversion. The first test-only Dockerfile referenced a local image ID as a repository; a verified local tag and RootFS-prefix check corrected that harness issue. A Windows default-decoder failure in the SBOM reader was corrected to explicit UTF-8. No failed attempt is presented as a pass. Existing TestClient/httpx deprecation remains a warning.

Full candidate backend/frontend/hosted CI and fresh default Debian/Python3.12 validation of the new dependency pin have **not** run. No real Keycloak/customer connector/live provider, sustained workload, production cutover or organizational risk acceptance is asserted by these checks. Candidate adoption remains HOLD.

Next: assess multi-stage removal of installation-only packages; obtain missing vendor status and prioritize runtime Python/OpenSSL review; establish native-wheel PBDS source/build applicability; run the full supported-version regression/CI before adoption. No merges, workspace upgrade, cloud deployment or paid provisioning. NAWA contract agreement remains pending.
