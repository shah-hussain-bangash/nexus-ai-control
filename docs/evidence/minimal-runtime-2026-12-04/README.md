# Python build-tool boundary — 4 December 2026

**Local experimental candidate; adoption remains HOLD.** Tested source `0267958c6cb7b72d328af66d79188cc196f3c1da`, final runtime image `sha256:e533a0a6a7989379fddd6dde699761944661c426273cf029a832154b3ee3615c`, candidate recipe SHA256 `7dc15c3cc7f481358b0549fadf23d8ad3e69255d834fe6fde7fddd087b6807f2`. Root Dockerfile, application modules, requirements and existing-account installation are unchanged by this packaging step. No source was published/merged or cloud resources provisioned.

## Implemented boundary

The [experimental recipe](../../../infra/candidates/ubuntu2604.Dockerfile) uses a shared runtime base and separate dependency stages. Venv creation and package installation happen there; pip is removed before copying the cleaned environment into final image layers. The final stage receives the application environment, NEXUS modules and built frontend, retaining UID10001 and the existing startup command. [Builder tool pin](../../../infra/candidates/build-tools.txt) selects pip26.3 with its official PyPI wheel SHA256; pip verifies that hash before upgrading. App dependencies are installed as wheels only. No default application startup/settings changed.

Thirteen actual-image assertions confirm pip/setuptools modules/distributions and pip executables are absent; python3-venv, python3.14-venv, python3-pip-whl and python3-setuptools-whl are not installed; packaged bootstrap wheels are absent; all ten direct app pins and the venv interpreter remain correct. Builder stages still contain bootstrap/OS tools and were not security-accepted by the final-runtime scan. Transitive requirements and APT repositories remain mutable, so later builds need new evidence.

## Verified results

| Check on the final runtime image | Result |
|---|---|
| Runtime build-tool/dependency boundary |13 assertions passed|
| Auth/session/role/environment/context suite |192 passed;0 failed/errors/skips|
| Governed API, approval, uncertain outcome and reconciliation |21 assertions passed|
| NumPy, PDFium/Pillow, cryptography compatibility |3 checks passed|
| In-process encrypted SQLite recovery and API |39 checks passed|
| Networked restored application and restart |24 fixture /55 runtime checks passed;schema12|

The192-case suite runs on the actual final image, with separate read-only mounts containing pure Python pytest tools and test sources. App and PyJWT imports were checked to resolve from the image. No installer or pytest package was installed in the image. Docker ownership cleanup, source/archive preservation and temporary port closure passed. Normal restored HTTP records and authorization were confirmed before/after restart. Overlapping scopes are not summed into a unique acceptance score.

Non-installer Python distribution versions and all40 recorded native binary hashes match the previous candidate. This changes packaging exposure, not native build provenance/PBDS applicability. The same warning about Starlette TestClient/httpx deprecation remains; it did not fail a check. The initial recipe-generation helper interpolated a build variable incorrectly and was corrected before source write/build; only the committed recipe above was built/tested.

## Comparable image findings

| Same Syft1.57.2 / Grype0.122.1 / recorded database | Previous candidate | Reduced candidate |
|---|---:|---:|
| Critical scanner matches |0|0|
| High scanner matches |0|0|
| Medium scanner matches |288|237|
| Low scanner matches |9|6|
| Inventory entries |148|143|
| Docker-reported image bytes |524779260|502097720|

The database remains built2026-12-04T06:21:49Z. Multiset comparison found no new match rows. No severity edits, custom suppression or VEX acceptance was added. Docker reports22681540 fewer image bytes (about22.7 MB); this is not measured pull traffic, resident memory, unique disk allocation or throughput.

The removed Medium rows are16 for the pip bootstrap wheel,5 for installed pip,1 for the setuptools bootstrap wheel, and29 for the removed python3.14-venv package. Every one of those29 Python advisories still appears on other installed Python packages. They are **not29 Python vulnerability fixes**, and51 fewer match rows are not51 independently remediated vulnerabilities. Installation-tool removal applies to the final runtime; build-stage security remains a separate concern.

[Per-row lineage/dispositions](dispositions.json) account for all290 matches from the earlier review:2 prior PyJWT fixes,22 removed installer-component rows,29 removed venv-package rows with advisories still present,6 vendor-fixed installed scanner disagreements, and231 current open rows. Current raw Medium237 includes those six scanner disagreements. Remaining vendor-page evidence covers60 of78 current unique CVEs;18 still lack a verified page. This coverage is inherited for unchanged tuples, not new successful fetches. The flagged Python certificate-denylist and native-consumer PBDS evidence gaps remain open.

## Reproduction and limits

Build the experimental recipe with `--target runtime --build-arg NEXUS_SOURCE_REVISION=<checked-out-source-sha>` and a new owned tag. The existing `scripts/verify_governed_image.py` verifies governed API behavior. Additional bounded local helpers in the `nexus-runtime-minimal-20261204` run directory verify runtime absence, actual-image auth via read-only tools, inventory, native compatibility and existing recovery libraries with checked private subnets. Exact helper hashes, image identities, package delta, counts, elapsed times and cleanup are in [verification.json](verification.json). Downloaded test-tool wheels were restricted to portable none-any artifacts; the builder pip hash is metadata-bound, not a publisher-signature claim.

Full supported-version/backend/frontend/hosted CI and fresh default Debian/Python3.12 acceptance remain pending. Historical Windows3.14.8 results from the prior dependency review are not rerun/relabelled here because Windows source/dependencies did not change. No new customer connector, institutional identity, live-provider, sustained load, production cutover or organizational risk acceptance is established.

Next priority: verify remaining runtime Python/OpenSSL vendor status and native-consumer build applicability, then run the full supported-version CI before any adoption proposal. The source is held on the local candidate review branch; PR115/current portal remain untouched. Cloud/MLOps and System Design remain local, and NAWA agreement remains pending.
