# Native Windows Ctrl+C shutdown — bounded local verification

Assessed product source **e15a012bf47a52e615ccb10ca7828acea7be7f2e**, schema 12 / console 0.16.2, from documentation checkout **62e7c21cacc4bd5e03787a0c8229ca9fc04717c6**. **2 passed / 0 failures / 0 errors / 0 skips**; one existing Starlette/httpx TestClient deprecation warning retained. [Frozen repository test](https://github.com/shah-hussain-bangash/ai-security-governance/blob/b969b1fef93051a799e9661187b1100afd40cdf4/projects/nexus-ai-control/evidence/native-shutdown-e15a012-2026-12-14/repository-test.py) · [ownership helper](https://github.com/shah-hussain-bangash/ai-security-governance/blob/b969b1fef93051a799e9661187b1100afd40cdf4/projects/nexus-ai-control/evidence/native-shutdown-e15a012-2026-12-14/windows_process_scope.py) · [sanitized JUnit](https://github.com/shah-hussain-bangash/ai-security-governance/blob/b969b1fef93051a799e9661187b1100afd40cdf4/projects/nexus-ai-control/evidence/native-shutdown-e15a012-2026-12-14/verified.xml) · [source/environment/process observations](https://github.com/shah-hussain-bangash/ai-security-governance/blob/b969b1fef93051a799e9661187b1100afd40cdf4/projects/nexus-ai-control/evidence/native-shutdown-e15a012-2026-12-14/validation.json). No product change was needed.

| Inherited Ctrl+C-ignore flag | Held owned identities | Survivors after Ctrl+C | Loopback port closed assertion |
| --- | ---: | ---: | --- |
| False | 4 | 0 | passed |
| True | 4 | 0 | passed |

Each case starts a real local launcher/API/worker in a new hidden Windows console using disposable SQLite and a stub frontend. Anonymous runtime access is denied; an authenticated owner submits a synthetic supplier read and the test waits until it is verified. This is not the purchase workflow or an independent receiver-purchase-table assertion. The supplier test precedes shutdown; it does not create an in-flight write crash.

The test discovers the new launcher family by ancestry with creation-time ordering, then revalidates creation time after obtaining held process handles. An out-of-process signal controller attaches only to the new console and checks its members are within the owned family plus itself before GenerateConsoleCtrlEvent. The inherited-ignore flag is set only inside that new console; pytest/caller handles are not deliberately reconfigured. Cleanup uses held owned identities, never a process-name match or port-owner kill.

After Ctrl+C, the test waits for launcher exit, observes no survivors among the four held identities in each case and checks the chosen loopback port is closed. The recorded owned families contain three python.exe entries and one conhost.exe each. Raw PIDs/creation times describe these temporary test processes only; no user process inventory is published. [Cleanup](https://github.com/shah-hussain-bangash/ai-security-governance/blob/b969b1fef93051a799e9661187b1100afd40cdf4/projects/nexus-ai-control/evidence/native-shutdown-e15a012-2026-12-14/cleanup.json) removes the fixture state after completed teardown.

## Scope and remaining gates

Observed environment: Windows 11 **10.0.26300**, Python **3.14.8**, host SQLite **3.50.4**. Existing test dependencies were reused; no clean install, production UI build, image/native provenance or vulnerability-applicability determination. Total runner duration **10.139s** covers both cases/setup/teardown, not a measured shutdown/RTO/SLO bound.

This checks Win32 Ctrl+C delivery in two hidden disposable consoles after a verified supplier read. It does not prove human key delivery in every terminal host, full same-state service stop/restart, real recovery cutover/quiescence enforcement, unexpected worker-exit supervision, in-flight/uncertain purchase recovery, node loss, distributed heartbeat/alerts, external IdP/secret/customer/cloud or production acceptance. The production-UI worker-replacement, encrypted-copy/GET-only and hosted protocols retain separate environments/scopes and are not joined into one failure experiment.

No new CI/image/model/load/backup run, merge, primary upgrade, paid resource or deployment. Primary services/state/settings/credentials and main branches were unchanged. Both image paths HOLD; qualified security/native, bilingual, full accessibility and external/production gates remain pending.

[Current release map](../RELEASE_EVIDENCE_MAP_2026_12_14_RUNTIME_CLOSE.md) · [Separate production-UI worker replacement](WORKER_REPLACEMENT_2026_12_14.md) · [Separate encrypted-copy recovery](PROCUREMENT_RECOVERY_ACCEPTANCE.md). Testing remains archived with the NEXUS proposal in application docs; other-project drafts remain local.
