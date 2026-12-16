# Exact-image handoff — observed limits and proposal

Assessed product **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, tree **64aa045abbedf0624efa37441db7382c0135002f**, schema **12** / console **0.16.2**. This is a read-only source/artifact inventory and checksum review. **Seven cached ZIPs match the recorded CI artifact digests; their 18 files are JSON/XML reports. No image-export or layer files were found in these artifacts.** No new runtime/model/CI/build/scan was run.

[Artifact/member inventory](https://github.com/shah-hussain-bangash/ai-security-governance/blob/18cc2e633b0da8fae1e09fdd4bd2a8c64ca34f12/projects/nexus-ai-control/evidence/image-recovery-review-6a9e50b-2026-12-16/artifact-inventory.json) · [source, CI and prior access binding](https://github.com/shah-hussain-bangash/ai-security-governance/blob/18cc2e633b0da8fae1e09fdd4bd2a8c64ca34f12/projects/nexus-ai-control/evidence/image-recovery-review-6a9e50b-2026-12-16/recovery-review.json) · [offline verifier](https://github.com/shah-hussain-bangash/ai-security-governance/blob/18cc2e633b0da8fae1e09fdd4bd2a8c64ca34f12/projects/nexus-ai-control/evidence/image-recovery-review-6a9e50b-2026-12-16/verify.py). The verifier takes --packet, --application and --security; optional --archives points to the retained seven ZIPs. Without archive bytes, it explicitly reports that rehash check NOT_RUN. Hash consistency is not independent attestation, publisher authenticity or reproducible-build proof.

## Recovery observations

| Returned artifact | ID | Compressed bytes | JSON/XML files |
| --- | ---: | ---: | ---: |
| postgresql-tests | 16750715416 | 55501 | 2 |
| candidate-image-evidence | 16748205345 | 1033161 | 6 |
| backend-tests-3.14 | 16748172309 | 54121 | 1 |
| windows-local-tests | 16748055089 | 1426 | 1 |
| browser-tests | 16747956850 | 6675 | 1 |
| backend-tests-3.12 | 16746593308 | 54207 | 1 |
| pilot-image-evidence | 16746161939 | 1057811 | 6 |

The GitHub connector returned these seven unexpired artifacts for source run **49277467252**, matching all seven retained artifact IDs, names, compressed sizes, creation times and digests. Cached archive bytes were rehashed and ZIP members read without extraction. Eighteen member hashes are retained. This is scoped to the returned artifacts of that run, not every run, registry, backup or runner filesystem.

The two image evidence artifacts contain build/scan/SBOM/governance/runtime reports. No tar/OCI export, oci-layout, layer.tar, repositories or blobs/ layer files are present. Source inspection of .github/workflows/ci.yml, scripts/smoke_pilot_image.sh and scripts/verify_candidate_image.py binds their hashes: the reviewed jobs upload evidence reports, not a saved image or registry push. The pilot script's EXIT trap attempts cleanup of its named temporary image/container/volume; the source does not prove every cleanup succeeded.

The earlier 16 December access record shows Docker server 29.8.2 reachable outside the restricted shell, while the three recorded default-image identities were not found in the active context. The retained reports therefore cannot supply missing image layers for an exact-image local restore. They remain valid historical observations of the original CI run; their existence alone is not proof the corresponding runnable image is still available here.

Default receipt **sha256:7ee1d627749876813ab71bee07cfa3f093acf120b460e706785037712c06ef4b**, config **sha256:7852b7fc419b1fc80f29d1b68208e8808a86898e20bb0a2be5f6b5e621521232** and manifest **sha256:f34ae924cc36f606aaa008170fa2197549b993d2915bb47fffc6dba3cd4b9f19** are distinct identity levels. A source rebuild is a new image: source equality and old reports do not establish equality to those image bytes. It needs its own actual digest/config/manifest, dependency/runtime facts and current scan/database evidence. No old scan is reassigned to a new build.

## Concrete image-handoff proposal — documented only

This proposal is **not enabled** and is not a storage-budget approval, CI change, image publication, adoption or deployment. The no-paid-resource constraint remains. A maintainer must choose whether an archive handoff is useful and confirm it fits existing authorized storage/transfer limits before implementation.

| Decision | Proposed bound | Verification before use |
| --- | --- | --- |
| Trigger/scope | Explicit opt-in for one reviewed default-image build; ordinary CI keeps report-only behaviour | Pin source/tree and the exact reviewed image; no export of all local images |
| Storage | One compressed artifact, maximum 512 MiB, lifetime 24 hours, subject to confirmed existing quota; reject an oversized archive | Record actual size/hash and confirm retention controls; no paid storage or registry enabled |
| Format | Choose one OCI layout/archive capable of retaining config/manifest/layer digests | Check serializer/loader compatibility and preserve original index/registry receipt separately; archive SHA is not an image digest |
| Sensitive state | Built image only; no container commit, runtime volume, .env, credentials, private logs or build cache | Source/context review and archive inspection before upload; disposable runtime state excluded |
| Consumer | New isolated temporary directory and explicitly scoped image import | Verify archive bytes first, then config/manifest/layer identities; report any index/RepoDigest not preserved by serialization |
| Acceptance | Re-run the established relevant runtime/security checks against the imported artifact | Keep HOLD/findings OPEN; new export/scan facts do not create qualified native or production acceptance |
| Cleanup | Remove only the named task-owned imported image and directory after observed teardown | Verify target paths/owned identities; never prune other images, volumes or services |

The 512 MiB/24-hour values are proposed caps, not measured image size or verified account quota. A Docker save/load round trip may preserve a config/image ID while not preserving a registry/index receipt association; format and identity-level checks need explicit acceptance. An archive SHA alone does not prove provenance or restore the original OCI receipt. If the original runnable image cannot be supplied, review a new build as a distinct candidate with fresh evidence rather than calling it recovery of the old digest.

## Open gates and scope

The configured APT/exact-original-image runtime checks remain unperformed. This review does not prove permanent image loss or absence in other contexts/registries/backups. No new image lookup/pull/import/container, source change, workflow change, retention policy or quota consumption was triggered here. No generated secret or database contents were exported. The selected 213-hash catalog remains immutable; this separate five-hash review is not added to test totals or scan results.

Both images **HOLD**, all findings **OPEN**, no suppression/accepted VEX/risk. Qualified security/native, independent English–Arabic review (pending by user decision), full human accessibility, representative operations/key custody and authorized external/production acceptance remain pending. Testing stays archived with its NEXUS-only proposal in app docs; Cloud/MLOps/System Design drafts stay local. No merge, primary upgrade, paid resource or deployment. Primary schema/state/settings/credentials/services remain unchanged. Local/hosted evidence is not production acceptance.

[Current handoff](../RELEASE_REVIEW_HANDOFF_2026_12_15.md) · [16 December image-access observations](../acceptance/DEFAULT_HIGH_VENDOR_REVIEW_2026_12_16.md).
