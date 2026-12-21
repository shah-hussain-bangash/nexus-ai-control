# Private operational metrics export

Owners can preview and download the selected workspace/environment's operational gauges in [Prometheus text exposition format 0.0.4](https://prometheus.io/docs/instrumenting/exposition_formats/). The export uses UTF-8, LF line endings, one HELP/TYPE/sample group per fixed gauge, and no explicit sample timestamps. A separate gauge supplies the time at which the database reading began.

## Dashboard

Open runtime operations and expand **Operational metrics export**. Preview reads a fresh sample without saving a receipt, changing alert policy or invoking any worker/provider. Inspect the environment and sample time, then download that exact snapshot as a `.prom` file.

The browser verifies the declared format, scope, nine fixed metric families, environment labels, gauge shape, sample timestamp and content checksum before making the download available. A workspace/session context change hides the previous preview and prevents its download. The checksum detects changed bytes; it is not a signature or proof of trusted origin. A downloaded file stops updating immediately and is not live monitoring.

## Authenticated endpoints

- `GET /v1/operational-metrics`: Prometheus text, with `Content-Type: text/plain; version=0.0.4; charset=utf-8`, `Cache-Control: no-store` and `X-Content-Type-Options: nosniff`.
- `GET /v1/operational-metrics/preview`: JSON envelope containing the same format, current scope, sample time, text and SHA-256. The dashboard uses this route to inspect and verify a snapshot. Separate requests obtain separate readings; their timestamps and text may differ.

Both routes require a current authenticated owner session with the `members` permission. The normal runtime-context binding and current environment membership apply. They do not accept an arbitrary workspace/environment selector. Collector requests must use the same session and `X-Nexus-Environment`, `X-Nexus-Context-ID`, and `X-Nexus-Context-Revision` headers required by the app. Session expiry or a context change stops access instead of silently returning another scope.

These owner-session routes do not mint collector credentials or start an external service. A separate optional [fixed-scope collector interface](SCOPED_COLLECTOR_ACCESS.md) now supports an operator-provisioned dedicated credential without browser-session reuse. Managed machine identity and deployment acceptance remain separate work. No monitoring connection is configured by opening this panel.

## Fixed metric contract

Every sample contains these nine gauge families with only an `environment` label:

| Metric | Meaning |
| --- | --- |
| nexus_oldest_queued_action_age_seconds | Age of the oldest currently queued business action, or zero when no action is queued |
| nexus_unknown_action_count | Business actions with an unknown outcome |
| nexus_unknown_inference_count | Inference calls with an unknown outcome |
| nexus_overdue_pending_inference_count | Pending inference calls at least 300 seconds old |
| nexus_expired_ingestion_lease_count | Processing ingestion jobs with expired leases |
| nexus_expired_index_build_lease_count | Processing neural index jobs with expired leases |
| nexus_expired_agent_run_lease_count | Processing durable runs with expired leases |
| nexus_due_queued_agent_run_count | Queued durable runs whose next polling hint is at or before the sample time |
| nexus_operational_sample_timestamp_seconds | Unix time when this operational reading began |

Counts describe current database states, so they are gauges rather than monotonic counters. Retention, reconciliation and work completion can decrease them. The eight operational values reuse the existing single-statement alert reading; the export does not evaluate alert policy, create alert samples or send notifications.

Workspace identifiers, record IDs, names, user IDs, status strings from rows, document text, prompts, answers, amounts, endpoints, credentials and error details are not metric labels or values. Use external job/instance labels to distinguish separately authorized scrape targets; merging different workspace sessions under the same external series identity is outside this contract. Counts are emitted as integers, while collectors may represent them with floating-point precision.

These gauges do not measure CPU, memory, network, request latency, uptime, all queue sizes or service-objective attainment. All-zero counts mean only that these eight conditions were absent in this reading. They do not mean all services are healthy. Database-reading/protocol failures return a fixed 503 error without a fake healthy sample; authentication and scope failures return their normal non-success responses.

## Verification and remaining scope

Disposable API tests cover the fixed exposition grammar, gauges and content headers; source/tenant/environment isolation; stale-context rejection; owner-only reads; no receipt or business side effects; fixed errors on failed reads; invalid numeric data; and label injection rejection. Frontend tests cover byte checksums, scope/format/timestamp bounds, environment labels and unexpected series. The connected frontend build is checked. No external Prometheus server or `promtool` acceptance is claimed.

This is local source development. No running app, actual records, credentials, persistent services, live monitoring destination, merge or deployment is changed. External collection, managed machine identity, logs/traces, process supervision and representative operational acceptance remain separate work.

## Due queued workflow polls

`nexus_due_queued_agent_run_count` counts only durable runs in `queued`
state with `next_poll <= sampled_at`. Future poll times and paused, processing,
review-waiting and terminal runs are excluded. The polling hint is distinct
from a timed checkpoint's persisted deadline: an early hint may be due while
the checkpoint still waits. The worker rechecks its deadline and current authority.

Use an owner-reviewed threshold on `due_queued_agent_run_count` to observe
a backlog through the existing manual or explicitly enabled periodic monitor.
No rule, worker or notification route is enabled automatically. This count is
not an age, dispatch permission, worker heartbeat or delivery-latency guarantee.
Exports now contain nine families; update the browser together with the backend.
Historical saved eight-family text remains a historical file, rather than a
new live preview accepted by this strict export contract.
