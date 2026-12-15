# Current-source encrypted procurement recovery

Assessed product **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, full tree **64aa045abbedf0624efa37441db7382c0135002f**, schema **12** / console **0.16.2**, from documentation checkout **5870d2f853efa80325db8eddf42c2905333ddf7c**. **3 passed / 0 failures / 0 errors / 0 skips**, one existing installed Starlette/httpx TestClient deprecation warning. No product or dependency change.

[Frozen probe](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5026dcf78ea286ac7f0cf60712bbfc35052d94f3/projects/nexus-ai-control/evidence/encrypted-recovery-6a9e50b-2026-12-15/probe.py) · [pre-execution source binding](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5026dcf78ea286ac7f0cf60712bbfc35052d94f3/projects/nexus-ai-control/evidence/encrypted-recovery-6a9e50b-2026-12-15/protocol.json) · [sanitized JUnit](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5026dcf78ea286ac7f0cf60712bbfc35052d94f3/projects/nexus-ai-control/evidence/encrypted-recovery-6a9e50b-2026-12-15/verified.xml) · [source/environment/facts](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5026dcf78ea286ac7f0cf60712bbfc35052d94f3/projects/nexus-ai-control/evidence/encrypted-recovery-6a9e50b-2026-12-15/validation.json) · [cleanup](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5026dcf78ea286ac7f0cf60712bbfc35052d94f3/projects/nexus-ai-control/evidence/encrypted-recovery-6a9e50b-2026-12-15/cleanup.json) · [offline verifier](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5026dcf78ea286ac7f0cf60712bbfc35052d94f3/projects/nexus-ai-control/evidence/encrypted-recovery-6a9e50b-2026-12-15/verify.py).

The probe is byte-identical to the e15a012 packet at security revision **956955a76f22604176e38fb3b867b95fc09d6a55**. These are fresh executions against 6a9e50b, not older results relabelled. The locally written pre-execution protocol binds five product/build subtrees, 13 source/dependency hashes and the frozen probe. Ordering and cleanup are runner observations; unsigned hashes are not independent timestamps, attestation or reviewer acceptance.

| Snapshot checkpoint | Final state | Actual receiver purchase rows | Source adapter methods | Restored adapter methods |
| --- | --- | ---: | --- | --- |
| approved_queue | verified | 1 | none | POST, GET |
| revoked_reviewer | blocked | 0 | none | none |
| committed_unknown | verified | 1 | POST | GET |

Each separate synthetic case authenticates a requester, denies self-approval and obtains independent exact-request approval before backup. Approved queue: its recovered copy dispatches once, loses the acknowledgement and reconciles the original receipt. Revoked reviewer: explicit active=0 fault injection only in the recovered fixture blocks current-authority dispatch before any adapter call, with execution.blocked and no execution.started. It has one worker claim attempt but zero receiver operations/purchases; claims are not remote effects. Committed unknown: the receiver already has one purchase before backup; the recovered copy uses GET only, with original receiver operation/purchase rows unchanged. Repeated synchronous worker polls do not resend uncertain work. Identical admission returns the original action and changed-payload key reuse returns 409 in the two successful scenarios.

Receiver SQL assertions check tenant/organization/action identity, exact supplier/amount/currency/purpose and receipt/external-reference correspondence, separately from control-plane action/audit. Original action audit IDs survive. Each successful case retains one execution.started, execution.outcome_unknown and execution.reconciled event, one worker claim and one stored purchase. This is bounded receiver-contract evidence, not universal exactly-once execution.

## Encrypted copy and preservation

Source API contexts are closed, synchronous worker calls have returned and engines are disposed before a quiesced encrypted backup. No source worker process or background worker thread is started. An ephemeral in-memory key protects the archive; the key is not stored in it or exported. Wrong-key recovery leaves no destination and an existing destination is rejected. All source control/business row checksums/counts equal the authenticated copy before activation. Source database rows and encrypted archive bytes remain unchanged after work on the recovered copy.

The reference receiver store remains outside the snapshot and is never rolled back. Reopened components use explicit synthetic settings and fresh authenticated login, deny anonymous access and report schema 12 without migration or reseeding. Copy routines themselves do not start an application or grant restore acceptance. This uses in-process API/synchronous worker and httpx.MockTransport into a separate persisted synthetic reference receiver. The fixture prohibits real HTTP transport; an HTTPS-shaped URL is not real network/TLS. The separate current-source real-TLS campaign is not combined with these restored-copy observations.

The named task-owned fixture tree was removed after teardown, including original synthetic databases, encrypted archives, recovered plaintext copies and ephemeral key state. No key, cookie, token, header or database contents are published; frozen probe source contains explicitly test-only login credentials. Existing workspace, primary schema/state, settings, credentials and services remain unchanged. No installation or upgrade was performed.

## Single-run component observations

| Case | Encrypt/backup ms | Authenticate/copy ms | Reopened ready/login ms | Authoritative lookup/reconcile ms |
| --- | ---: | ---: | ---: | ---: |
| approved_queue | 45.067 | 59.157 | 283.129 | 37.847 |
| revoked_reviewer | 48.644 | 39.716 | 171.163 | not exercised |
| committed_unknown | 55.468 | 41.463 | 324.873 | 43.893 |

Each archive is 593,957 bytes. Suite **3.929s** / runner **5.484s** includes fixtures, API/SQL and teardown. These are three sequential observations on the existing shared Windows 11 / Python 3.14.8 / SQLite 3.50.4 host; exact installed package versions are in validation.json. No isolated wire latency, performance comparison or representative capacity/SLO was measured. Incident detection, operator decisions, off-host transfer, key retrieval and deployment cutover are excluded; these are not measured production RPO/RTO. Host versions are not image/native compiler or header provenance.

## Scope and remaining gates

Not exercised: natural OS-process restart/crash, UI, real TLS/network, real IdP offboarding, live key custody/rotation, active-state overwrite, PostgreSQL/deployment cutover, arbitrary older queued snapshots against newer receiver effects or customer recovery. This does not authorize activating an arbitrary older snapshot. These three local cases overlap existing hosted/historical components and do not increase hosted counts or combine into unique-operation totals. Earlier e15a012/1d45433 records remain historical at their executed sources.

Current source CI **49277467252** and image/scanner identities retain their own executed scopes. No new CI, image build/scan, model, load or OS restart run here. Both images **HOLD**, all findings **OPEN**, no suppression or accepted VEX/risk. Qualified security/native provenance, independent English–Arabic reference/answer review (pending by user decision), full human accessibility, representative recovery/key-custody objectives and authorized customer/real-IdP/managed-secret/cloud/production acceptance remain pending. Testing remains archived with its NEXUS-only proposal in app docs; Cloud/MLOps and System Design drafts remain local. No merge, primary upgrade, paid resource or deployment. Synthetic local recovery is not production acceptance.

[Current handoff](../RELEASE_REVIEW_HANDOFF_2026_12_15.md) · [Separate current-source real-TLS campaign](LOOPBACK_HTTPS_RECOVERY_2026_12_15.md) · [Historical e15a012 recovery](PROCUREMENT_RECOVERY_ACCEPTANCE.md).
