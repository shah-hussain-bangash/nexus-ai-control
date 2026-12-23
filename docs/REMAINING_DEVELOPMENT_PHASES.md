# Remaining development and acceptance work

Selected scope on 21 December 2026: synthetic reference integration. The
[eight-phase validation run](EIGHT_PHASE_SYNTHETIC_VALIDATION.md) supplies
repeatable, measured regression evidence for the existing source foundations.
Its pass result does not close missing software or production acceptance.

| Phase | Available foundation and selected verification | Still required |
| --- | --- | --- |
| 1. Procurement integration | Business v1 reference gateway, typed HTTPS adapter, scoped operation receipts and reconciliation tests | Choose and implement the customer ERP/resource mapping; accept the contract against its approved sandbox. |
| 2. Governed execution | Independent approval, current tool/reviewer checks, durable state, persisted timed checkpoints, claim recovery and late-result protection | Customer workflow acceptance; general graph/parallel/planning and compensation behavior where needed by the chosen workflow. |
| 3. Document AI | Reviewed ingestion, opt-in Linux parser container, independent required ClamAV gate with rescan/publication checks, bilingual retrieval controls, current-source permissions and synthetic evaluation | Representative documents and quality targets; source synchronization; production signature-feed/scanner and parser runtime/image acceptance. |
| 4. Identity/infrastructure | Scoped accounts/environments, session revocation, SSO-binding controls and secret-input checks | Deployed MFA/IdP acceptance, automated identity lifecycle, managed secret custody/rotation and deployment-enforced network policy. |
| 5. Model/cost | Provider deadline/failure handling, admission/spending controls and usage records | Live provider and invoice reconciliation acceptance, representative answer evaluation, required provider-specific fallback/streaming. |
| 6. Audit/retention | Audit history, optional signed metadata, holds/removal receipts and offline verifier tests | Trusted signing-key custody/rotation, immutable off-host archive and approved general retention rules. |
| 7. Operations/recovery | Monitoring/alert routing foundations, encrypted snapshots, opt-in declared-writer backup scheduling and isolated synthetic recovery including reference grants/revisions/approval continuity with observed fixture-stage timings | Target maintenance-schedule/service acceptance, deployed supervision/alert delivery, off-host custody and measured restore/data-loss targets. |
| 8. Release | Staging preflight, deployment tooling, launcher tests and existing frontend/browser/image CI | Real target staging, security/load/accessibility review, rollout/rollback rehearsal and dated release decision. |

## Evidence to use

1. Read the exact-source GitHub Actions run and its phase report/JUnit artifacts.
2. Review skipped/failed cases and open implementation requirements.
3. Supply target-specific evidence in the existing
   [sandbox](acceptance/EXTERNAL_SANDBOX_VERIFICATION.md) and
   [staging](acceptance/STAGING_ACCEPTANCE_RECORD.md) records.
4. Keep the [generated roadmap](PRODUCTION_ROADMAP.md) as the source of workstream
   states. Do not mark a workstream complete from test counts or this document.

Current source increments include phase orchestration, timed-workflow controls,
due-poll monitoring and an opt-in isolated parser container. They do not remove
runtime timeouts or provide production sign-off. General enterprise features listed
above remain development work even with a fully passing synthetic run.

## Connected-journey inspection and priorities — 21 December 2026

The review used main `be0383df7001c6ceff77a6727669a4e06fdd7cbe`.
The supplied workspace and partial legacy checkout have no Git metadata; they
cannot establish an uncommitted Git diff. Repository branches/PRs were inspected
through GitHub; development uses isolated disposable source copies and a focused
branch. Existing operator databases and unrelated local files are not inputs.

| Capability | Classification and evidence boundary |
| --- | --- |
| Scoped sessions, membership, payload-bound approvals, worker authorization, uncertain-outcome reconciliation | Implemented; selected control/dispatch/durable regressions are the verification entry points. Full-suite results remain separate from focused checks. |
| Saved document-grounded model proposal to governed purchase | Simulated reference journey. Inspection reproduced a stale-document purchase dispatch after approval. The proposed repair pins document/passages through review and action envelopes, then checks current authority before new work. |
| NAWA native handoff and independent native application membership | Missing on current main. PR #120 contains a proposed `nawa-reviewed-evidence-v0.1` schema explicitly labelled unimplemented. The inspected public NAWA portfolio tree exposes no implemented NEXUS transport contract. NEXUS login does not establish NAWA access. |
| Synthetic source synchronization | PR #132 is independently reviewable and does not supply a customer connector. Its disposition and exact checks must be read from GitHub. |
| Target identity, provider, immutable archive, operational recovery and release | Blocked on target-specific acceptance listed above; synthetic results do not close these gates. |

| Priority | Deliverable | Acceptance criteria |
| --- | --- | --- |
| 1 | Carry document evidence authority from saved proposal through approval and dispatch | Changed versions, deleted sources, corrupt passages and lost requester/reviewer access prevent new effects; low-value policy-allowed purchases retain independent workflow review; unchanged requests execute; uncertain effects remain reconcilable without replay. |
| 2 | Verify the bounded [reference evidence handoff](../contracts/reference-reviewed-evidence-v1.md), then implement native NAWA mapping | Versioned reference envelope, explicit producer/consumer grants, changed/withdrawn evidence handling and one connected synthetic journey. Native NAWA authentication, independently administered membership and external document mapping remain separate acceptance/development work. |
| 3 | Complete target acceptance and measured operations | Named consenting reviewer, approved sandbox/provider, dated source/image/schema, representative workload, observed latency/recovery, release decision and rollback rehearsal. |

PR #120 overlaps worker/runtime work and includes proposed NAWA documentation;
it must be rebased/reviewed against this repair before integration. Older open
review-slice PRs are not instructions to merge their entire historical chains.
The current repair adds no schema migration, new framework or external service.

The reference handoff is a dependent source increment above PR #133; it is not a claim that native NAWA integration is complete. Its contract has a distinct reference-only identifier. No external application access is inferred from workspace sign-in.


## Reference handoff operator milestone

The existing Agent execution screen now supports selecting explicitly entitled
reference evidence, reading its pinned document passage, reviewing the exact
typed synthetic purchase, and queueing an ordinary durable workflow. Both
independent approval gates remain in force. It also recovers an original run
after a lost response and can fence an uncommitted pending key against delayed
arrival. Matching retries recover immutable receipts after evidence withdrawal;
new effects still revalidate current authority.

This is a local synthetic integration milestone, stacked on the reference
handoff and proposal-authority changes. It does not close native NAWA
authentication/entitlement mapping, customer ERP acceptance, representative
document evaluation, consenting-human review, deployment or production readiness.
See [the reference contract](../contracts/reference-reviewed-evidence-v1.md)
for reproduction, operator behavior and the bounded cancellation storage limit.


## Explicit reference access administration

Local synthetic owners can review producer/consumer grants in the existing
Workspace settings member screen. Saved and proposed flags, member, environment
and expected grant version are shown before confirmation. A reason is required;
unchanged flags cannot be submitted. Stale or unconfirmed outcomes require
refreshing saved state, with no automatic resend. Both grants default to absent.

Changing a member's combined grant version invalidates that member's earlier
consumer authority and evidence they published. Other consumers can retain their
own valid access when only a different consumer's grant changes. Restoring the
same flags does not restore the affected authority; a fresh reviewed event
revision is required. This console change uses the existing API, creates no
native NAWA membership, changes no document ACL and makes no approval decision.
It remains a dependent source increment above the reference review console.


## Owner-operated synthetic publication

The Document library now lets a local synthetic owner with an explicit producer
grant read a pinned source passage, choose explicitly granted consumers, preview
bounded reference metadata and publish the initial reviewed event. This connects
the existing access settings, document upload, consumer review and governed
purchase journey through the console. It copies no source text into the event
and makes no native NAWA reviewer claim.

One unconfirmed metadata envelope is retained per account/workspace/environment
in this tab for exact replay. Historical own-receipt recovery remains possible
after producer revocation or source loss; new publication still checks current
authority. Only a server-refused expired original can be retired as expired;
future clock skew remains unresolved. Subsequent reviewed revisions and withdrawals are available through the owner
console and the existing event API. Native application transport, independent
external identities, representative document quality, consenting-human review
and target deployment acceptance remain open.


## Reviewed reference withdrawal

Document Library now shows only the current account's published reference
metadata in the active environment. Eligible withdrawals preserve the exact
source/recipient pins, advance one revision, require a fixed reason and explicit
review, and use the existing event API. Previously submitted metadata remains
readable to its author after source loss without restoring source access.
Withdrawal remains possible without re-reading a deleted source.

Unconfirmed withdrawals retain the exact metadata for original-delivery
recovery. A permanently refused envelope is retired with an explicit
not-confirmed result; changed state needs a fresh review. No automatic
replacement, durable-run cancellation, purchase reversal or external application
membership is introduced. Native NAWA and target-specific acceptance gates remain.


## Fresh reviewed revisions through the console

Owners can select their published evidence, read a current source, explicitly
choose current consumers and confirm the next reviewed revision. The evidence
identity is retained, the revision advances by one and the existing limit of
20 remains. A new review does not revive older workflow pins, repeat purchases
or restore revoked application/document grants.

The console preserves original metadata for lost-response recovery at later
revisions. Stale review attempts are refused without an automatic new identity
or replacement review; current history must be refreshed and selected again.
The tested local lifecycle now includes initial publication, withdrawal,
source replacement, a fresh reviewed revision, blocked old-workflow approval
and a new independently approved synthetic purchase. These are simulated
identities/documents and decisions, not native NAWA or production acceptance.


## Recovered reference-governance state

The disposable [reference-state recovery drill](SYNTHETIC_REFERENCE_RECOVERY.md)
recovers encrypted synthetic control/business snapshots into a new SQLite copy.
It verifies that explicit grants, withdrawn revision pins, pending approvals and
cancelled queue intents keep their semantics after recovery. Only the recovered
copy receives the second independent approval and one verified synthetic effect;
the source stays unchanged and further polling/recovery does not duplicate it.

The report records observed synchronous fixture stage durations, without
accepting a production recovery-time or data-loss target. No native/customer
system, active database, deployment cutover or operator key is used. Existing
recovery/readiness workstreams remain partial until their target acceptance
evidence is supplied.


## Versioned aggregate reference coverage

The aggregate reference-coverage increment introduced selection version 2, expanding
from 38 to 46 regression files. It includes reference handoff/publication history,
proposal source authority, pending-intent recovery, backup scheduling and the
restored-reference-state drill. Plans and saved reports identify exact selected
files and distinguish a requested subset from all eight phases.

These are additional verification entry points for existing source increments.
Observed results must be read from the exact-source run; a declared file list is
not execution evidence. The fixed phase time limits, skip/failure handling and
false development/customer/production acceptance flags remain in force.
Native NAWA mapping and target acceptance above remain open. See
[eight-phase validation](EIGHT_PHASE_SYNTHETIC_VALIDATION.md).


## DOCX quotation table context

DOCX intake now preserves logical main-body table rows and cell positions in
the existing review text, with bounded literal bilingual values and fixed
failures for unsupported table structures. Human review, source provenance,
ACLs, cancellation and expiry remain in force. This improves synthetic
quotation review; it does not evaluate totals or accept representative document
quality, rendering fidelity, OCR, customer or production gates.
See [DOCX table intake](DOCX_TABLE_INTAKE.md).


## Source-linked quotation arithmetic

Operating readers can compare manually entered quotation line amounts, subtotal,
one entered tax rate and grand total from an indexed source. The stateless
calculation uses explicit decimal rounding, current source version/hash and
existing access scope. Editing inputs invalidates the prior comparison and
requires renewed confirmation. No approval, purchase, saved receipt or automatic
number extraction is introduced.

This is selected synthetic document-quality tooling, not acceptance of source
facts, legal tax treatment, customer quote formats or independent human review.
See [quotation arithmetic review](QUOTATION_ARITHMETIC_REVIEW.md).


## Private quotation review snapshots

The quotation review can export its entered values and fresh calculation into a
private unsigned JSON snapshot. The export request repeats current source,
scope and operating-reader checks. Browser validation pins the file to the exact
entered request and account context, checks its checksum and refuses unexpected
fields or approval/acceptance claims. Closed or superseded requests cannot
trigger a later download.

This is an explicit download of private descriptions and amounts. It saves no
server-side quotation receipt and supplies no signature, immutable archive,
retention service or purchase approval. The indexed text version/hash identifies
the source snapshot at request time; later access or content changes are not
reflected in an already downloaded file. See
[quotation arithmetic review](QUOTATION_ARITHMETIC_REVIEW.md).


## Offline quotation snapshot consistency

A standard-library-only command checks the exported quotation format, checksum,
independently supplied account/source labels and the exact arithmetic. The API
and offline verifier share the same bounded input contract and calculation
implementation. Matching arithmetic, recorded differences and invalid packets
have distinct exit statuses.

The verifier reads only the selected file and loads no API, database, provider
or runtime settings. It does not authenticate labels or attest current source
state, actual human review, supplier/tax validity, purchase authority or target
acceptance. See [quotation review](QUOTATION_ARITHMETIC_REVIEW.md).


## Two-source mapped quotation comparison

An operating reader can manually map one basket across two current readable
source quotations and compare exact price arithmetic. Both sources and ACLs are
read in one database query; unsupported scope/arithmetic differences withhold
combined price deltas. Editing inputs invalidates prior results and confirmation.

No supplier recommendation, verified semantic mapping, saved comparison,
workflow or purchase approval is introduced. Customer quote quality, supplier
identity/terms and target acceptance remain open. See
[two-source comparison](QUOTATION_COMPARISON.md).


## Offline comparison consistency

The private two-source comparison export now has its own standard-library
verifier. It checks independently supplied ordered source/version/hash/label
pins and basket references, recomputes both arithmetic reviews and the comparison,
and distinguishes comparable, incompatible and invalid packets by exit status.
The API and offline command share their calculation and bounded input contracts.

The file remains unsigned and historical. No live source access, freshness,
supplier/item validity, actual independent review or purchase authority is
established. Signed archives, immutable retention, native/customer integration
and target acceptance remain open. See
[offline comparison verification](OFFLINE_COMPARISON_VERIFICATION.md).


## Quotation keyboard result navigation

Single-quotation and comparison outcomes now receive visible heading focus,
with linked source/authority descriptions. Connected Chromium cases cover
matching and incompatible outcomes, native dialog Tab boundaries, Escape,
return to the opening control and delayed-response focus protection.

This advances the selected phase-8 accessibility foundation while preserving
all workstream states and acceptance gates. Screen-reader, other-browser,
contrast, zoom/reflow, device and representative application-wide acceptance
remain open. See [quotation keyboard review](QUOTATION_KEYBOARD_REVIEW.md).


## Narrow quotation tables

Single and comparison quotation dialogs now constrain their forms/source text
to the dialog width and expose wide amounts in named keyboard-scroll regions
with explicit row/column headers. Additional Chromium viewport regressions
cover 320 px and 640 px single, comparable and incompatible outcomes.

This is a further phase-8 UI foundation, without changing workstream delivery
states or accepting actual devices, zoom, other browsers, screen readers or
production deployment. See [quotation keyboard review](QUOTATION_KEYBOARD_REVIEW.md).


## Quotation browser-engine verification

The focused quotation workflow now has independent Chromium, Firefox and WebKit
Linux jobs running the same 38 journeys, with explicit engine selection and
separate JUnit artifacts. Assertions for downloads, offline checking, keyboard
behavior and narrow layouts remain identical across engines.

This expands the phase-8 verification entry point without changing delivery
states or accepting installed browsers/devices, screen readers, application-wide
accessibility, native/customer integration or production deployment. See
[quotation browser matrix](QUOTATION_BROWSER_MATRIX.md).


## Explicit typed quotation numerals

Quotation forms now offer a literal Arabic-Indic/extended-digit and decimal
separator preview, with explicit apply, whole-preview refusal of unsupported
notation and renewed source-review confirmation before calculation. The API,
exact arithmetic, source pins and evidence formats remain unchanged.

This supports manual bilingual entry, rather than OCR recognition or correction.
Naturally spaced/grouped financial notation, unfamiliar supplier layouts,
representative bilingual validation, independent review and target acceptance
remain open. See [typed quotation numerals](TYPED_QUOTATION_NUMERALS.md).


## Committed-source refresh before reference review

Document upload/replacement now retains its busy dialog through the post-write
source refresh. Acknowledged writes clear the old selection; failed detail reads
leave it unavailable for review without resubmitting the write. Superseded detail
responses cannot overwrite newer selections. Successful deletion also invalidates
pending detail replies so they cannot refill the deleted source. Historical
reference metadata remains unchanged. The reference-revision lifecycle
still requires explicit current-source review and both independent approval gates.

See [source refresh behavior and regression evidence](REFERENCE_SOURCE_REFRESH.md).
This repairs a broader-CI source-refresh race without changing source authority,
workstream delivery states, acceptance counts or production readiness.
