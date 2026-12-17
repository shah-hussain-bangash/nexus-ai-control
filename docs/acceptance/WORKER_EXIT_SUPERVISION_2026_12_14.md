# Local worker-exit supervision — bounded verification

Assessed product source **e15a012bf47a52e615ccb10ca7828acea7be7f2e**, schema 12 / console 0.16.2, from documentation checkout **6498ee5464163e7a504ca0962720798501d7d726**. **2 passed / 0 failures / 0 errors / 0 skips**, one existing Starlette/httpx TestClient deprecation warning retained. [Frozen local probe](https://github.com/shah-hussain-bangash/ai-security-governance/blob/65704a5ff854f713f198ed5e834221b0288bb3d0/projects/nexus-ai-control/evidence/worker-exit-e15a012-2026-12-14/probe.py) · [sanitized JUnit](https://github.com/shah-hussain-bangash/ai-security-governance/blob/65704a5ff854f713f198ed5e834221b0288bb3d0/projects/nexus-ai-control/evidence/worker-exit-e15a012-2026-12-14/verified.xml) · [source/environment/instrumentation/result binding](https://github.com/shah-hussain-bangash/ai-security-governance/blob/65704a5ff854f713f198ed5e834221b0288bb3d0/projects/nexus-ai-control/evidence/worker-exit-e15a012-2026-12-14/validation.json). No product or dependency change.

| Injected worker exit | Observed worker exit | Launcher exit | Held survivors | Fault to observed shutdown seconds |
| --- | --- | --- | ---: | ---: |
| 0 | 0 | 1 | 0 | 2.673 |
| 23 | 23 | 1 | 0 | 2.506 |

The real local launcher starts API and worker together in a new hidden Windows console, using disposable SQLite and a stub frontend. The test denies anonymous runtime access, authenticates an owner and waits for a synthetic supplier read to verify. An observation-only bootstrap wrapper delegates unchanged Popen arguments/env and returned process while recording the actual nexus.worker PID, parent and creation time. Before fault injection, the test matches that worker to the new process ancestry and creation time, then holds its identity. No supervisor polling, worker.poll or server.should_exit behavior is patched.

Only the held worker handle is terminated, once with exit 0 and once with exit 23, after the supplier action is complete. The unmodified supervisor emits its worker-stopped diagnostic, shuts down the API and returns launcher exit 1 in both cases. All held owned identities exit; no survivors remain and the loopback port closes. The supplier action stays verified with one attempt, one stored MockBusiness call and unchanged audit IDs; execution.started and execution.verified each remain one. No port-owner/name-based kill or primary service/configuration change.

## Topology distinction and measurement scope

The earlier production-UI worker-replacement fixture starts API and worker independently and intentionally leaves API serving review/queue state while its worker is paused. It does not use this coupled nexus.local launcher. The real launcher instead stops its API after its owned child exits. Neither topology establishes worker health for a separately deployed API or distributed fleet; there is no independent heartbeat/alert acceptance.

The two fault-to-observed-shutdown intervals include supervisor polling, API shutdown and process/port/log/SQL checks on a shared Windows host. They are not pure startup/service latency, actual downtime, representative RTO/SLO/RPO or proof that admission stops instantaneously when a worker exits. Runtime environment: Windows 11 build 10.0.26300, Python 3.14.8, SQLite 3.50.4; existing local dependencies, not new image/native provenance.

Both injected exits occur after a verified supplier read, not an organic crash or in-flight/uncertain purchase. This is a stub frontend, not production browser/independent purchase review, same-state full service restart, node loss, customer/network/IdP/managed-secret or production acceptance. The worker UI, encrypted-copy/GET-only and hosted fault protocols remain separate; overlapping test counts are not unique business-operation totals.

[Cleanup](https://github.com/shah-hussain-bangash/ai-security-governance/blob/65704a5ff854f713f198ed5e834221b0288bb3d0/projects/nexus-ai-control/evidence/worker-exit-e15a012-2026-12-14/cleanup.json) removed the owned fixture state after successful teardown. Both images HOLD; independent security/native, bilingual, full accessibility and authorized external/production gates remain pending. No new CI/image/model/load/backup run, merge, primary upgrade, paid resource or deployment.

[Current source/CI/image map](../RELEASE_EVIDENCE_MAP_2026_12_14_RUNTIME_CLOSE.md) · [Separate worker replacement UI](WORKER_REPLACEMENT_2026_12_14.md) · [Separate native Ctrl+C](NATIVE_WINDOWS_SHUTDOWN_2026_12_14.md) · [Separate encrypted-copy recovery](PROCUREMENT_RECOVERY_ACCEPTANCE.md). Testing remains archived with its NEXUS proposal in application docs; other-project drafts stay local.
