# Synthetic supplier and approved-purchase contract

Status: existing NEXUS Business v1 adapter/reference contract, reverified in disposable reference/HTTPS tests. No customer endpoint, credential or ERP integration is accepted by this document. The [versioned OpenAPI contract](../../contracts/nexus-business-v1.openapi.json) and `backend/nexus/business_connector.py` define the implemented boundary.

Scenario: look up an allowed supplier, propose a purchase, obtain independent review when policy requires it, dispatch the bound request and verify the authoritative result. Existing workflow tests cover cancellation and uncertain execution; this milestone adds late-completion fencing and connection-resource checks.

| Contract concern | Implemented behavior and verification |
| --- | --- |
| Authentication | Operator names a server credential input; Bearer credential is never accepted from action payloads. HTTP adapter validates an exact HTTPS host/base path, remote tenant and CA configuration. Redirects, environment proxies and arbitrary caller URLs are disabled. Reference service checks explicit scoped credentials. |
| Access scope | `X-Nexus-Tenant`, `X-Nexus-Organization` and `X-Nexus-Contract` bind responses to configured remote/local scope. The reference service permits only its explicitly configured credential/workspace pairs. This does not prove a customer's tenant implementation. |
| Permitted operations | `GET /suppliers/{supplier_id}`, `POST /purchase-requests`, `GET /operations/{operation_id}`. Allowed supplier syntax, finite money/currency/purpose and strict input schemas bound the request. The reference service's synthetic suppliers are a fixture allowlist. |
| Review binding | Immutable action payload hash, active policy version and destination identity are checked again before dispatch. Independent review and requester/grant/environment revocation are enforced by NEXUS, not inferred from a remote HTTP 200. |
| Idempotency | Stable local action ID becomes the `Idempotency-Key`/operation ID. Reference store atomically retains one scoped receipt/effect for matching replay; changed-body/action conflicts are rejected. An arbitrary remote connector must actually implement the same behavior. |
| Outcome verification | Operation/organization/tenant must match; result state and all original argument values must verify. Arbitrary upstream fields are discarded. Malformed, oversized, non-JSON, scope-mismatched or ambiguous responses remain uncertain. |
| Timeout after possible effect | No automatic HTTP retries. Persist `outcome_unknown`, preserve original operation ID, and use authoritative read-only lookup. A missing result does not permit automatic resubmission. |
| Restart and late response | Durable state survives restart. Expired claims are not replayed. A returning stale worker cannot overwrite a recovered/reconciled outcome; a safe audit event records the ignored completion. |

Existing test commands from an isolated `backend` with development dependencies:

```powershell
python -m pytest tests/test_business_connector.py tests/test_business_reference.py tests/test_business_sandbox.py tests/test_durable.py tests/test_execution_completion_fence.py --junitxml=connector-results.xml
```

The reference gateway tests forbid real outbound transport. The HTTPS sandbox uses an ephemeral loopback service and disposable certificate/credential, so it tests adapter TLS/authentication and response handling against a fixture rather than a customer. The image probe uses normal in-process APIs with synthetic purchases. Inspect connector ledger count and audit history alongside responses. No claim of exactly-once delivery, production acceptance or live-system authorization is made.

Future NAWA evidence interchange is a separate [proposed v0.1 contract](nawa-evidence-contract-v0.1.md); this purchase adapter does not connect the two applications.
