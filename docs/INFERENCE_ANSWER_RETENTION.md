# Reviewed retention of stored inference answers

The Models/Usage dashboard includes an owner-only **Stored inference answer
retention** panel. It provides explicit preview-bound removal of old completed
call answer text and citation excerpts. It is disabled by default and never
schedules deletion.

## Removed and preserved data

Applying a valid preview removes exactly the `answer` and `citations` fields
from selected completed inference-call results. The result gains an
`answer_retention` marker containing removal time and the saved plan ID.

The call row, status, original request/key hashes, author/model identity,
accounting period, rates, reservations, charged amount, token counts, duration,
provider request reference and spending/uncertainty control context remain.
Original audit events, source documents, independently saved evaluation records,
downloaded copies, database backups and provider-side records are unaffected.
This is targeted answer/excerpt retention, not complete personal-data erasure,
accounting retention, provider deletion or legal-compliance certification. This
is logical application-level field removal, not secure erasure of database
pages, journals/WAL files or other physical storage remnants.

Normal call reads, runtime/history views, original-intent replay and receipt
recovery return an explicit answer-removed message rather than an answer. They
still identify the same call and never redispatch it. Removal does not release
holds, settle usage or change budget totals. Search over answer text can no
longer match the removed text. Existing hashes are retained to prevent a saved
intent from turning into a new provider request.

## Eligibility and review

Owners select a minimum age of 7–3650 whole days since **call creation**, not
completion or last access. The default is 30 days. Only completed calls with
retained answer/citation fields qualify. Pending, unknown and reconciled calls
are excluded, as are future/invalid creation times and previously removed
payloads. Changing the policy does not itself remove data.

Owners can protect/release individual completed-call payloads with versioned
holds and a reason. Holds apply only to this removal tool. Up to 500 hold
records are retained per environment; existing records can still be updated at
that bound. A hold change, including hold-then-release, invalidates older previews
that referenced its earlier version.

A preview selects up to 100 oldest eligible unheld calls from the current
workspace/environment. Inventory is paginated, and previews indicate whether
more candidates remain. Holding an older call does not prevent selection of
later unheld calls. A saved preview never expands to include newly arriving
calls; further batches require separate previews and confirmation.

A preview expires after 15 minutes. Apply requires a fresh current policy,
the exact saved payload/accounting fingerprints and hold versions, a new
10–500 character reason, CSRF and the exact phrase:

```text
REMOVE REVIEWED INFERENCE ANSWERS
```

The transaction locks and verifies **every** saved target before changing any
call. A changed target, hold, policy or expired preview removes nothing.
Repeated apply with the same body returns the original receipt. A different
body for an already applied plan is rejected. The operation cannot be undone
by this tool. It does not restore from backups or erase backup copies.

## APIs

All routes require current owner permission in the selected environment:

- `GET /v1/inference-answer-retention?offset=0&limit=25`: current policy,
  metadata-only inventory and latest 20 preview/application receipts.
  Maximum inventory page size is 50. No answer, excerpt, provider reference,
  intent hash or payload fingerprint is returned in this inventory.
- `GET /v1/inference-answer-retention/history?kind=policy`: paginated policy
  revisions; `kind=plan` returns preview/application receipts. Default page 20,
  maximum 50. Internal payload fingerprints and intent hashes are omitted.
- `PUT /v1/inference-answer-retention/policy`: expected version, enabled flag,
  minimum age and reason, with an idempotency key.
- `PUT /v1/inference-answer-retention/holds/{call_id}`: expected hold version,
  held flag and reason.
- `POST /v1/inference-answer-retention/plans`: expected policy version and
  reason, with an idempotency key. Preview only; no removal.
- `POST /v1/inference-answer-retention/plans/{id}/apply`: expected policy
  version, exact confirmation and reason.
- `POST /v1/inference-answer-retention/{policy|plan}/recover`: own original
  operation receipt by intent key. Recovery does not reactivate an earlier
  policy, create a new preview or apply removal.

Policy and plan history are bounded to 200 receipts each. The final policy slot
is reserved for disabling; history is never silently deleted. Holds and receipts
reuse existing schema 12 WorkbenchRun storage and are excluded from generic
workbench results. No migration, dependency, environment setting, provider call,
background worker or automatic deletion is introduced.

## Focused development verification

```text
python -m pytest tests/test_inference_retention.py tests/test_inference.py tests/test_inference_documents.py tests/test_billing_reviews.py -q
```

Disposable checks cover normal mocked inference through removal and original
intent replay, unchanged accounting, explicit tombstones, scope/permission
boundaries, exact ages, unresolved exclusions, holds, stale/expired previews,
atomic rejection, bounded batches, own recovery, strict input and final-slot
disabling. No actual application database or provider is contacted.

This source increment does not establish an organization-wide retention
schedule, immutable off-host archive, live-provider acceptance or production
readiness. Full acceptance, merging and deployment remain separate work.
