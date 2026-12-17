# Controlled worker replacement — bounded local verification

**Fixture topology:** these browser cases start API and worker independently; they do not use the coupled nexus.local launcher. API review/queue operations intentionally remain available while the worker is stopped. [Separate current-source worker-exit tests](WORKER_EXIT_SUPERVISION_2026_12_14.md) show the real local launcher stops its own API when its child worker exits. Do not interpret the independently managed fixture as transparent npm-start service failover.

Assessed product source **e15a012bf47a52e615ccb10ca7828acea7be7f2e**, schema 12 / console 0.16.2. **4 passed / 0 failures / 0 errors / 0 skips** at 320/1440px, light/dark. [As-run probe](https://github.com/shah-hussain-bangash/ai-security-governance/blob/18ea842dcb9095d3fa14b8139b96732e595a76f8/projects/nexus-ai-control/evidence/worker-restart-e15a012-2026-12-14/probe.py) · [sanitized JUnit](https://github.com/shah-hussain-bangash/ai-security-governance/blob/18ea842dcb9095d3fa14b8139b96732e595a76f8/projects/nexus-ai-control/evidence/worker-restart-e15a012-2026-12-14/verified.xml) · [observations/source/fixture/asset binding](https://github.com/shah-hussain-bangash/ai-security-governance/blob/18ea842dcb9095d3fa14b8139b96732e595a76f8/projects/nexus-ai-control/evidence/worker-restart-e15a012-2026-12-14/validation.json). Existing build/dependencies reused; no product change.

The requester creates the five-step supervised procurement workflow through the production UI. A separate reviewer approves its workflow checkpoint. Once the purchase awaits its independent business approval, the fixture terminates and waits for only its own worker process. The reviewer approves the exact synthetic USD 12,500 request while that worker is stopped. Read-only SQL and the execution ledger confirm queued state, unchanged fingerprint, approved reviewer, zero purchase attempts and no execution.started event; an additional 1.2-second browser wait still leaves it queued with only the supplier result.

The fixture starts a replacement and asserts the old owned Popen process exited, the new PID differs and the new process is alive; raw PID values were not retained. The workflow succeeds with all five checkpoints completed, one purchase attempt, one supplier result, one purchase result and two stored MockBusiness calls. Exact purchase arguments, workflow/action fingerprints, approval identity and one each of approval.approved/execution.started/execution.verified are asserted. No direct API fixture admission, SQL writes, in-process worker calls or forced poll/clock settings. The probe uses mouse/programmatic form helpers, so it is not a complete keyboard-only or human accessibility assessment.

## Bounded observations

| Width | Theme | Stopped observation seconds | Replacement to observed final seconds |
| --- | --- | ---: | ---: |
| 320 | light | 2.518 | 2.414 |
| 320 | dark | 2.512 | 2.442 |
| 1440 | light | 1.589 | 4.007 |
| 1440 | dark | 1.8 | 4.086 |

Four sequential shared-host observations include UI/review/poll/SQL/screenshot overhead, not worker startup/service time alone, actual service downtime, a recovery SLO, capacity or RPO/RTO. Chrome versions are recorded per case. These overlapping synthetic cases are not added to hosted totals or summed into unique business operations.

All four selected final PNGs were individually inspected: succeeded and 5/5 appear in the run/list, lease recoveries is zero and early checkpoint rows are visible. Lower review/purchase/output details are outside these frames. The desktop queued notice records earlier admission, not the final state; the narrow view starts below that notice. Stored-effect proof is from assertions, not every checkpoint visible in screenshots. Four image hashes and 14 asset hashes are in validation.json.

## Limits and gates

This is controlled worker replacement before dispatch, not an abrupt in-flight crash, full launcher/API restart, node loss, uncertain-effect recovery or real customer/identity/secret/cloud acceptance. MockBusiness results/calls are not an independent external purchase table. Current encrypted-copy/GET-only recovery and hosted loopback/SQL/Windows checks retain separate protocols/environments. No universal exactly-once or production recovery acceptance. Native build provenance/full manual focus/contrast/native-picker/screen-reader and independent security/bilingual review remain pending; both image paths HOLD.

[Cleanup](https://github.com/shah-hussain-bangash/ai-security-governance/blob/18ea842dcb9095d3fa14b8139b96732e595a76f8/projects/nexus-ai-control/evidence/worker-restart-e15a012-2026-12-14/cleanup.json) follows completed fixture teardown and removes only the owned synthetic fixture tree. Primary services/state/credentials/settings remain unchanged. No new CI/image/model/load/backup run, merge, primary upgrade, paid resource or deployment.

[Current release map](../RELEASE_EVIDENCE_MAP_2026_12_14_RUNTIME_CLOSE.md) · [Separate encrypted-copy procurement recovery](PROCUREMENT_RECOVERY_ACCEPTANCE.md). Earlier 7649459 worker-replacement records keep their original 390/1440 source/environment; these new observations are at e15a012 and 320/1440. Testing remains archived with its NEXUS proposal in application docs; other-project drafts stay local.
