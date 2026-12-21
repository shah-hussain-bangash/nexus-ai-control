# Scheduled encrypted maintenance backups

This opt-in reference closes the scheduling/orchestration software gap around the
existing encrypted backup command. It does not enable a schedule or stop a
running application during installation or source review.

## Supported reference deployment

Use one explicitly managed Linux **systemd user** service group: the API and
every worker/writer for the selected application must belong to the same user
manager. The parent scheduler uses `systemctl --user`; it never controls system
services or invokes sudo. The user needs read access to the application databases,
configuration and backup key, and exclusive protected backup storage.

This is not a Docker Compose/Kubernetes scheduler. Choose the existing manual
backup procedure for those targets until a reviewed orchestration adapter is
implemented. The operator owns the full writer list and maintenance window.
Exclude undeclared processes, timers, deployment automation and external
reactivation throughout the window. The scheduler checks declared unit state
before and after the snapshot; it cannot prove absence of an unregistered or
transient writer.

## Configure without activating

1. Review and adapt `infra/backup/nexus-scheduled-backup.service`. Set the actual
   immutable application/venv paths and list **every** database-writing user
   service using repeated `--writer-unit` arguments. The two example units are
   not an inventory of a real installation. Add separate ingestion, inference,
   indexing, monitor, notification and maintenance writers when deployed.
2. Create an existing backup directory accessible only to the backup user
   (POSIX mode 0700). The cycle refuses a missing or group/world-accessible
   destination. No existing archive or receipt is overwritten or deleted.
3. Provision a protected `%h/.config/nexus/backup.env` containing the selected
   application's existing NEXUS configuration and
   `NEXUS_BACKUP_ENCRYPTION_KEY_FILE=/absolute/protected/key-file`.
   The key is the existing base64-encoded 32-byte backup key. Keep key custody
   separate from the archive. Direct environment injection remains supported;
   ambiguous direct/file inputs are rejected before stopping writers.
4. Review the timer's daily **02:00 UTC** maintenance window and five-minute
   random delay. `Persistent=false` skips missed windows rather than immediately
   stopping writers after a host/session restart. A user manager must actually
   remain supervised across the intended schedule (including any approved
   linger policy).

Neither template is installed or enabled by the application. After reviewing
paths, units, resource capacity, downtime and recovery ownership, an operator may
install the two templates into their user systemd unit directory and enable the
timer with their usual reviewed deployment procedure. No enable command is run
by this repository's tests or by the CLI.

For an explicitly authorized one-off maintenance window, from the selected backend:

```text
python -m nexus.backup_schedule --destination-directory /absolute/private/backups --writer-unit nexus-api.service --writer-unit nexus-worker.service
```

This command really stops its declared active user services. It is not a preview.

## Cycle behavior and failure handling

A held OS file lock excludes overlapping cycles in the same destination. The
cycle validates its key and destination before service control, records which
declared units were initially active, stops those units, and verifies all declared
units are inactive/failed. It calls the existing encrypted backup CLI with
quiescence acknowledged only after those checks, then authenticates/inspects the
new archive with the existing inspection CLI.

Every originally active unit is restarted in a finally path, including on backup,
inspection or stop failure. Originally inactive units stay inactive. A restart
failure still attempts the other units and makes the cycle fail. Normal SIGTERM
and Ctrl+C enter this cleanup path; SIGKILL, host failure or an unavailable user
manager still require operator recovery. Verify service/application health after
the maintenance window; unit-active state alone is not a working application.

Each cycle uses a fresh timestamp/UUID archive and a private JSON receipt. A
success receipt requires archive creation, inspection and writer restoration.
Errors are fixed stage names without raw subprocess output, credentials or
database URLs. Failed/partial archives remain for protected review; nothing is
automatically pruned or uploaded. A file can remain when receipt publication or
the host fails. Interrupted child processes can also leave private plaintext
snapshot directories on the backup filesystem. Use protected encrypted storage
and inspect these remnants under the existing backup cleanup procedure. No
automatic deletion or secure erasure is claimed. Track disk capacity and review
incomplete runs.

The receipt's duration measures this maintenance cycle. It is **not RPO/RTO**.
Inspection does not start a restored application or establish full PostgreSQL
restore correctness. Off-host retention, immutable custody, alert delivery,
restore drills and target deployment acceptance remain open.

## Verification

Disposable tests cover lock contention, exact active-writer restoration,
partial stop/restart failures, reactivation detection, archive/inspection failures,
key-file forwarding and preservation of earlier/partial artifacts. A separate
case invokes the real encrypted backup and inspection CLI against disposable
SQLite databases while simulating service control. No real user services are
stopped in CI. Test the declared service group on the target before enabling its
schedule.
