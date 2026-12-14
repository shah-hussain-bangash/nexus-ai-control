# Purchase recovery acceptance — current bounded local evidence

Assessed product source **e15a012bf47a52e615ccb10ca7828acea7be7f2e**, schema 12 / console 0.16.2. **3 passed / 0 failures / 0 errors / 0 skips**; existing Starlette/httpx TestClient deprecation warning retained. [Probe](https://github.com/shah-hussain-bangash/ai-security-governance/blob/956955a76f22604176e38fb3b867b95fc09d6a55/projects/nexus-ai-control/evidence/procurement-recovery-e15a012-2026-12-14/probe.py) · [sanitized JUnit](https://github.com/shah-hussain-bangash/ai-security-governance/blob/956955a76f22604176e38fb3b867b95fc09d6a55/projects/nexus-ai-control/evidence/procurement-recovery-e15a012-2026-12-14/verified.xml) · [source/dependency/environment/result binding](https://github.com/shah-hussain-bangash/ai-security-governance/blob/956955a76f22604176e38fb3b867b95fc09d6a55/projects/nexus-ai-control/evidence/procurement-recovery-e15a012-2026-12-14/validation.json). No product or dependency change was required.

| Snapshot case | Final state | Actual receiver purchase rows | Source methods | Restored methods |
| --- | --- | ---: | --- | --- |
| approved_queue | verified | 1 | none | POST, GET |
| revoked_reviewer | blocked | 0 | none | none |
| committed_unknown | verified | 1 | POST | GET |

The authenticated requester cannot self-approve. Independent exact-request approval precedes queued execution. The source fixture API clients are closed, and no worker process was started for these fixtures. Backup occurs at that controlled quiescent point. A wrong key creates no destination; an existing target is rejected. All recovered control/business rows equal the source before activation; original action/audit IDs remain. Recovered components use the matching schema without migration or seeding. The independent synthetic receiver stays outside the snapshot. Exact receiver purchase arguments and authoritative receipt match the action verification.

Approved queue: after recovery a single POST commits but loses its response; repeated worker polls make no additional write, and GET reconciliation verifies it. Revoked reviewer: explicit local fixture deactivation after recovery causes DISPATCH_AUTHORIZATION_CHANGED, zero receiver operations/purchases and no adapter calls. The claim counter is still one, demonstrating that worker claims are not remote effects. Committed unknown: source POST already stored one purchase before backup; the recovered client uses GET only and the receiver operation and purchase rows remain unchanged. Source database rows and encrypted archive bytes remain unchanged throughout recovered work.

## Measured component observations

| Case | Encrypted backup ms | Authenticated copy ms | Recovered component ready/login ms | Authoritative lookup ms |
| --- | ---: | ---: | ---: | ---: |
| approved_queue | 636.336 | 260.867 | 264.218 | 59.611 |
| revoked_reviewer | 663.915 | 275.868 | 308.781 | not exercised |
| committed_unknown | 608.506 | 2325.29 | 267.834 | 95.945 |

These are three sequential one-host monotonic observations, not service downtime, representative throughput, network latency, a guarantee or RPO/RTO. This run used the existing Python 3.14.8 test environment and host SQLite 3.50.4, not the separate fresh dependency installation or image SQLite 3.46.1. Exact package versions are recorded in validation.json. There is no new image/native build provenance or applicability verdict.

## Bounds and remaining gates

This is a synthetic API/MockTransport/synchronous-worker component drill. It does not exercise browser or OS-process restart, real network/TLS, real IdP offboarding, key custody/rotation, active-state overwrite, deployment/PostgreSQL cutover, arbitrary older snapshots against newer receiver state, customer acceptance or universal exactly-once execution. Three distinct current local cases overlap hosted/prior cases and must not be summed into unique business operations. Earlier 1d45433 reports retain their original dates/source; they are not these new measurements.

[Cleanup](https://github.com/shah-hussain-bangash/ai-security-governance/blob/956955a76f22604176e38fb3b867b95fc09d6a55/projects/nexus-ai-control/evidence/procurement-recovery-e15a012-2026-12-14/cleanup.json) removed the owned fixture tree, including plaintext recovered copies, original synthetic databases, ephemeral key state and encrypted archives. No key or credential value is published. Both images HOLD; independent security/native, bilingual/full accessibility and authorized external/production acceptance remain pending. No merge, primary schema upgrade, paid resource or deployment. Synthetic recovery is not production acceptance.

Current [CI/image/source evidence](../RELEASE_EVIDENCE_MAP_2026_12_14_RUNTIME_CLOSE.md) retains its separate 11-job/82-browser scope and fresh image identities. These three host cases are not additional hosted tests. [Historical 12 December 1d45433 recovery evidence](https://github.com/shah-hussain-bangash/ai-security-governance/blob/46c3017a495a35886a4b4c538b97b648c37f5758/projects/nexus-ai-control/evidence/procurement-encrypted-recovery-1d45433-2026-12-12/README.md) preserves earlier measurements/preparatory overlap. Testing stays archived with its NEXUS-only proposal in application docs; other-project drafts stay local. Next operational decision: qualified review of matched-version backup/receiver/cutover and key-custody assumptions before any real recovery exercise.
