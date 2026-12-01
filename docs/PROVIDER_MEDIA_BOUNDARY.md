# Provider response media boundary

Local source development increment, 1 December 2026. The running pilot remains unchanged.

Hosted completions and local Ollama metadata/completions now validate declared response media before reading a successful response body. When present, Content-Type must be a single bounded header containing application/json or a valid application subtype ending in +json. Case and surrounding whitespace are normalized for comparison; media parameters do not choose the decoder. Actual bytes always pass through the existing strict UTF-8 JSON decoder and typed envelope validation.

Missing Content-Type remains accepted for compatibility with earlier supported responses. This is an intentional compatibility boundary, not a requirement that every provider declares its type. Empty, duplicate, unsupported or malformed media declarations are rejected. HTML, plain text, event streams, JSON sequences and newline-delimited JSON declarations do not enter this non-streaming adapter. Invalid successful responses retain the existing unknown-outcome accounting and private fixed diagnostics. No provider header or body is reflected into the error result.

HTTP status classification runs first: for example, a 429 HTML error remains rate_limited. Unsupported media on a 200 response closes the stream without consuming it. Local metadata rejection stops before the prompt-bearing chat request; failures retain metadata versus completion stage. Same-intent replay reads the existing call instead of redispatching. No retries, fallbacks, automatic continuations or provider-health claims are added.

## Verification

`backend/tests/test_provider_media.py` checks supported and legacy headers, unsupported types, duplicate fields, private errors, valid-envelope acceptance, stream close without body consumption, stage-specific local behavior, held hosted reservations and status classification precedence. The original event-stream regression failed before the fix: a valid JSON envelope with text/event-stream was incorrectly treated as completed.

From repository root with its Python environment:

```powershell
python -m pytest backend/tests/test_provider_media.py backend/tests/test_provider_json.py backend/tests/test_completion_contract.py backend/tests/test_provider_failure.py backend/tests/test_inference.py backend/tests/test_ollama.py -q
python scripts/export_production_roadmap.py --check
```

Disposable databases and mock HTTP transports only. Baseline failure, later check reports and the engineering receipt are retained separately in the work folder outside this checkout. The frontend is unchanged and is not rebuilt for this increment. No live-provider compatibility, deployed behavior, PostgreSQL execution, answer-quality acceptance or production readiness is established. Broader development remains in `REMAINING_DEVELOPMENT_PHASES.md`.
