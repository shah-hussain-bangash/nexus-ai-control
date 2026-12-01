# Completion response contract

Source development increment, 1 December 2026. This checkout is separate from the running local pilot. No migration, real provider call, merge or deployment is part of this change.

## Supported behavior

The non-streaming hosted text adapter validates exactly one completion choice, typed usage within the requested output budget, optional total-token consistency, assistant role, supported finish reason and a bounded identifier. Missing role, identifier and finish reason remain supported for legacy compatible responses; explicit invalid values are rejected. Tools and function calls are not supported by this text adapter. Text rejects forbidden controls, invalid Unicode and blank ordinary answers without changing valid bilingual text.

A normal answer records `answer`; an output-limit completion records `truncated`; a structured refusal records `refused`; a content-filter completion records `filtered` and stores no response text. Valid completed envelopes settle recorded usage once, including refusals and filtering. Completed transport/accounting does not establish that the user received a useful answer. The local Ollama adapter similarly validates text/tool shape and distinguishes stop from length endings.

Malformed successful HTTP responses remain uncertain outcomes with held reservations and fixed private failure diagnostics. They do not become zero-cost successful answers. Existing idempotent replay does not redispatch them. No retry, fallback, automatic continuation, streaming or model planning was added.

Runtime result and history views display fixed outcome notices without reflecting arbitrary provider metadata. Notices disappear when answer access is withheld. Truncated, refused and filtered responses cannot be admitted as workflow proposals, even if their text parses as workflow JSON. New answer reviews include response state in their source digest; historical sources without that field keep their existing digest contract.

## Reproduce focused engineering checks

From the backend directory, using the project's configured Python environment:

```powershell
python -m pytest tests/test_completion_contract.py tests/test_provider_failure.py tests/test_inference.py tests/test_ollama.py -q
python -m pytest tests/test_plan_proposals.py tests/test_answer_reviews.py tests/test_readiness_history.py -q
```

From the repository root:

```powershell
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
python scripts/export_production_roadmap.py --check
```

Tests use disposable databases and mock transports. The blank-answer regression failed before the fix: a blank answer was incorrectly completed and charged. Historical verification artifacts are kept outside this checkout in the work folder. These checks do not establish live-provider compatibility, answer quality or production acceptance.

## Contract references and limits

The adapter supports a bounded subset of the [OpenAI chat-completion contract](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create), including [structured refusal fields](https://raw.githubusercontent.com/openai/openai-python/main/src/openai/types/chat/chat_completion_message.py), and the [Ollama chat contract](https://docs.ollama.com/api/chat). Provider-specific extensions need explicit additional contracts. Strict identifier, usage and finish-reason rules can classify unsupported provider variants as uncertain; reconcile those outcomes through the existing owner flow rather than blindly retrying.

Broader provider resilience and the development workstreams in REMAINING_DEVELOPMENT_PHASES.md remain open. No later acceptance result is implied.
