# Provider-resilience development: failure diagnostics

This increment starts the next provider-resilience development phase. Failed inference calls now retain a fixed diagnostic category, adapter stage and, when directly observed, HTTP status. This replaces an operational blind spot without changing uncertain-outcome accounting or adding a retry/fallback path.

## Dashboard behaviour

The inference result and saved-call ledger show the diagnostic beside an unknown outcome. The notice explicitly says that a category does not establish provider usage or authorize retry. When an owner subsequently reconciles usage, the original diagnostic remains visible as historical failure information; it does not overwrite the reconciled accounting state.

Older calls with no diagnostic retain their existing generic message. No past failure reason is inferred or backfilled. Unknown or malformed diagnostic values are not rendered as upstream text.

## Fixed contract

New uncertain call results contain `failure: {category, stage, http_status}`. The corresponding `inference.unknown` audit event receives the same sanitized fields and call ID. No exception string, provider body, response header, redirect destination, credential, prompt or source excerpt is copied to the diagnostic.

| Category | Observed condition |
| --- | --- |
| timeout | HTTP transport reported a timeout; exact request stage is not isolated |
| transport_error | Other HTTP transport/protocol failure |
| access_rejected | Upstream returned HTTP 401 or 403; this is not proof of a specific credential defect |
| rate_limited | Upstream returned HTTP 429; no Retry-After value is trusted or stored |
| upstream_server_error | Upstream returned HTTP 5xx |
| redirect_rejected | Upstream returned HTTP 3xx; redirects remain disabled |
| http_non_success | Another status outside the supported HTTP 200 response contract |
| response_invalid | Response containers, output, usage or other parsed result checks failed |
| response_limit | Hosted response exceeded its byte bound |
| deadline_exceeded | A known elapsed-time boundary failed |
| response_boundary | An existing local-adapter check combines response size/shape/time conditions; the diagnostic does not invent a more precise cause |
| local_model_rejected | Local-weight metadata failed the existing installed/local-model requirement |
| unclassified | Sanitized fallback for unsupported stored diagnostic categories |

Stages are `completion`, `local_metadata` or `adapter`. The last means the precise stage was not isolated. HTTP status is either an integer from 100 through 599 or null. Hosted HTTP rejections identify the completion stage; local Ollama HTTP rejections identify metadata inspection versus completion. Transport errors retain the coarse adapter stage instead of guessing whether a request reached the model.

All failures continue to use status `unknown`. Reservations remain held until the existing owner reconciliation flow settles usage, even for 401/429/503 observations. Replaying the same intent returns its stored result and never sends another provider request. Existing spending, uncertainty, concurrency, source-access and post-response context controls remain in force. Diagnostics are not a circuit breaker, provider-health probe, billing statement or generated-answer evaluation.

## Development checks

Disposable HTTP mock tests exercise access/rate/server/redirect/status rejection; timeouts and connection/protocol errors; malformed successful JSON/output/usage; local metadata/completion stage distinction; private body/header/exception suppression; held reservations and single-dispatch replay; and diagnostic preservation after reconciliation. Existing inference, Ollama, spending and uncertainty regression tests protect shared behaviour. Frontend tests cover bounded labels/status values and legacy/malformed metadata; the connected build is checked.

No live provider, installed model, customer system or running application database is used by this increment. No schema change, retry, fallback, credential change, persistent service, merge or deployment is introduced. Representative provider acceptance remains a later step.
