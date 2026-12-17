# Ubuntu 26.04 runtime candidate — 4 December 2026

**Decision: HOLD — experimental, not adopted.**

A later [Medium/dependency review](../medium-review-2026-12-04/README.md) updates PyJWT in a separate local candidate image, records192 auth passes on each of Windows/Linux, and accounts for all290 original Medium matches. Image identities/results below remain historical to their stated revisions. The root Dockerfile and application code remain unchanged. This candidate is separate from unmerged PR115 head `c0dd93040204119af3904840230f1e43068b8dd3`. Its application modules use that revision; the additional candidate recipe is identified independently by SHA256 `ce1b6f5c2fe23ce6a8260023cf93676cc57b094f65f05b899e1c843cd54abe31`. No existing-account workspace, credentials, settings, live data or Docker daemon configuration changed.

## GCC and recovery follow-up — 4 December 2026

[Latest follow-up receipt](gcc-recovery-follow-up.json) supersedes the initial network blocker below; [assessment.json](assessment.json) remains the labelled historical initial assessment. Candidate image, recipe and application modules are unchanged.

**Networked recovery now passed:24 fixture checks and55 runtime checks, schema12.** The existing runtime exercised the recovered records through normal HTTP APIs, checked authorization boundaries, restarted the API and confirmed records/permissions afterward. Source databases and encrypted input remained unchanged. All owned containers/networks/workspace were removed and the temporary port closed.

The default Docker address pools were exhausted. A read-only inventory observed38 Docker networks and23 nondefault Windows IPv4 routes. Two private /28 subnets were selected without overlap with observed routes/networks and added only to the ownership-marked disposable copy of recovery Compose. Docker daemon settings, existing networks, the source Compose file and safety assertions were unchanged. This is a run-specific solution; inventory must be repeated before reuse. The failed default-pool attempt remains historical evidence.

**GCC aligned-allocation behavior:** nine boundary cases and a normal-allocation/alignment control passed on both the retained Debian image and the Ubuntu candidate, with actual loaded-library hashes recorded. The [upstream fix](https://github.com/gcc-mirror/gcc/commit/59d235ffa5a69231eb42e5290d52dc8c90d28b7a) distinguishes the modern POSIX allocation route from fallback implementations. These observations cover the measured Linux amd64 nonthrowing ABI only. A passing replacement-image check cannot be attributed to migration because the baseline also passes; no blanket fixed/unaffected or all-platform claim is made.

**PBDS remains unverified:** the [upstream correction](https://github.com/gcc-mirror/gcc/commit/aaa8351f4d2e636f9680a1f0a8ebc2f0a60611e6) changes a template header. Neither runtime contains compiler headers, but native wheels may already embed instantiated code. Replacing libstdc++ alone does not establish that those consumers were rebuilt with the correction. Exact wheel/compiler/source provenance and affected-operation assessment remain required.

The exact Ubuntu GCC16 source metadata and629144-byte Debian patch archive were fetched over vendor HTTPS; the archive SHA256 matched its DSC checksum. Of163 inspected patch/rules/changelog records, none explicitly referenced either CVE or the reviewed source paths. This establishes no explicit backport reference found, not complete upstream-source analysis or a vulnerable/unaffected verdict. The DSC OpenPGP signature was not verified.

Local follow-up commands, from the retained assessment-run directory: `python select_recovery_networks.py`, then `python verify_candidate_recovery_explicit_networks.py`; separately `python verify_gcc_allocation.py` and `python inspect_gcc_vendor_patches.py`. Their exact SHA256 hashes are in the follow-up receipt. Downloaded sources were inspected as data without extraction or execution. No package, application or daemon setting changed.

**Decision remains HOLD.** Next work: establish native-wheel PBDS source/build applicability, triage290 Medium matches, and run candidate-specific full regression/CI before proposing adoption. Original PR115 findings remain attached to its unchanged default image. No source merge, workspace upgrade, cloud deployment, production acceptance or organizational risk waiver. NAWA agreement remains pending.

## Tested inputs

- Recipe: [infra/candidates/ubuntu2604.Dockerfile](../../../infra/candidates/ubuntu2604.Dockerfile). Base `ubuntu@sha256:a8417def3fc37c2d8cf513fe69ef871d415a45a27847779fae461c5047710edd`; final image `sha256:4078a790600339c209c1720113401099d821996b66e01a51ed8b2b054be48f80`.
- Existing requirements unchanged; native Linux Python3.14.4 / SQLite3.46.1 / OpenSSL3.5.5. Ubuntu package backport versions are retained in [assessment.json](assessment.json); the upstream runtime version alone does not identify patch state.
- Syft1.57.2 pinned Linux tool image `anchore/syft@sha256:e97e20b6e6d1699c60296b66ab337941724f9bd06ac279d893eda89601fc4b2a`; Grype0.122.1 with the existing valid database built2026-12-04T06:21:49Z, checksum in receipt. Scanner defaults retained, no custom findings ignored or severity edited.

## Results and comparison limits

| Evidence | Existing retained Debian image | Experimental Ubuntu image |
|---|---:|---:|
| Catalog entries |123|148|
| Critical matches |0|0|
| High matches |82|0|
| Medium matches |85|290|
| Low matches |13|9|
| Negligible / Unknown |55 /4|0 /0|

The same tool versions/database were used, but distribution namespaces and inventories differ. Reduced High counts do not establish equivalent feed coverage or eliminated risk. The preliminary unlabelled image and its successful scan/API evidence are retained separately; final-image scan/API evidence was rerun after adding revision metadata required by the recovery drill.

- **21 existing governed-image API assertions passed** against the final image, including independent approval, synthetic effects, uncertain outcomes, restart and reconciliation. Ownership-checked container cleanup passed.
- **Three native compatibility checks passed:** NumPy linear algebra, creation/reopening/rendering of a synthetic PDF through PDFium/Pillow, and authenticated cryptography roundtrip.
- **39 existing encrypted SQLite recovery checks passed inside the candidate**, including schema12, integrity/restore, normal in-process API usability and authorization/workspace boundaries. No external network or existing databases used. These overlap other checks and are not summed into unique coverage.
- **Historical initial networked Compose attempt failed before app startup (resolved in follow-up above):** fixture24 checks passed and17 preliminary runtime checks passed, then Docker returned `all predefined address pools have been fully subnetted`. No successful HTTP/gateway/restart recovery acceptance is claimed. All owned containers/networks were removed. The corrected wrapper cleaned its synthetic workspace.

The first wrapper also used a temporary folder prefix rejected by the existing cleanup contract; corrected without relaxing that contract. The first failed runtime receipt was preserved, resource removal verified and only its ownership-marked synthetic fixture subsequently cleaned. Starlette's existing TestClient/httpx deprecation warning remains; it was not a test failure. Raw logs and synthetic secrets remain local and are not copied here.

## Finding decisions

Candidate SQLite package `3.46.1-9ubuntu0.5` meets the vendor-listed fix for [CVE-2026-119373](https://ubuntu.com/security/CVE-2026-119373), [CVE-2026-119374](https://ubuntu.com/security/CVE-2026-119374) and [CVE-2026-119379](https://ubuntu.com/security/CVE-2026-119379). This evidence applies to the experimental image, not the unchanged original image.

Candidate libstdc++6/libgcc-s1 originate from GCC16 snapshot `16-20260322-1ubuntu1`. The reviewed Ubuntu pages for [CVE-2026-95619](https://ubuntu.com/security/CVE-2026-95619) and [CVE-2026-102010](https://ubuntu.com/security/CVE-2026-102010) omit gcc-16; [the package index](https://packages.ubuntu.com/gcc-16) confirms the release/snapshot version. **No scanner match is not proof of a vendor fix or non-applicability.** A vendor/source-patch assessment, including implications for prebuilt native consumers, is required. All290 raw Medium matches also need triage. No risk accepted or original High finding silently closed.

## Reproduction and remaining gates

From this candidate checkout: `docker build -f infra/candidates/ubuntu2604.Dockerfile -t nexus-runtime-review:ubuntu2604-20261204 .`, then `python scripts/verify_governed_image.py --image nexus-runtime-review:ubuntu2604-20261204 --output <new-owned-receipt.json>`. Mutable package repositories require a new receipt/SBOM; rebuilding later may produce different packages. Original bounded, ownership-checked local helpers and raw receipts remain under the run directory `nexus-runtime-assessment-20261204`: prepare_base.py, build_candidate.py, scan_candidate.py, verify_native_candidate.py and verify_candidate_recovery.py. They are local assessment artifacts, not new supported application commands.

Before adoption: establish GCC patch status; triage Medium findings; retain the successful checked-subnet recovery evidence and repeat collision checks before reuse; run the relevant full regression/CI against the selected candidate revision. No prior default-image CI pass is relabelled as alternative-runtime CI. No live-provider/customer, sustained-load, institutional identity or production acceptance asserted. NAWA agreement remains pending. No merge or cloud deployment.
