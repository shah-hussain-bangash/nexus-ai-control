# Current-source same-state local service restart

Assessed product **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, full tree **64aa045abbedf0624efa37441db7382c0135002f**, schema **12** / console **0.16.2**, from documentation checkout **7ced09020997302a08a9c4b63ff48c4e01c5fdd5**. **2 passed / 0 failures / 0 errors / 0 skips**, one existing installed Starlette/httpx TestClient deprecation warning. No product or dependency change.

[Frozen probe](https://github.com/shah-hussain-bangash/ai-security-governance/blob/c5574222bbf085dfe1e80d401251ef0d7adc1b97/projects/nexus-ai-control/evidence/service-restart-6a9e50b-2026-12-15/probe.py) · [pre-execution source binding](https://github.com/shah-hussain-bangash/ai-security-governance/blob/c5574222bbf085dfe1e80d401251ef0d7adc1b97/projects/nexus-ai-control/evidence/service-restart-6a9e50b-2026-12-15/protocol.json) · [sanitized JUnit](https://github.com/shah-hussain-bangash/ai-security-governance/blob/c5574222bbf085dfe1e80d401251ef0d7adc1b97/projects/nexus-ai-control/evidence/service-restart-6a9e50b-2026-12-15/verified.xml) · [source/environment/results](https://github.com/shah-hussain-bangash/ai-security-governance/blob/c5574222bbf085dfe1e80d401251ef0d7adc1b97/projects/nexus-ai-control/evidence/service-restart-6a9e50b-2026-12-15/validation.json) · [cleanup](https://github.com/shah-hussain-bangash/ai-security-governance/blob/c5574222bbf085dfe1e80d401251ef0d7adc1b97/projects/nexus-ai-control/evidence/service-restart-6a9e50b-2026-12-15/cleanup.json) · [offline verifier](https://github.com/shah-hussain-bangash/ai-security-governance/blob/c5574222bbf085dfe1e80d401251ef0d7adc1b97/projects/nexus-ai-control/evidence/service-restart-6a9e50b-2026-12-15/verify.py).

The probe is byte-identical to the e15a012 packet at security revision **feede975771a16d3d0ae199fb42db3dcbc297a39**. These are fresh executions at 6a9e50b, not older results relabelled. A locally written pre-execution protocol binds five product/build subtrees and 13 source/dependency hashes. Unsigned hashes and runner ordering/cleanup observations are not independent timestamps, attestation or qualified acceptance.

| Case | State before stop | Attempts before | Stored MockBusiness calls before | Final state | Final attempts / stored calls |
| --- | --- | ---: | ---: | --- | --- |
| verified_purchase | verified | 1 | 1 | verified | 1 / 1 |
| pending_approval | awaiting_approval | 0 | 0 | verified | 1 / 1 |

Both cases use authenticated requester/reviewer sessions over real loopback HTTP and a USD 12,500 synthetic purchase. Self-approval is denied. Each runs two distinct lifetimes of the unmodified nexus.local.main launcher, API and worker against the same disposable SQLite databases/settings, without copy, restore, migration surgery or reseeding between starts. The frontend is a stub; this does not exercise the production-built browser or five-checkpoint UI.

Completed purchase: independent approval and natural worker polling verify one stored MockBusiness result before shutdown. Restart retains the exact result, original action/approval identity, payload hash and full action audit with no redispatch; one attempt and one stored call remain. Pending approval: shutdown occurs before an execution attempt or receiver call; restart retains the original pending approval ID/version/hash and original audit IDs. Fresh self-approval still returns 403, independent review permits dispatch and one purchase verifies. Each final action has exactly one approval.approved, execution.started and execution.verified event. Receiver assertions use the fixture's MockBusiness store/result, not an independent customer ERP or external immutable audit service.

## Owned process shutdown and measured observations

| Case | Lifetime | Startup observation s | Stop observation s | Held process identities | Held survivors | Launcher exit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| verified_purchase | 1 | 1.279 | 2.374 | 4 | 0 | 130 |
| verified_purchase | 2 | 1.243 | 2.375 | 4 | 0 | 130 |
| pending_approval | 1 | 1.261 | 2.566 | 4 | 0 | 130 |
| pending_approval | 2 | 1.267 | 2.378 | 4 | 0 | 130 |

Four new hidden owned consoles are used. Held process handles revalidate ancestry and creation time; console membership is checked before sending Ctrl+C. No process is selected by executable name or port owner. First and replacement identity sets within each case are disjoint. Each lifetime holds four identities, records no held survivors and a closed listener, and observes launcher exit 130. The shutdown helper and source paths are pinned. These observations do not claim that every possible descendant over time was continuously tracked. Teardown falls back only to the explicitly owned Popen/held handles.

Suite **21.100s** / runner **21.830s** includes fixture setup, login, worker polling, read-only SQL assertions, deliberate 1.2-second post-restart observation and teardown. Startup is measured until loopback readiness; stop includes signal-controller/exit/survivor/port checks. Four single-host observations on existing Windows 11 / Python 3.14.8 / SQLite 3.50.4 are not incident downtime, wire latency, a performance comparison, capacity/SLO/RPO/RTO or a soak test. Exact installed package versions are retained; host versions are not image/native-build provenance.

Two runner source-binding lookups initially named nonexistent supervisor files and stopped before protocol/fixture creation or test/process execution. Inspection established that behavior is in nexus/local.py; the metadata path list was corrected. These are preflight tooling errors, not failed/skipped product tests. No product, frozen probe or dependency change was made.

## Boundaries and remaining gates

This is orderly local stop/start after completed work or while approval is pending. It does not test abrupt crash, in-flight/uncertain purchase, natural claim expiry, independent external receiver, real TLS, arbitrary older snapshots, distributed failover, real IdP, managed secrets or deployment cutover. Separate current TLS and encrypted-copy protocols retain separate scopes; their assertions are not combined into one crash-recovery campaign. No universal exactly-once guarantee follows.

The named task-owned fixture tree was removed after the four verified teardowns, including synthetic databases, stub frontend, bootstrap/controllers and private logs. No key, cookie, token, header, operator configuration or database contents are published. Existing workspace, primary schema/state, settings, credentials and services are preserved.

No new CI, image build/scan, model or load run. Current CI **49277467252** and image/scanner records retain their executed scopes; these two local cases do not increase hosted counts. Both images **HOLD**, all findings **OPEN**, no suppression or accepted VEX/risk. Qualified security/native review, independent English–Arabic review (pending by user decision), full human accessibility, representative operations/key-custody objectives and authorized customer/real-IdP/managed-secret/cloud/production acceptance remain pending. Testing stays archived with its NEXUS-only proposal in app docs; Cloud/MLOps and System Design drafts remain local. No merge, primary upgrade, paid resource or deployment. Synthetic local restart is not production acceptance.

[Current handoff](../RELEASE_REVIEW_HANDOFF_2026_12_15.md) · [Separate encrypted-copy recovery](ENCRYPTED_PROCUREMENT_RECOVERY_2026_12_15.md) · [Separate real-TLS recovery](LOOPBACK_HTTPS_RECOVERY_2026_12_15.md) · [Historical e15a012 restart](SAME_STATE_SERVICE_RESTART_2026_12_14.md).
