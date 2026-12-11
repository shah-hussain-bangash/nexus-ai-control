# Experimental candidate image verification

**Current experimental-image follow-up — 11 December:** [Fresh wheel/publisher and supported-remediation review](https://github.com/shah-hussain-bangash/ai-security-governance/blob/6f90a8f6ee4ded490c6bacd37ab8ae671fa4f6b0/projects/nexus-ai-control/evidence/image-remediation-b676f65-2026-12-11/README.md) binds retained b676f65 CI image `sha256:b19ba298aea256e395436a5a63499b505331468d5a2c4bebcb18c3b5af4ddfd4`. Fresh wheel members match 66 selected CI hashes/sizes; four expected-publisher signatures cover 50 files, eight negative controls reject correctly, and psycopg HTTP 404 leaves 16 index-only. Current RECORD metadata lists ten further excluded objects. Publish/v1 predicates contain no build-input provenance; exact compilers/headers and independent applicability remain pending. Six vendor pages retain one Rust vendor/scanner discrepancy and GNU/coreutils-from provider ambiguity. Zero findings closed/suppressed; no supported drop-in upgrade was verified. No new container measurement, build/scan, default switch or adoption; HOLD.

The `candidate-image` job builds `infra/candidates/ubuntu2604.Dockerfile` independently of the default Debian `pilot-image` job. It uses a Git archive of the exact checked-out commit, records source/tree/recipe/requirements hashes and embeds the source revision in the image label. Untracked runtime files and private configuration are outside the build context. Neither job selects the existing-account workspace.

Run from a clean committed checkout with Docker, Python, Syft1.57.2 and Grype0.122.1:

```text
python scripts/verify_candidate_image.py --output-dir <new-evidence-directory> --syft <syft-command> --grype <grype-command>
```

The actual minimal image must retain the application pins and nonroot UID while excluding Python installers, bootstrap wheels and the external Node test tool. Native NumPy, PDFium/Pillow and authenticated-encryption operations run with the image libraries. The existing governed API probe checks independent approval, one synthetic effect, uncertain outcome, restart and reconciliation. The existing encrypted SQLite recovery drill checks a separately restored synthetic database and normal API/authorization behavior. These overlapping scopes are recorded separately rather than summed as unique tests. No Git/Node/pytest layer is added to the minimal image for these probes.

Probe containers have no network, a read-only root, no capabilities, no-new-privileges and bounded memory/CPU/PIDs/tmpfs. Unique ownership labels guard cleanup; an uncertain cleanup cannot produce a passing receipt. The source archive and synthetic temporary data are disposable. Build/package downloads and scanner-database retrieval require network access outside these runtime probes.

Evidence includes image/config/inventory identities, actual Python/OpenSSL/SQLite versions, per-assertion results, recovery results, source and verifier hashes, SBOM and raw scan, scanner/database identities and cleanup status. Artifacts upload JSON only; private diagnostics, build output and scanner cache are excluded. Original failures remain failed runs; a rerun has its own source/run identity. Missing evidence is not a pass.

The scan follows the existing Critical failure policy. It retains High/Medium and lower findings without suppression or organizational risk acceptance; passing CI is not adoption. The job starts with an explicit empty tool configuration and clears tool-specific environment overrides. Compare scans only with their actual image, tool, database and catalog platform identities. Mutable package repositories mean a pinned recipe is not a reproducible-image claim.

This gate does not execute the entire backend suite in the minimal image, the external loopback/Compose recovery rehearsal, customer or live-provider acceptance, institutional identity/MFA, sustained load, production recovery, signing-custody verification or cloud deployment. Historical combined source-test batches remain separate. The experimental candidate stays on HOLD until its remaining applicability/remediation and native/PBDS build-provenance questions have supported dispositions. No merge or existing-account upgrade is authorized by this check.


## Unused base-image daemon boundary

The candidate gate also emits `native_artifacts` in `runtime-native-recovery.json`: actual tested-image native-file hashes, sizes, relative environment paths and installed distribution versions for NumPy, PDFium, cryptography, psycopg-binary and Pillow. The collector is injected from tracked `scripts/native_artifacts.py`; its source hash is in the gate receipt. Modified/missing files, missing RECORD digests, empty native inventories and paths outside the environment fail verification. RECORD is unsigned and can be changed alongside files: consistency is not publisher trust. Compare this exact image's hashes with separately authenticated wheel/build evidence; do not transfer measurements from a different retained image. Exact compiler/header materials and vulnerability applicability remain separate gates.

The experimental Ubuntu runtime removes `/usr/bin/pebble` before its dependency/final stages. NEXUS starts Python/Uvicorn directly and does not configure this daemon. A prior isolated inventory found the file unowned by dpkg, with no installed package dependency mentioning Pebble. The candidate verifier checks both its absolute path and executable lookup are absent, then exercises native libraries, governed APIs and encrypted recovery. The default Dockerfile and existing local workspace are unchanged.

This reduces the final executable filesystem; it does not patch Go, rewrite the parent image's lower layers, prove all unused files safe to remove, or close findings on other images. Scan with the same scanner/database and retain the full before/after identities. Candidate adoption remains HOLD until the remaining vulnerability and native-provenance decisions are resolved.
