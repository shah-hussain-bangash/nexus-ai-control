# Frozen document-backed answer replay protocol — 11 December 2026

[Protocol](protocol.json) · [Six frozen public cases](cases.json) · [Capture helper](capture_run.py).

This prepares a new evaluation at assessed application `b676f65654c2c2e881230622f9043b797e005767`; it does not change runtime, dependency pins, schema, image recipes or existing service settings. The previous four-output campaign and review packet remain historical. Their missing citation envelopes/provider prompts are not reconstructed or relabelled as captured evidence.

Commit this protocol, cases and helper before actual model dispatch. The four existing English/Arabic fact/source-instruction cases are joined by two questions whose retrieved maintenance excerpts do not identify a budget approver. All six cases and developer expectations are public, unqualified references. They are not protected, independently labelled or a representative benchmark. Human reference/answer review remains pending. No automatic retry, resampling or case changes after seeing results.

The helper runs the existing authenticated retrieval/inference APIs with disposable owner/auditor accounts and synthetic documents. It records exact document IDs, versions, chunk/text hashes, citation envelopes, full answers, serialized provider request bodies and decoded response bodies. Authorization headers, cookies, passwords and operator documents are excluded. It checks auditor source isolation, missing-source no-dispatch and deletion withholding separately from model behavior. Provider and API timings have different boundaries; token/duration usage is provider-reported. Unsupported-question responses require qualified review; no refusal, grounding or citation-entailment score is inferred from keywords.

Fixture mode uses canned transport outputs and makes no model call. Local mode requires the exact already-installed `qwen2.5:3b` digest in the protocol, contacts only numeric loopback Ollama, and makes at most six completion calls. It never pulls weights or uses a paid/hosted provider. This application-side destination check does not prove the Ollama service's own egress or publisher provenance. No server configuration is changed. Temporary fixture databases are removed; cleanup failures cannot be reported as passes.

From an isolated checkout with the existing development dependencies and Git:

```powershell
python docs/evidence/answer-trace-protocol-2026-12-11/capture_run.py --repository . --output NEW_FIXTURE_OUTPUT --mode fixture
python docs/evidence/answer-trace-protocol-2026-12-11/capture_run.py --repository . --output NEW_ACTUAL_OUTPUT --mode local
```

Each output path must be new. Runtime subtrees must match the assessed application and have no tracked local changes. A six-output run remains too small for general quality/latency claims. No independent reviewer, labels, customer acceptance, production acceptance or risk waiver is supplied by this protocol. Actual and fixture outputs will be published separately with this frozen revision and artifact hashes.
