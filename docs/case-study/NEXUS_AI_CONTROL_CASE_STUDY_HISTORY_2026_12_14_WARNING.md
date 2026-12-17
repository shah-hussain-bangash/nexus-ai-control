# NEXUS AI Control: governed procurement case study

Shah Hussain Bangash · [Draft app PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120)

The problem is preserving decision authority while executing a purchase and recovering an uncertain remote effect. The candidate demonstrates a typed synthetic USD12,500 request through authenticated requester,policy,independent approval,durable queue,acknowledgement and audit. Model output neither approves purchases nor automatically binds a cited document into the purchase fingerprint.

Assessed product **e2835acc22cedd68d0dd5addcfc11785fc08da57**, schema 12/console 0.16.2. [All 11 successful CI jobs](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/49247258094) · [Exact source/tree/images and report scope](../RELEASE_EVIDENCE_MAP_2026_12_14_OPERATOR_WARNING.md) · [Review status and remaining gates](../RELEASE_REVIEW_STATUS_2026_12_14_OPERATOR_WARNING.md).

## Decisions and trade-offs

The default supervised workflow has five checkpoints: input validation,supplier lookup,independent workflow review,governed purchase and output. Exact purchase approval is separate. Dispatch rechecks current requester/reviewer authority,fingerprint,policy,permission/tool version,destination and expiry. Revocation after dispatch cannot undo a sent effect.

A durable SQL outbox and audit plus a separate worker keep local operation inspectable without a broker. SQLite is the bounded default; PostgreSQL,OPA and the fixed HTTPS Business v1 adapter have separate tested scopes. Claims fence stale completion; SQL durability cannot make arbitrary external purchases universally exactly once. A lost response remains uncertain until authoritative original-operation lookup and strict receipt/effect matching establish the outcome.

React/TypeScript exposes requester/reviewer/operator states; FastAPI enforces workspace/environment/document access. Document-backed answers support the requester,with authorized retrieval and linked trace controls. Human review and customer/deployment acceptance remain separate from implemented controls.

## Current observed fix and results

The light action-evidence warning inherited a dark background with dark heading/body text: measured 1.045734/1.747688:1 at 320/1440. Scoped light warning colours now measure 7.775176:1; dark 9.382703/7.382803:1 remains. Functional-only passes did not catch appearance; screenshot review exposed the issue. Two baseline failures and two wrong-selector intermediate failures are preserved. Final four operator cases and six retained close-icon/native controls pass,zero failures/errors/skips/warnings. Frontend219 and build pass with the existing large-chunk warning.

Three local demo roles verify uncertainty: independent approval precedes a naturally dispatched synthetic purchase; approver/auditor cannot reconcile through UI or valid authenticated API requests; owner with operate can recover the original result. Repeated reconciliation after verification returns 409. Original fingerprint/audit IDs and stored MockBusiness result/call bytes remain; one attempt and one stored effect. Mixed mouse/form/focus and Enter helpers do not establish full keyboard/screen-reader acceptance. This direct-action UI protocol is distinct from the five-checkpoint durable workflow and an independent HTTP receiver.

![Current unknown-purchase warning](../evidence/operator-warning-e2835ac-captures-2026-12-14/operator-1440-light-unknown.png)

[Eight inspected current views and 14-asset receipt](../evidence/operator-warning-e2835ac-captures-2026-12-14/receipt.json) retain clipping/scroll limits. Recovered captures show Verified/reference/one attempt; lower reconciliation events remain off-frame and are asserted in DOM/SQL. All 11 hosted jobs succeed with 86 browser passes including four new operator cases. Exact Python/PostgreSQL/Windows skips and raw report boundaries remain in the release map; overlapping suites are not unique business operations.

## Release and portfolio limits

New source-bound images have separate digests,scan/SBOM hashes,scanner/database/date and21 governed checks each. Default 58 High / 68 Medium / 14 Low / 55 Negligible; experimental 187 Medium / 6 Low. Both HOLD; findings OPEN,no suppression or accepted VEX/risk. Stable advisory/package identity rows are unchanged versus e15a012 despite a newer database,not evidence of remediation or native applicability.

[Earlier e15a012 operations](../RELEASE_REVIEW_STATUS_2026_12_14.md) retain original setup,recovery,worker/lifecycle,restart and burst scopes; no transfer to this CSS source or production capacity/SLO/RPO/RTO. Six actual English–Arabic outputs remain at 1d45433,separate from fixture controls,with independent references/answer judgments pending and no new quality score. Supported remediation/security/native provenance,full accessibility and authorized customer/IdP/managed-secret/cloud/production acceptance remain pending.

The 216-function catalogue is design scope. Both PRs remain draft; older overlaps should be superseded only after coherent review. Testing stays archived with its NEXUS proposal in app docs; other-project drafts remain local. Primary installation/state/settings/credentials/services unchanged. No merge,primary schema upgrade,paid resource or deployment. Synthetic local/hosted verification is not production acceptance.

## Current-source document-answer fixture controls — 14 December

[Current-source document-answer fixture replay](../acceptance/AI_FIXTURE_REPLAY_2026_12_14.md) passes 36 controls, six complete source/provider/API trace bindings and three offline tamper-rejection checks. Six canned dispatches, zero actual model calls and zero real network attempts; one existing TestClient warning. Authorized retrieval and missing/deleted-source application withholding are controls, not model grounding/citation/refusal/language quality. Artificial fixture usage 600/72 and raw timings are not model usage/latency. Historical six actual outputs and unfilled review worksheets remain at 1d45433; independent English–Arabic review stays pending, with no quality score or new CI/image/model run. Disposable state removed; both image holds and external gates remain.

## Current-source loopback HTTPS and stale-claim verification — 14 December

[Eight current-source local recovery cases](../acceptance/LOOPBACK_HTTPS_RECOVERY_2026_12_14.md) pass with zero failures/errors/skips and one existing TestClient warning. The governed real loopback HTTPS case requires independent approval, rejects an untrusted CA, preserves a committed purchase after connection loss and recovers via one POST/one GET with original stored receiver bytes and action audit. Separate raw receiver contract deliberately uses three POSTs/one GET to check duplicate 200/conflict 409; it is not the recovery algorithm. Six unchanged in-process stale-worker cases force disposable row lease expiry and fence late success/timeout/rejection before/after reconciliation; they are not real-TLS or OS-crash tests. Suite 134.300s/runner 136.550s includes fixture/TLS/thread/SQL overhead,not latency/SLO/RPO/RTO. Certificates/private keys/state removed. No product/CI/image/model change or customer/production acceptance; both image holds and independent gates remain.
