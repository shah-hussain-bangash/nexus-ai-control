# Strict procurement receipt decoding

The HTTP Business v1 adapter now applies the existing strict JSON decoder to
successful purchase, supplier and operation-lookup responses. It requires one
`application/json` Content-Type header, a UTF-8 JSON object, unique keys at every
level, finite numeric values and nesting within the decoder's 64-level bound.
The existing byte limit applies before decoding. JSON media parameters such as
`charset=utf-8` remain accepted; actual bytes must still be UTF-8.

Previously, this adapter used Python's default JSON decoding behavior, which
could select the last duplicate field or auto-detect UTF-16/32. It now shares
the decoder already used for model responses. Invalid receipts raise
`UncertainOutcome`; no automatic retry or purchase replay is introduced. A
missing operation lookup still returns an inconclusive result. Existing scope,
request/result matching and allowlisted-field retention controls remain in force.

This is an internal response-validation change with no schema or configuration
migration. An upstream adapter returning duplicate keys, duplicate Content-Type
headers or non-UTF-8 JSON must correct its response; NEXUS keeps such an outcome
uncertain for investigation/reconciliation.

## Verification

From the repository root, with backend requirements installed:

```sh
python -m unittest discover -s scripts/tests -p test_business_response.py -v
```

Eight regression tests exercise the actual HTTP adapter with in-process httpx
mock transports. They cover bilingual UTF-8 receipts, escaped duplicate keys,
invalid encodings, nonfinite numbers, deep nesting, repeated/missing media
headers, response byte limits, minimized output and operation lookup. Tests
observe a single HTTP attempt for rejected responses and no automatic replay.
They use synthetic responses and make no external requests.

The existing Windows and Linux [CI jobs](../.github/workflows/ci.yml) also run
the scripts regression suite alongside their existing checks. These tests do
not establish customer connector acceptance or deployment readiness.

[Adapter source](../backend/nexus/business_connector.py) �
[Shared decoder](../backend/nexus/provider_json.py) �
[Regression tests](../scripts/tests/test_business_response.py)
