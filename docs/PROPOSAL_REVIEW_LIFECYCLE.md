# Proposal preview review lifecycle

Local source increment, 1 December 2026. The running pilot is unchanged.

The proposal dashboard now clears its preview and confirmation after a known 409 rejection indicating changed proposal dependencies, unavailable source, inactive agent or unavailable tools. The user must request a fresh preview and type the confirmation again. Changing the selected source or agent also clears confirmation. The server already rejected these requests; this increment keeps the displayed review in step with that result.

A Discard preview button clears only the current unsubmitted preview, confirmation and local error. It is disabled while a request is busy or an unacknowledged intent requires recovery. It does not cancel or alter a queued run. Existing run controls remain the place to manage admitted work.

Uncertain network/server responses, source-identity conflicts and stale-context responses do not trigger this known-rejection cleanup. Their original intent metadata stays available through the existing recover-original-run path. No automatic retry, new intent, provider call or workflow execution is introduced. Existing workspace-context guards continue to apply before updating displayed state.

## Engineering verification

`frontend/tests/proposalReviewLifecycle.test.ts` checks known rejection classification together with the existing live-intent helper, recovery-key retirement for definite stale dependency rejections, preservation for uncertainty and identity conflicts, account scoping, and refusal to classify error prose or malformed statuses as a definite rejection. The complete frontend suite and TypeScript/production build validate the change with existing contracts.

```powershell
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
python scripts/export_production_roadmap.py --check
```

The initial frontend run contained a new fixture key shorter than the existing recovery contract permits; the fixture was corrected before the final run. Both logs remain outside this checkout in the work folder. These are helper-contract and build checks; interactive browser acceptance was not performed. Backend execution behavior is unchanged and its tests were not rerun for this UI increment. The readiness wording and generated roadmap are updated to match source behavior.

No live record, policy, credential, merge, deployment or running app change is included. Broader development work remains in `REMAINING_DEVELOPMENT_PHASES.md`.
