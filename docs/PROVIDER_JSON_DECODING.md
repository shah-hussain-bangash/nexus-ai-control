# Provider JSON decoding

Local source increment, 1 December 2026. No active app, database, credential, model or deployment is changed.

Both hosted completion bodies and local Ollama metadata/completion bodies now use the same strict decoder after the existing bounded network read. It requires UTF-8, rejects duplicate object keys (including escaped equivalents), rejects NaN/infinities and numeric overflow, and permits at most 64 nested objects/arrays. Quoted brackets and escaped quotes do not count as structural nesting. Finite numbers and normal bilingual content are preserved. Existing typed envelope validation follows decoding.

A structural scan runs before recursive decoding. Parser, encoding, overflow and recursion errors become fixed server-owned error codes; provider text and parser excerpts are not returned or persisted. Local failures identify metadata versus completion stage. Existing response-byte and elapsed-time fences remain enforced.

Malformed successful responses become unknown outcomes. Hosted reservations remain held for owner reconciliation; local calls retain their existing zero provider-token cost. Replay with the same intent key reads the existing record and sends no new provider request. Invalid local metadata stops before the prompt-bearing chat request. No retries, fallback or automatic continuation are added.

## Engineering verification

The new test file is `backend/tests/test_provider_json.py`. It includes decoder boundary tests and normal-API integration checks through synthetic HTTP transports for hosted completion, local metadata and local completion. It checks private error handling, accounting, stage and replay. A duplicate-usage regression failed before the fix: the original parser silently accepted the last field and completed the call.

From the repository root, with the configured Python environment:

```powershell
python -m pytest backend/tests/test_provider_json.py backend/tests/test_completion_contract.py backend/tests/test_provider_failure.py backend/tests/test_inference.py backend/tests/test_ollama.py -q
python scripts/export_production_roadmap.py --check
```

Historical results and receipts are retained outside this checkout in the work folder. The initial regression failure and later corrected result remain separate. No real provider was contacted; these checks do not prove live compatibility or production readiness. Strict decoding can reject previously tolerated provider extensions or encoding variants; unresolved usage must be reconciled, not blindly replayed.

The wider development queue remains in `REMAINING_DEVELOPMENT_PHASES.md`. This increment changes provider parsing only; other import, backup and connector decoders retain their own contracts.
