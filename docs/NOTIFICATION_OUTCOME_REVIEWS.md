# Owner reports about uncertain notification outcomes

Operations → Signals includes an owner-only **Owner review of uncertain
notification outcomes** panel. It records an investigation without pretending
to settle delivery through a receiver API. No receiver is contacted by this
feature, and recording a report never sends, retries or requeues a notification.

## Reports and original transport state

Owners can select an unknown notification, or a pending notification at least
five minutes after admission/claim, and record one of:

- Owner reports receiver receipt (`reported_received`).
- Owner reports no receiver receipt (`reported_not_received`).
- Still undetermined (`undetermined`).

Each report requires a reference label of 3–200 characters and an investigation
reason of 20–1000 characters. The reference is stored as plain text: it is not
fetched, uploaded, validated against a ticket system or independently verified.
No report claims authenticated receiver evidence, human delivery or production
acceptance. Do not put secrets in these fields.

The original notification status, signed payload, attempt metadata, idempotency
protection, routing episode and earlier reviews remain unchanged. A report of
nonreceipt does not make an old event sendable again. Queued, cancelled and
accepted transport intents cannot receive uncertain-outcome reports through
this feature. A pending automatic event uses its actual `claimed_at` time for
the grace period; time spent waiting in the queue does not count. Invalid or
future claim timestamps are not eligible.

## Revisions, concurrency and stale state

Reports are append-only. A correction creates the next version and links the
preceding report; the original remains intact. Every new report pins both the
latest review version and a current transport snapshot. The server serializes
owner writes and locks the notification before validating these values. Changed
transport data or another owner's report rejects a stale submission.

Transport can still settle after an old pending event has been reviewed. If it
does, earlier reports are marked stale when read. They retain the original
reported transport status and are never rewritten as new receiver evidence.
Read-only refresh does not create reports or change the original intent.

Same-key replay returns the original review, including after later corrections
or transport settlement. A changed request using that key is rejected. Own-key
receipt recovery does not record another report or restore an earlier version
as the latest report. Browser recovery stores only its scoped key/fingerprint.

## Dashboard and APIs

Owners can choose from the latest 50 delivery intents, read the original status,
see whether investigation is available, record findings and inspect the latest
20 owner reports. These reports are separate from the delivery-history status.
Older report history is available through pagination.

- `GET /v1/alert-notification-reviews?notification_id=<id>`: original transport
  receipt, current snapshot, eligibility and latest report/version.
- `POST /v1/alert-notification-reviews`: append a report with notification ID,
  expected snapshot/review version, outcome, reference, reason, CSRF and an
  idempotency key.
- `GET /v1/alert-notification-reviews/history`: scoped owner report history,
  optionally filtered by notification ID; default page 20, maximum 50.
- `POST /v1/alert-notification-reviews/recover`: own original review receipt
  using its key with CSRF.

All routes require current owner permission in the selected environment.
Cross-workspace/environment records and revoked memberships are rejected.
Review notes/references are excluded from generic workbench output. Audit
events record review IDs, outcome and version without the reference or note.
Internal request fingerprints, intent hashes and saved source snapshots are
not returned in report receipts. The detail API supplies only the current
snapshot hash needed for optimistic review.

History is bounded to 200 reports per environment, with no deletion of earlier
reports at capacity. Existing schema 12 WorkbenchRun storage is reused. No
migration, dependency, runtime setting, scheduler or transport call is added.

Focused disposable verification:

```text
python -m pytest tests/test_notification_reviews.py tests/test_alert_notifications.py tests/test_alert_routing.py tests/test_runtime_context.py -q
```

Checks cover preserved transport data, correction chains, idempotent recovery,
stale snapshot detection, pending claim-age boundaries, owner/CSRF/scope gates,
concurrent version protection, strict reported-outcome validation and capacity.
No actual app database or receiver is used.

Independent receiver lookup/verification, delivery investigation procedures,
human notification acceptance, process supervision, merging and deployment
remain separate work.
