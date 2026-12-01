# Explicit signed alert webhook delivery

Operations → Signals includes **Explicit alert webhook delivery**. An owner
reviews/enables one server-provisioned receiver for an exact workspace/environment.
An authorized operator can then explicitly send a saved current-policy firing
check. This manual path does not send automatically. Separately owner-reviewed
[automatic monitor routing](AUTOMATIC_ALERT_ROUTING.md) can queue periodic firing
episodes for a separately started delivery worker.
This feature uses the NEXUS alert receiver contract below; generic Slack, email,
Teams or arbitrary webhook formats require a separately implemented receiver.

No real receiver, secret or local application setting is configured by this
development increment. Verification uses HTTP mock transport and disposable
databases only.

## Server configuration

The following optional settings default to disabled/unset:

```text
NEXUS_ALERT_WEBHOOK_ENABLED=0
NEXUS_ALERT_WEBHOOK_URL=
NEXUS_ALERT_WEBHOOK_HOST=
NEXUS_ALERT_WEBHOOK_WORKSPACE=
NEXUS_ALERT_WEBHOOK_ENVIRONMENT=
NEXUS_ALERT_WEBHOOK_SECRET_ENV=NEXUS_ALERT_WEBHOOK_KEY
```

When explicitly enabled later by the operator, provide a fixed HTTPS URL with
an exact ASCII host and plain safe path, port 443/default only, no URL userinfo,
query, fragment, percent escapes, whitespace or control characters. The explicit
host must match the URL host. Set one workspace and environment. The API does
not accept destination URLs, server secret variable names or secret values.

The named signing input must contain 32–4096 printable non-space ASCII characters.
Provision it privately through that server variable or its absolute-path
`_FILE` input using the existing bounded secret reader. Ambiguous, invalid or
unavailable inputs fail before an intent is admitted. The key is resolved for
each new admission and is never stored in the notification record or transmitted.
Configuration reads do not open secret files.

The scoped dashboard shows the receiver hostname and an opaque destination
binding. URL paths, signing input names and secret values are omitted. Binding
includes contract, normalized HTTPS host/default port/path and scope. A
destination change requires another owner review. Deployment DNS, certificate
trust and egress enforcement remain operator responsibilities. TLS verification
is enabled, redirects and environment proxy settings are disabled.

## Admission and sending

The delivery policy starts disabled. Owner updates require a current version,
current destination binding, CSRF, idempotency key and visible 10–500 character
reason. Disabling prevents new admissions; an already admitted send can finish.

Operator sends require the current delivery version and a saved **manual**
firing check from the current alert policy, sampled no more than 15 minutes ago.
Future samples, stale thresholds, clear/disabled checks, wrong scope, revoked
configuring owners and unavailable destinations are rejected before transport.
Pending and unknown delivery outcomes are not retried.

Admission commits a durable pending intent and its immutable payload before any
HTTP request. Same-key replay/recovery returns that intent without sending.
A different key cannot admit the same sample for the same destination binding,
even for another operator or after an unknown outcome. Concurrent admissions
serialize per workspace. New calls/threshold observations never expand a saved
notification. Investigate an uncertain delivery at the receiver using its event
ID before deliberately recording/sending another check.

A process interruption can leave pending state. This means delivery may have
occurred; restarting, replaying or recovery will not resend it. No automatic
outcome reconciliation, retry, fallback or remediation is provided. Scheduling
is available only through the separately reviewed monitor route. The destination
and signing key are pinned at admission so a
concurrent settings mutation cannot redirect an in-flight payload.

## Receiver contract: nexus-alert-v1

The sender makes one POST with UTF-8/ASCII-compatible JSON, at most 16 KiB:

```json
{
  "contract": "nexus-alert-v1",
  "notification_id": "<durable event id>",
  "workspace_id": "<configured workspace>",
  "environment": "<configured environment>",
  "sampled_at": 0,
  "alert_policy_version": 1,
  "status": "firing",
  "rules": [
    {"metric": "unknown_inference_count", "value": 1, "threshold": 1, "severity": "critical"}
  ]
}
```

Only firing rule names, values, thresholds, severity, observation time, policy
version, event ID and workspace/environment identifiers are sent. No prompts,
answers, source titles/excerpts, user IDs, private action/call IDs, review notes,
URLs or credentials are included.

Headers include `Idempotency-Key: <notification_id>`,
`X-Nexus-Contract: nexus-alert-v1`, `X-Nexus-Timestamp: <unix seconds>` and
`X-Nexus-Signature: sha256=<lowercase hex>`.

The signature is HMAC-SHA256 using the shared server key over the exact bytes:

```text
ASCII(timestamp) + "." + raw_request_body
```

A compatible receiver must verify the signature with constant-time comparison,
enforce a suitable timestamp freshness/replay window, require its expected
workspace/environment/contract and deduplicate event IDs. These receiver duties
are not established by sender-side tests.

To acknowledge protocol acceptance, return HTTP 200 or 202, uncompressed
`application/json`, with exact matching IDs:

```json
{"notification_id":"<same id>","workspace_id":"<same workspace>","environment":"<same environment>","status":"accepted"}
```

Acknowledgements are bounded to 16 KiB and checked against a five-second elapsed
completion limit, with bounded connect/read timeouts. Time is checked on each
received chunk and after validation/cleanup. This rejects late completion; it is
not an operating-system hard cancellation deadline. Redirects, compressed bodies, oversized/malformed
JSON, mismatched scope, non-success status, timeout and late completion produce
**unknown**, without retaining raw upstream content or exception text.

Accepted means only that the configured receiver acknowledged this protocol.
It does not prove that a human received a notification or that downstream email,
chat delivery, SLOs or production acceptance succeeded.

## APIs, history and access

- `GET /v1/alert-notifications`: current policy and scoped receiver profile.
- `PUT /v1/alert-notifications/policy`: owner-only enable/disable review.
- `POST /v1/alert-notifications/send`: explicit operator send.
- `GET /v1/alert-notifications/history?kind=notification`: paginated intents;
  `kind=policy` returns configuration revisions. Default page 20, maximum 50.
- `POST /v1/alert-notifications/{policy|notification}/recover`: own receipt by
  key with CSRF; never sends, resamples or reactivates an old policy.

Authenticated environment members can inspect coarse delivery history.
Only owners configure delivery; `operate` permission is required to send.
Keys/fingerprints, response bodies and secrets are excluded from receipts.
Policy revisions and notification intents are each bounded to 200/environment.
The last policy slot is reserved for disabling; old receipts are not removed.
New records reuse schema 12 and are excluded from generic workbench output.
No schema migration, new dependency, scheduled worker or default send is added.

Focused disposable checks:

```text
python -m pytest tests/test_alert_notifications.py tests/test_operational_alerts.py tests/test_operational_monitor.py tests/test_runtime_context.py -q
```

Real receiver provisioning, delivery investigation/reconciliation,
external notification acceptance and deployment remain separate work.
