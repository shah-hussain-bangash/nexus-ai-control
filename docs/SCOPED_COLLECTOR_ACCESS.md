# Fixed-scope operational collector access

The operational metrics export now has a separate, disabled-by-default collector route. It uses a dedicated operator-provisioned startup credential and a fixed workspace/environment/authorizing-owner binding. It does not depend on an interactive browser session or allow a caller to select another scope.

This is a static collector credential, not workload federation, short-lived machine identity or verified secret custody. No actual credential or collector is provisioned by this source increment.

## Server-owned configuration

Configure the following inputs privately before a deliberate application restart. The source `.env.example` leaves every value empty.

| Input | Requirement |
| --- | --- |
| NEXUS_OPERATIONAL_METRICS_TOKEN or NEXUS_OPERATIONAL_METRICS_TOKEN_FILE | Exactly one source; a distinct 32–16384 byte printable ASCII credential without spaces. Mounted files use the existing bounded, regular-file secret reader. |
| NEXUS_OPERATIONAL_METRICS_WORKSPACE | Exact existing workspace ID |
| NEXUS_OPERATIONAL_METRICS_ENVIRONMENT | Exact environment key; pilot mode supports staging only |
| NEXUS_OPERATIONAL_METRICS_OWNER_ID | Exact existing active owner ID in that workspace, assigned to that active environment |

Partial or syntactically invalid configuration prevents startup. Database existence and live owner authorization are checked at scrape time. The credential must differ from session signing, workload signing and the legacy platform metrics token. Credential values are excluded from the new settings field's representation, dashboard status and responses. The UI cannot create or edit this configuration.

The key is resolved at startup. Changing a mounted file alone does not rotate a running process's credential. Rotation needs a reviewed restart; changing the scope/owner binding should also use a new dedicated credential. To disable the route, clear the credential source and all three binding inputs, then restart. Managed custody and rotation acceptance remain separate work.

## Collector request

Send a cookie-free `GET /metrics/operational` with the dedicated `X-Nexus-Operational-Metrics-Token` header. Do not use a query token, browser cookies, or `X-Nexus-Environment`, `X-Nexus-Context-ID` or `X-Nexus-Context-Revision` selectors. Valid-token requests containing any cookies, query parameters or browser context selectors are rejected. Duplicate or invalid credential headers are rejected.

Only the eight existing operational gauges are returned, with the same Prometheus format and no-cache headers as the owner export. The scope is determined entirely by server configuration. No provider, business operation, receipt, configuration change or worker is invoked by a scrape.

The configured owner must still be active, retain the owner role, belong to the configured workspace and have membership in its active environment. These conditions are checked before collection and again by response validation before releasing a successful response. A revoked binding does not return an all-zero sample. Non-success responses mean that no usable sample is available; a binding change during a read can return the existing stale-context error.

The credential cannot authenticate to owner-session APIs or the legacy `/metrics` route. The legacy `NEXUS_METRICS_TOKEN` cannot authenticate to this new route. Existing `/metrics` platform aggregation and the owner-session `/v1/operational-metrics` export remain separate interfaces.

Provision transport protection, collector secret handling and service operation in the deployment environment before using this outside an isolated local setup. This increment does not configure TLS, scrape jobs, listeners, secret mounts or external services.

## Dashboard status

Open **Operational metrics export → Separate collector access → Check collector binding**. The owner-only `GET /v1/operational-metrics/collector-status` returns one of:

- `disabled`: no scoped collector configuration.
- `not_bound_here`: no matching configured binding for this selected workspace/environment. Other scope values are not returned.
- `authorized`: this scope is configured and the authorizing owner's current database access is valid. This does not test a collector connection.
- `blocked`: this matching binding's owner or environment access is unavailable.

The response contains only the state, a credential-source category, fixed endpoint/header names and boundary text. It does not return the credential, mounted path, owner ID or bound workspace/environment values. The existing secret-input status view also identifies the new startup input's source and restart requirement without opening its file.

## Verification and boundaries

Disposable tests cover default-disabled behaviour; fixed workspace/environment counts; owner-only status privacy; separate credential domains; rejection of cookies, selectors and duplicate headers; owner/role/membership/environment revocation; response withholding after mid-read revocation; invalid/partial configuration; mounted-secret restart semantics and ambiguous inputs. Shared operational metrics, secret-input, session-context, local switching and legacy metrics tests protect existing paths. Frontend tests check status labels and reject secret/path/unknown metadata; the connected build is checked.

All credentials used by these checks are synthetic. No active app configuration, actual records, real credentials, collector connection, merge or deployment is changed. External collection, federation, secret custody/rotation, logs/traces and representative operational acceptance remain separate work.
