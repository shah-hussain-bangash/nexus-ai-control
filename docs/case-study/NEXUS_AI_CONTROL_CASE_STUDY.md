# NEXUS AI Control: governed procurement case study

Shah Hussain Bangash · [Application draft PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120)

NEXUS governs one synthetic USD 12,500 purchase from authenticated requester through independent workflow/business review, policy evaluation, queued execution, acknowledgement and correlated audit. The engineering problem is preserving current authority while recovering uncertain effects without blindly repeating a purchase.

Assessed application **ce645280d3252b027fe0e067264292825175ac88**, schema 12, console 0.16.2. [All eleven jobs passed](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48790092919); [exact source/image/report identities and gates](../RELEASE_EVIDENCE_MAP_2026_12_11_REJECTION_EXPLANATION.md) distinguish runtime from later documentation. This is a bounded portfolio demonstration, not customer adoption or production acceptance.

## Authority and recovery decisions

The requester enters the action manually. Authorized document retrieval can support the decision; the model neither plans nor approves the purchase, and retrieved text is not automatically included in the approval hash. Separate requester/reviewer/auditor authority is enforced. Dispatch rechecks current requester/reviewer eligibility, scoped tool validation/version, environment/grant, agent generation, policy, immutable payload, destination and approval expiry. No later authorization change can undo an already sent effect.

The SQL action is a small durable outbox, with separately running worker claims and completion fencing. This keeps a bounded local system inspectable without introducing a broker; it does not establish multi-host capacity or independent worker-heartbeat monitoring. SQLite/reference policy/local synthetic connector are default; PostgreSQL, OPA and fixed HTTPS Business v1 adapter have separate implemented/tested boundaries. Receiver idempotency and authoritative lookup remain obligations of that adapter contract. No universal exactly-once guarantee is claimed.

## Latest fix and current proof

The business rejection state was correct, but a stale approval-threshold/retry explanation hid the reviewer's decision. Active-step/status checks now explain workflow rejection and rejected business actions separately, preserve earlier completed steps and require a new review for a new request. Backend states, dependency pins and schema remain unchanged. One expected before-fix message failure and eight final rejection passes are retained. Workflow rejection has no purchase action/approval; purchase rejection retains rejected action/approval with zero purchase attempts. Both retain one supplier lookup/call and no purchase result.

Four additional local default-UI completions at this same source pass with five completed checkpoints, independent workflow/business approval, one supplier result, one verified purchase result, two total mock calls and one purchase attempt. Creation/reviews occur in the production-built UI; the separate OS worker advances naturally. Probe SQL is read-only; no API fixture admission, direct worker functions or forced clock/poll changes. These inspect actual MockBusiness effects/audit, not an external customer purchase table.

![Completed default procurement](../evidence/rejection-explanation-ce64528-completion-captures-2026-12-11/complete-1440-dark-final.png)

![Explicit rejection explanation](../evidence/rejection-explanation-ce64528-captures-2026-12-11/reject_purchase-390-light-final.png)

Eight additional overlapping notice-text contrast cases pass at a minimum 7.191:1 light/12.047:1 dark, with one probe-only Python warning recorded. This is not a complete contrast/focus assessment. Fifty-six current sanitized captures have source/assets receipts; five selected visual reviews record viewport limits. Hosted browser 68 cases include the 8 new rejection cases and 12 retained durable cancellation cases. All eleven current jobs pass; six raw JUnits retain exact skips and overlapping scopes. Current PostgreSQL fixture restore/SQL-conflict rollback and native Windows shutdown are bounded checks, not deployed cutover/RPO/RTO or abrupt crash acceptance. Earlier source 7649459 keyboard and default-worker-replacement records keep their own scopes. No full keyboard/contrast or actual screen-reader/device/RTL acceptance is claimed.

## Release and portfolio limits

Both freshly rebuilt/scanned images remain HOLD: default 58 High/68 Medium/12 Low/55 Negligible; experimental 188 Medium/6 Low. Current-source SBOMs, scans, identity digests, scanner/database versions/dates, vendor-row and selected native/payload correlations are linked in the release map. No old scan is transferred, no finding suppressed/waived/closed, and no applicability/risk acceptance invented. Prior cryptographic dates/trust limits remain; exact compiler/header/source-to-binary provenance is pending. Exact-image local filesystem checks remain skipped after current identifiers were not found.

[Current fresh disposable Windows setup](https://github.com/shah-hussain-bangash/ai-security-governance/blob/5ef1909389b02c541eccab285a0818db7bacb962/projects/nexus-ai-control/evidence/rejection-explanation-ce64528-2026-12-11/fresh-local-setup.json) passed installation/build/schema 12 and an in-process governance smoke, with 14 production assets matching the capture build; credentials/state/dependencies/caches were removed. This is a local Git-object clone, not a fresh GitHub download or OS-worker/recovery acceptance. Earlier recovery 45cd82f, workload 76255f2 and actual-model b676f65 records retain original sources/dates/limits. Six actual English–Arabic outputs retain frozen source/prompt/response/citation traces, separate from canned fixtures, with no independent quality score; qualified reference/answer review remains pending per user instruction. Authorized customer/real IdP/managed-secret/cloud/representative operations/production acceptance remains pending.

The 216-function catalogue is design scope, not 216 shipped services. PR115→116→118 ancestry and PR119's separately based reviewer guard/test are preserved. Recommend superseding overlaps only after candidate review; both current PRs stay drafts and older PRs stay open/unmerged. No merge, primary upgrade, paid resource or deployment. Next release decision is independent security disposition/remediation. [Fresh local setup](../../README.md#run-in-a-fresh-local-workspace) · [Roadmap](../PRODUCTION_ROADMAP.md).
