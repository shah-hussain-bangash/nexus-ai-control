# Local procurement reproduction and acceptance boundaries

Assessed product **b1446b761433e6b5e4e0bcd75f51127e37aa7c4b**, schema **12** / console **0.16.2**. [Current release](RELEASE_CANDIDATE_2026_12_16.md) · [Pinned evidence](https://github.com/shah-hussain-bangash/ai-security-governance/blob/365e4395c33fe6a6495d9734f63764740e8a773e/projects/nexus-ai-control/evidence/review-entrypoints-b1446b7-2026-12-16/README.md). Later documentation revisions preserve product/build inputs; they are not another CI/image/model run.

This is a loopback-only synthetic development workflow in a new disposable checkout/state directory. It does not accept customer data, change the primary workspace or grant pilot/production signoff. Use the [release gate ledger](PRODUCTION_ACCEPTANCE.md) for unresolved decisions; no gate is accepted by the setup commands below.

## Reproduce the assessed product

The [retained clean-setup and operational reports](acceptance/RUNTIME_FOCUS_PROCUREMENT_2026_12_16.md) bind product b1446b7. They were not rerun for this documentation update. Choose a new empty destination; setup initializes synthetic schema 12 state there. The detached product revision has the runtime/build inputs tested by the retained reports; later draft documentation adds review material.

```powershell
git clone https://github.com/shah-hussain-bangash/nexus-ai-control.git nexus-procurement-demo
cd nexus-procurement-demo
git checkout --detach b1446b761433e6b5e4e0bcd75f51127e37aa7c4b
py -3.14 -m venv .venv
npm.cmd run setup
npm.cmd start
```

Use the loopback URL and generated synthetic password printed by setup. Keep the launcher open; Ctrl+C stops its owned API/worker. Do not run setup, migration, restore, credential resets or service restarts against the existing primary workspace to reproduce these records. No paid model key or customer purchasing adapter is needed for this procurement demo. Do not stop arbitrary listeners or broadly terminate processes. The local launcher is not high-availability supervision or an approved LAN/cloud deployment.

## Review one workflow and its failure behavior

Use separate synthetic requester and reviewer sessions: submit a purchase, inspect policy/fingerprint, independently approve the exact request, observe queued execution, receiver result and audit. A requester cannot approve their own purchase. Denied, rejected, changed, revoked, expired and cancelled cases retain separate protocol scopes; the [current evidence index](https://github.com/shah-hussain-bangash/ai-security-governance/blob/365e4395c33fe6a6495d9734f63764740e8a773e/projects/nexus-ai-control/evidence/review-entrypoints-b1446b7-2026-12-16/README.md) points to their records. Model output does not approve a purchase.

For an uncertain effect, keep the original action reference. An authorized operator uses reconciliation to look up its original receipt. Do not resubmit to discover whether a purchase committed. A missing/mismatched/unavailable/wrong-tenant response preserves unknown until an authoritative scoped receipt verifies it. [TLS negative lookup](acceptance/TLS_NEGATIVE_LOOKUP_2026_12_16.md) uses a real owned loopback receiver; [unmatched UI](acceptance/UNMATCHED_LOOKUP_UI_2026_12_16.md) uses an explicit API-side synthetic first lookup. They are distinct evidence scopes. Refresh saved rows and close/reopen existing detail snapshots after another actor changes state; a recovered row may leave the unknown filter.

The [incident runbook](operations/governed-execution-incident-runbook.md) describes exact-owned process recovery, cancellation limits and isolated same-version restoration. Retained encrypted restore/restart/bounded-load cases are synthetic, not accepted RPO/RTO, fairness, capacity, key custody or off-host recovery. Primary restore or schema upgrade is not authorized. A healthy API does not prove resumed worker consumption or customer receiver correctness.

## AI and human review stay separate

The [frozen actual-model campaign](acceptance/DURABLE_MODEL_TRACE_2026_12_16.md) contains six calls to the already installed qwen2.5:3b at its recorded digest, separate from fixtures and earlier failed campaigns. No model call is needed for this procurement setup. Do not rerun a moving model tag or substitute older qwen3 examples as proof for those saved traces. Preserve every existing answer and its source/citation metadata. [Current reference/answer worksheets](evaluation/AI_REVIEW_HANDOFF_2026_12_16.md) are prepared with blank judgments; independent English–Arabic review remains PENDING BY USER DECISION. No reviewer is appointed or contacted. Token/canary checks and source withholding do not establish semantic grounding, refusal or language quality.

[Human accessibility, devices and full task acceptance](UI_ACCEPTANCE_CHECKLIST.md), both image adoption holds, qualified native/security review, representative operations, key custody and authorized customer/IdP/managed-secret/cloud/production acceptance remain unresolved. No merge, primary upgrade, paid resource or deployment. Testing stays archived and companion drafts remain local. [Earlier local-pilot page](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/6928fcc5d39cdca33afd52ad02c240b2ee53f17e/docs/LOCAL_PILOT_ACCEPTANCE.md) preserves its original commands,409cf90 heading and historical model assumptions; it is not the current reproduction recipe. Synthetic local/hosted evidence is not production acceptance.
