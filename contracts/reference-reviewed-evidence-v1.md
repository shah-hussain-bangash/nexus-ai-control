# Reference reviewed evidence — version 1

Contract identifier: `reference-reviewed-evidence/1`. This is an implemented
**local synthetic** NEXUS contract. It is distinct from the proposed native NAWA
envelope in PR #120; no compatibility with an unimplemented native transport,
external login, signature or NAWA reviewer identity is asserted.

The source system is exactly `nawa-reference`. The source points to a pre-existing,
permission-controlled NEXUS document mapped by the reference caller. It carries
metadata only; it does not upload, parse, extract or copy document contents.

## Application access

A policy administrator explicitly configures reference application grants:

`PUT /v1/reference-evidence/entitlements/{user_id}`

Body: `expected_version` (strict integer, initially 0), `producer` and
`consumer` (strict booleans), and a visible `note` of 5–500 characters.
Local synthetic owners can manage these explicit grants in **Workspace settings →
Reference application access**. The console shows the saved version and proposed
producer/consumer flags, and requires a visible reason and review confirmation.
The API remains authoritative: a stale version is refused. An unconfirmed save
requires refreshing saved access before any further edit; the console never
resends automatically. Refreshing reports current state rather than attributing
an unconfirmed operation to a particular response. Delayed old-version writes
cannot overwrite a newer recorded change. Changing a member's combined grant
version invalidates their earlier consumer authority and any evidence they
published. Changing a different consumer alone does not remove other consumers'
valid authority.

Workspace sign-in, an owner role or document access alone creates neither grant.
This registry is a reference application boundary, **not native NAWA membership**.

The publisher needs an active producer grant, current workspace/environment
membership and source read access. Every named subject needs an active consumer
grant when reviewed evidence is received. New action requesters/reviewers need
current consumer grants, named-subject scope and independent document read access.
Granting consumer access never adds a document ACL grant. Named consumers can
see their event's recorded status, but source identifiers/hashes are withheld
when the underlying source is not currently readable. The `evidence_current`
field additionally checks current publisher/consumer authority, revision and
expiry; it does not approve an action. Received events freeze the publisher's
and named consumers' reference grant versions. Changing and restoring a grant
cannot reactivate an older review; a fresh reviewed revision is required. These
authority snapshots are server-owned and cannot be supplied in an event.

## Event schema and delivery

`POST /v1/reference-evidence/events` uses an authenticated local session and CSRF
protection. Raw JSON is limited to 16 KiB and requires one application/json content
type, UTF-8, unique keys, finite numbers and bounded nesting. The application's OpenAPI generates the strict request schema from the
`Message` and `Source` models. Unknown fields are rejected.

| Field | Constraint |
| --- | --- |
| schema_version | Exactly `reference-reviewed-evidence/1` |
| event_type | `evidence.reviewed` or `evidence.withdrawn` |
| evidence_id | Canonical lowercase UUID, reserved within workspace/environment |
| revision | Strict integer 1–20; advances by exactly one |
| source.system | Exactly `nawa-reference` |
| source.document_id | Existing NEXUS opaque ID, 1–64 safe characters |
| source.document_version | Strict integer 1–2147483647 |
| source.document_sha256 | Lowercase full-text digest |
| source.chunk | Strict integer 1–2147483647, one-based passage position |
| source.sha256 | Lowercase passage digest |
| subject_ids | 1–30 distinct explicitly entitled local reference subjects |
| issued_at, expires_at | Strict Unix seconds; positive lifetime at most one hour |
| review_ref | Required only for reviewed evidence; opaque producer assertion |
| withdraws_revision, reason | Required only for withdrawal; exact current reviewed revision and fixed reason code |

Only five seconds of forward clock skew are permitted; expired new messages are
rejected. The authenticated producer identity, not the claimed review reference,
owns the reserved evidence identity.

Identical redelivery returns its immutable receipt. A changed body at the same
revision, another producer, a missing predecessor or an out-of-order event is
rejected. Replaying an older event never changes the current state. Its replay
response includes the current revision. A later new review after withdrawal needs
the next revision and fresh review reference; it never revives older workflow pins.

Withdrawals match the preceding source and subject set exactly. They remain
possible after the source becomes unreadable or is deleted; requiring a fresh
source read for a revocation would prevent the revocation itself.

Storage is bounded to 100 reserved evidence identities and 20 revisions each per
workspace/environment, with up to 200 explicit entitlement records. Failed
admission creates no receipt or checkpoint. Internal handoff records are excluded
from generic workbench history. Evidence metadata uses existing scoped durable
storage; no schema migration or background synchronization is required.

## Existing governed action journey

1. A permitted consumer calls
   `POST /v1/reference-evidence/{evidence_id}/proposal/preview` with
   `agent_id`, `tool_id` and the existing typed purchase `arguments`.
2. NEXUS checks current event/source authority, the validated tool/grant and
   configured synthetic destination. It builds a bounded workflow with a
   mandatory independent review immediately before the purchase.
3. Queue the same body at `.../proposal/queue`, adding `preview_digest`,
   `reviewed: true`, a visible `note` and the normal `Idempotency-Key`.
   The review binds the evidence revision/digest, source pins, requester,
   agent generation, policy and destination. Changed intent/review note with
   the same key conflicts; the existing run recovery endpoint handles lost replies.
4. The returned run is an ordinary durable run visible in Agent execution.
   Existing checkpoint/business approval, operator controls, audit, result
   verification and reconciliation apply. The event's producer review assertion
   never approves that action.
5. Every new review/action boundary checks current publisher/consumer grants,
   event revision/status/expiry and document/passages. Withdrawal, supersession,
   expiry or revoked access stops new effects. Reference work also cannot
   dispatch after switching to pilot or a customer HTTP connector.
6. Authoritative lookup/reconciliation of an already-uncertain effect remains
   available after withdrawal. No automatic purchase retry is introduced.

Evidence binding version 2 is server-owned. Generic workflow input cannot forge
`handoff_source` or `proposal_evidence`. Version 1 saved-model document pins
retain their behavior. Existing workflow exports validate the version-2 binding
and action/parent equality, but do not authenticate an external producer or
represent this handoff as a model-generated origin.

## Reproduction and limits

The dedicated `Reference evidence handoff` CI workflow runs the new contract and
connected-journey tests plus proposal authority, control-plane and durable
regressions on Linux, Windows and PostgreSQL. Browser checks exercise explicit application access, source reading, both independent
approval gates, committed lost-response recovery after withdrawal, and cancellation
before a delayed queue arrives, alongside the existing proposal/purchase journeys. Tests use disposable users, simulated review decisions,
synthetic documents and the synthetic connector; no live provider or human review
acceptance is claimed.

```text
cd backend
python -m pytest tests/test_reference_handoff.py tests/test_proposal_source_dispatch.py tests/test_durable.py tests/test_control_plane.py
```

Native NAWA producer authentication, independently administered NAWA entitlement
mapping, external document-version mapping, delivery authentication, distributed
transport retry/acknowledgement and customer acceptance remain open. Existing run/action records retain their existing workspace operational-record
access and retention rules. Reference grant revocation does not erase those
historical records or their previously submitted typed arguments. The existing Agent execution modal now includes a local synthetic Reference evidence
request mode, described below; its returned run uses the normal approval and recovery workflow.
No parallel execution engine is introduced.


## Operator review and pending-intent resolution

In local mode with the synthetic connector, open **Agent execution → Start durable
run → Reference evidence request**. Workspace sign-in alone does not provide
consumer access: an administrator must explicitly configure application grants
in Workspace settings or through the existing entitlement API. The selector shows only named, entitled
consumer evidence; unreadable source details are withheld. Read the versioned
passage, select current evidence, enter the typed purchase inputs, preview the
exact server-built workflow, then add a visible review note and confirmation.
Changing an input or selected revision discards its preview. Recorded producer
review does not satisfy either independent approval gate.

A matching queue retry returns its original immutable run before evaluating
new-source admission, even after withdrawal or application grant revocation.
This recovers a receipt; current worker/approval checks still prevent newly
unauthorized effects. Changed intent under the same key conflicts.

The tab stores only the scoped recovery key, fingerprint and creation time,
not purchase fields or review notes. An uncertain reply blocks another create
until the operator recovers the original run or cancels the pending key.
`POST /v1/reference-evidence/cancel-pending`, body `{"key":"original-key"}`,
requires an authenticated operator and CSRF, and serializes with queue admission.
If already committed it returns `{id,status,run}` unchanged. Otherwise it returns
`{id,status:"cancelled",run:null}` and records a cancellation fence; any delayed
reference queue with that key is refused. Repeated cancellation returns the same
receipt. This does not cancel a recorded run or undo an external effect.

Cancellation fences are scoped to account, workspace and environment, hidden
from generic workbench history, and bounded to 250 records per environment.
They do not expire automatically: reaching the limit refuses further new fences
while existing receipts and ordinary run recovery remain readable. Native
application integration and production storage lifecycle acceptance remain open.


## Owner-operated first publication

Local synthetic owners can use **Document library → Publish reference evidence**
to create an initial reviewed event for an inspected source. The console requires
an explicit producer grant, an exact current indexed passage, 1–30 explicitly
granted active reference consumers, a 5–60 minute lifetime, a metadata preview
and explicit review confirmation. No recipients or application grants are added
automatically. Consumer document permissions are still checked independently at
use. This owner interface uses the existing owner directory; producers without
owner directory access retain the existing event API.

The console creates a fresh evidence UUID at revision 1. It sends only source
identifiers/digests, selected consumer IDs, timestamps and an opaque console
review reference. It copies no document passage into the event. This records a
local producer assertion and does not authenticate a native NAWA reviewer or
approve a purchase. Owners can review subsequent revisions and withdrawals in Document Library as
described below. The existing event API remains available to producers.

An unconfirmed delivery saves one immutable metadata envelope per account,
workspace and environment in this tab's session storage, capped at 16 KiB.
This differs from the queue recovery record described above: publication
recovery retains source identifiers/digests, consumer IDs, timestamps and the
review reference, but no document text, names, emails or credentials. Protect
the browser session according to workspace policy. Closing the panel does not
cancel delivery; clearing browser storage or closing the tab can lose this
local recovery record. No new publication is permitted in this console while
that context's original delivery is unresolved.

Retry resends the exact original metadata and receives the same immutable
receipt. A currently authenticated member in the original workspace/environment
can recover their own matching recorded event after producer-grant removal or
source deletion/expiry. This is historical receipt access, including previously
submitted source identifiers/digests, rather than renewed publication or source
read permission. Changed bodies or another account cannot adopt that receipt.
Every unrecorded event still requires current producer and source/consumer
authority before admission.

Receipt lookup precedes time checks. An expired unrecorded event returns
`REFERENCE_EVENT_EXPIRED`; the console can retire that original delivery after
the server refuses it. Future clock skew returns the distinct
`REFERENCE_EVENT_CLOCK_SKEW` and retains the original metadata. Other unconfirmed
errors also keep it for resolution, with no automatic resend or silent change
of event identity. A receipt proves recording only; consumers must still check
current evidence authority, and both independent approval gates remain.


## Own published metadata and reviewed withdrawal

`GET /v1/reference-evidence/published` lists up to 100 current reference states
authored by the signed-in account in the current workspace/environment. It
requires current authenticated workspace/environment membership, rather than a
current producer or consumer application grant. This is historical own-record
access. Other authors' records are not included. Returned state IDs are not the
immutable delivery receipt IDs.

The response includes the existing reference view, the original producer ID and
subject IDs, and a current informational `can_withdraw` flag. It retains previously
submitted source identifiers/digests after source deletion or grant revocation.
It returns no source text, recipient names/emails or renewed source permission.
Actual withdrawal admission still checks the producer grant, exact predecessor,
reserved producer identity, source pin and subject set. No new source read or
current consumer grant is required to revoke an existing review.

Local synthetic owners can use **Document library → Your published reference
evidence** to refresh their own history, choose an eligible reviewed revision,
select a fixed reason, preview the next-revision withdrawal and confirm it.
The source pin and recipient set remain unchanged; the new metadata delivery
expires after ten minutes. The existing 20-revision limit applies. Producers
without owner-console access can use the same history and event APIs.

One original withdrawal envelope per account/workspace/environment is retained
in this tab's session storage under a separate withdrawal scope. It shares the
bounded metadata-only storage implementation with first publication, with no
document content or credentials. A lost response retries that exact envelope.
A matching historical receipt remains recoverable after producer revocation.
Closing this view does not cancel delivery or reverse an external effect.

Server refusals for an expired event, an already-occupied immutable revision,
an exact-predecessor withdrawal conflict or an already-reserved different
producer permanently refuse that specific envelope. The console retires that
attempt, refreshes history and explicitly reports that no withdrawal was
confirmed. It does not submit a replacement. A user must review the new state
before another attempt. Future clock skew, a revision gap, permission errors,
network loss and incomplete replies retain the original metadata for resolution.

A confirmed withdrawal invalidates earlier review pins at subsequent approval
and dispatch boundaries. It does not cancel a durable run, undo a purchase, or
prevent lookup/reconciliation of an already-dispatched uncertain effect.


## Fresh reviewed revision after withdrawal or expiry

Local synthetic owners can choose **Review next revision** in their own
published history. The publisher keeps the evidence UUID and advances exactly
one revision, within the existing 20-revision bound. It shows the predecessor
status/source/recipients and requires reading a currently accessible source
passage, explicitly selecting currently granted consumers, previewing metadata
and confirming a fresh review. The new source or recipient set can differ from
the predecessor; the existing event API validates current authority again.

This does not reactivate older workflow/action pins, retry their purchases,
restore application or document grants, or approve new business work. A newly
queued workflow binds the new reviewed revision and current document pins and
still requires both independent approval gates.

Initial publication and later reviewed revisions share the same immutable
metadata delivery slot and existing version-1 browser record format. Existing
initial-publication packets remain readable. Later-revision packets survive
reload even when no predecessor is selected in the UI. Older clients that
understand only revision 1 refuse later-revision packets rather than silently
replacing them; use the matching console/API release to resolve those packets.
No document passage is stored in the delivery record.

A matching receipt returns the submitted revision even if a newer current
revision exists. Immutable event/producer conflicts and server-confirmed expiry
retire the refused envelope with an explicit not-confirmed result. The editor
does not generate a replacement identity or revision automatically. Refresh
published history and select its current row before a new revision attempt.
Clock skew, revision gaps, missing authority and ambiguous outcomes retain the
original delivery for resolution. Closing the review intentionally returns to
the separate new-identity workflow and does not cancel a submitted delivery.
