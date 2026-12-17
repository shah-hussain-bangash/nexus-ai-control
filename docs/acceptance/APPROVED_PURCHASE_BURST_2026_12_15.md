# Current-source bounded approved-purchase burst

Assessed product **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, full tree **64aa045abbedf0624efa37441db7382c0135002f**, schema **12** / console **0.16.2**, from documentation checkout **e21000b94f0c2c884d61abf72a0c3eda83e09ea0**. **2 passed / 0 failures / 0 errors / 0 skips**, one existing installed Starlette/httpx TestClient deprecation warning. No product or dependency change.

[Frozen probe](https://github.com/shah-hussain-bangash/ai-security-governance/blob/14118c80b76e087a2020dba45c91a938c5520ebf/projects/nexus-ai-control/evidence/approved-burst-6a9e50b-2026-12-15/probe.py) · [pre-execution source binding](https://github.com/shah-hussain-bangash/ai-security-governance/blob/14118c80b76e087a2020dba45c91a938c5520ebf/projects/nexus-ai-control/evidence/approved-burst-6a9e50b-2026-12-15/protocol.json) · [sanitized JUnit](https://github.com/shah-hussain-bangash/ai-security-governance/blob/14118c80b76e087a2020dba45c91a938c5520ebf/projects/nexus-ai-control/evidence/approved-burst-6a9e50b-2026-12-15/verified.xml) · [source/environment/facts](https://github.com/shah-hussain-bangash/ai-security-governance/blob/14118c80b76e087a2020dba45c91a938c5520ebf/projects/nexus-ai-control/evidence/approved-burst-6a9e50b-2026-12-15/validation.json) · [cleanup](https://github.com/shah-hussain-bangash/ai-security-governance/blob/14118c80b76e087a2020dba45c91a938c5520ebf/projects/nexus-ai-control/evidence/approved-burst-6a9e50b-2026-12-15/cleanup.json) · [offline verifier](https://github.com/shah-hussain-bangash/ai-security-governance/blob/14118c80b76e087a2020dba45c91a938c5520ebf/projects/nexus-ai-control/evidence/approved-burst-6a9e50b-2026-12-15/verify.py).

The frozen probe is byte-identical to the e15a012 packet at security revision **3dcdac8dd3c6a8a8489e12d137ae8b25d88275c3**. These are fresh executions at 6a9e50b, not older results relabelled or a tuned parameter sweep. Locally written pre-execution metadata binds five product/build subtrees, nine source/dependency hashes and the probe. Unsigned hashes and runner ordering/cleanup observations are not independent timestamps, attestation or qualified acceptance.

## Stored effects and recovery

| Requests | Worker threads | Control state after queue drain | Final verified | Actual stored purchases | Adapter POST / GET |
| ---: | ---: | --- | ---: | ---: | ---: |
| 8 | 2 | 7 + 1 unknown | 8 | 8 | 8 / 1 |
| 16 | 4 | 15 + 1 unknown | 16 | 16 | 16 / 1 |

Each case serially submits and independently approves its whole batch through authenticated in-process API sessions before competing synchronous worker threads drain the queue. Self-approval is rejected on the first request in each batch; every approved payload hash matches and requester/reviewer identities differ. All amounts are synthetic USD 12,500 with distinct purposes/operation IDs. No adapter calls or receiver effects occur during admission/review.

One response per batch is deliberately lost after the reference receiver stores the purchase. After queue drain, the receiver has all 8/16 purchases, while the control plane has 7/15 verified and one outcome_unknown. Three idle worker polls do not resend uncertain work. Authorized reconciliation performs one GET and recovers the original receipt; final control and receiver counts agree. Each action has one claim attempt and one POST; exact persisted purchase arguments, tenant/organization/operation identity, receipt/external-reference correspondence and audit events are asserted. Normal actions have one execution.verified; the uncertain action has one execution.outcome_unknown and one execution.reconciled, without a separate execution.verified event.

The operator signal recent_execution_failures remains zero while an outcome is unknown. That counter is not a complete health verdict: inspect action states and reconcile uncertain work under the recorded authority. All final actions verify, expired executing claims are zero and unexpected action failures are zero. Across these two cases there are 24 distinct synthetic purchases; this is not a new total across overlapping historical/hosted campaigns or universal exactly-once proof.

## Measured bounds

| Requests/threads | Serial admission/review s | Approved queue worker phase s | Actions consumed per worker-phase s | Separate reconciliation API ms |
| --- | ---: | ---: | ---: | ---: |
| 8/2 | 0.219222 | 0.170272 | 46.984 | 18.491 |
| 16/4 | 0.464426 | 0.405022 | 39.504 | 34.27 |

| Requests/threads | Submit API mean / maximum ms | Approve API mean / maximum ms |
| --- | ---: | ---: |
| 8/2 | 10.708 / 15.664 | 9.24 / 10.849 |
| 16/4 | 10.5 / 14.232 | 9.897 / 19.002 |

The worker-phase rate ends with one outcome still unknown; it is not final-verified throughput. Reconciliation is measured separately and is not included in that denominator. Serial admission/review includes approval-list fetches and the rejected self-review, while endpoint timers cover their own API call only. Login, setup and human think time are excluded. The retained nearest-rank p95 over 8/16 observations equals the maximum and is descriptive, not tail-SLO evidence. Raw gateway method/status/index/timing observations and per-thread claim counts are in validation.json.

Suite **2.865s** / runner **3.620s** includes fixture setup/teardown. These are single observations per frozen size on an existing shared Windows 11 / Python 3.14.8 / SQLite 3.50.4 host, not a performance comparison, sustained arrival rate, overload/soak, CPU/RSS/resource ceiling, representative capacity, wire latency or production SLO/RPO/RTO. Exact installed versions are recorded, not exact-image/native compiler/header provenance.

## Scope and remaining gates

The API and synchronous worker threads run in process; HTTPBusiness uses httpx.MockTransport into a separately persisted synthetic ASGI reference receiver, with real HTTP transport forbidden by the fixture. An HTTPS-shaped reference URL is not real network/TLS evidence. This is not OS workers, multi-host failover, production-built UI/five-checkpoint flow or a customer ERP. Separate real-TLS, encrypted-copy and OS stop/start campaigns retain their own scopes; they are not combined into one network/crash/load acceptance.

TestClient contexts close, thread pools join and engines dispose before the named task-owned fixture tree is removed. Synthetic control/receiver databases are removed. No key, cookie, token, header or receiver database contents are published. Existing primary state/schema/settings/credentials/services are preserved.

No new CI, image build/scan, model or deployment. Current CI **49277467252** and image/scanner records retain their executed scopes; these two local cases do not increase hosted counts. Both images **HOLD**, all findings **OPEN**, no suppression or accepted VEX/risk. Qualified security/native review, independent English–Arabic reference/answer review (pending by user decision), full human accessibility, representative operations/backup/key-custody objectives and authorized customer/real-IdP/managed-secret/cloud/production acceptance remain pending. Testing remains archived with its NEXUS-only proposal in app docs; Cloud/MLOps and System Design drafts stay local. No merge, primary upgrade, paid resource or deployment. Bounded synthetic local load is not production acceptance.

[Current handoff](../RELEASE_REVIEW_HANDOFF_2026_12_15.md) · [Historical e15a012 burst](APPROVED_PURCHASE_BURST_2026_12_14.md).
