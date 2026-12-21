# Reviewed synthetic source synchronization

The Document library offers an explicit reference-source preview for local
synthetic deployments. Owner/security administrators can review each proposed
snapshot and apply it with a one-line note. No polling job, customer endpoint,
network credential or deployment activation is provided.

The versioned reference source `procurement-reference-v1` has three complete,
fixed UTF-8 snapshots:

| Checkpoint | Source changes |
| --- | --- |
| 1 | Add bilingual procurement policy and supplier terms, readable by auditors. |
| 2 | Replace policy text and revoke its additional auditor grant. Keep supplier terms unchanged. |
| 3 | Remove supplier terms from active content and retrieval; retain its deleted-record tombstone. |

Author and owner/security access follows the existing document model. This is a
reference role mapping, not customer ACL federation. The source identity is
reserved per workspace/environment; a record collision is refused rather than
adopted. The implementation is bounded to this one three-snapshot source and does
not accept arbitrary remote snapshots, files or document IDs.

## Consistency and recovery

- `GET /v1/synthetic-source-sync` previews the next snapshot without changing
  documents. Its review digest binds the actor, workspace, environment, cursor,
  source text, reader roles and deletion set.
- `POST /v1/synthetic-source-sync/apply` requires the reviewed digest,
  `expected_cursor`, `reviewed: true`, a visible note and a 16–100 character
  `Idempotency-Key` made of letters, digits, hyphens or underscores.
- The existing organization admission lock serializes writes with session,
  permission and document mutations. All source/chunk changes, neural snapshot
  invalidation, checkpoint, receipt and audit event commit in one transaction.
- Source IDs remain stable. Updates increment document versions and replace
  chunks; old citations become stale. Deletes clear active content/chunks and
  prevent citation resolution. They do not erase backup/WAL copies.
- Expected local text, hash, byte count, metadata, version, active status and
  reader grants must still match the last reference snapshot. A local edit,
  deletion or integrity mismatch stops the entire sync. There is no force
  overwrite, automatic conflict resolution or adoption of an unrelated record.
- The whole change set must fit the existing 200-active-document limit.
  Checkpoints and receipts use existing scoped durable workbench storage; no
  schema change is required. Internal records are withheld from general
  workbench history. Receipts are bounded to 1000 per workspace across environments.
- `POST /v1/synthetic-source-sync/recover` with `{"key":"..."}` returns this
  account's committed/cancelled receipt and the current checkpoint. Replaying an
  unchanged apply key does not repeat a write. A changed body with that key fails.
- `POST /v1/synthetic-source-sync/cancel-pending` records a tombstone if the
  request never committed, preventing a delayed apply with that key. If it already
  committed, cancellation returns its receipt without undoing the source changes.
  The console saves only scoped recovery metadata, not source text or the note.

This feature publishes fixed, already-authored synthetic literal text after
explicit review. It does not enter the native-file queue or claim a malware scan.
Queued file scanning/parsing remains a separate boundary. Pilot mode and HTTP
business-connector deployments reject these reference-sync routes.

## Verification and remaining development

The dedicated workflow runs persisted SQLite tests on Linux/Windows, the same
regressions on PostgreSQL, and Chromium review/recovery across all three snapshots.
Cases cover concurrent reviews, rollback, local conflicts, role/CSRF/context
denials, receipt recovery after restart, reader revocation, citation invalidation,
neural vector invalidation and source deletion.

General external source adapters, remote delta tokens, paging, tombstone
authentication, scheduling, retry/backoff, representative bilingual quality
acceptance and customer identity/ACL mappings remain development or target
acceptance work. A passing reference run does not close those requirements.
