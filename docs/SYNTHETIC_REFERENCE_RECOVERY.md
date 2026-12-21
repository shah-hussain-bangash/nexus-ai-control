# Disposable reference-state recovery

Run from a clean project checkout with backend runtime requirements installed:

```sh
python scripts/run_reference_recovery_drill.py
```

Use `--output-dir /absolute/private/report-directory` to choose the directory for
the sanitized JSON report. The Windows project virtual environment can run the
same script. Pytest is not required to execute the drill.

The drill uses explicit local settings, new SQLite files, disposable accounts and
an ephemeral encryption key. It does not load operator settings, `.env`, database
URLs, source backups, provider credentials or encryption keys. No listener,
background worker, customer endpoint or provider is started. The existing
encrypted snapshot and isolated-copy functions are reused unchanged.

## State exercised

The source fixture publishes reviewed reference revision 1, queues an old
workflow, withdraws the review and publishes revision 3. A separate workflow
binds revision 3 and passes its independent checkpoint, but waits for business
approval. No business effect exists in the source fixture. A different pending
queue key is explicitly cancelled before the snapshot.

All fixture writers are closed before snapshotting. The archive is recovered
into an exclusively created directory; every logical control/business record
is compared before starting the recovered copy. The recovered app is explicitly
bound to the copied files with the same release/schema, without migration or
reseeding.

Thirty checks cover:

- Copied explicit producer/consumer grants and the current revision.
- A cancelled queue key still refusing delayed arrival.
- Old reference pins still refusing checkpoint approval after recovery.
- The saved second approval leading to one verified synthetic purchase in the copy.
- Original queue identity and further worker polls producing no duplicate effect.
- Explicit removal/restoration of producer flags failing to revive an older review.
- A signed-in auditor still lacking reference application access.
- Cross-workspace reference/run reads and own-history isolation.
- Original source records and the encrypted input remaining unchanged.

The source and recovered business ledgers are isolated. A verified receipt in the
copy does not authorize replay against a real customer system. Existing copied
session records are not automatically revoked by recovery; this drill uses
fresh fixture logins. Actual session/cutover handling remains a deployment gate.

## Observed timings and report

The unsigned report contains release/schema metadata, fixed check outcomes and
observed monotonic durations for encrypted snapshot creation, isolated copying,
recovered readiness and synchronous approval-to-verification. These are separate
fixture stages, rather than a summed or accepted RTO. The synchronous fixture
forces due polling and has no production supervisor, network, representative
data volume or load. It measures no live data-loss window and makes no RPO claim.

Success requires exit 0, a complete JSON report, `passed: true` and all 30 checks.
Reports retain `production_ready: false`, `customer_acceptance: false`,
`active_database_restored: false`, `postgresql_restore_verified: false`,
`rto_acceptance: false`, `rpo_acceptance: false` and
`all_development_complete: false`.

The report excludes credentials, cookies, source/document contents, tenant/user
IDs, record hashes and private exception details. It is written after normal
fixture cleanup. A report-write or cleanup failure cannot claim success; an OS
cleanup failure can leave disposable fixture files for protected local review.
Cleanup is not secure erasure or memory zeroization. The fixture archive key is
not persisted or usable for an actual recovery.

## Regression and hosted evidence

```sh
cd backend
python -m pytest tests/test_reference_recovery_drill.py tests/test_recovery_drill.py tests/test_reference_handoff.py tests/test_readiness_history.py
```

Failure-injection checks require refusal if copied grant data changes, a blocked
old approval or cancelled intent is reported as successful, or an extra synthetic
effect appears. Operator files/environment, private error handling, exclusive
workspace creation and report publication are also checked.

The dedicated reference-recovery workflow runs on Linux and Windows and
uploads only JUnit results and sanitized report JSON, without databases,
archives or ephemeral keys. Read its exact commit/run and failures/skips before
using the artifact as evidence. The report itself is unsigned.

Native NAWA authentication/mapping, production key custody, off-host retention,
deployed supervision, representative PostgreSQL/application cutover, measured
deployment RTO/RPO and customer acceptance remain open. The existing source
workstream states remain partial; a drill pass does not complete development.

[Source](../backend/nexus/reference_recovery_drill.py) ·
[Regression checks](../backend/tests/test_reference_recovery_drill.py) ·
[Existing recovery drill](SYNTHETIC_RECOVERY_DRILL.md)
