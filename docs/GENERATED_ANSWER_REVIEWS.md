# Independent account reviews of saved generated answers

The inference dashboard now records human assessments of saved answers. This complements retrieval measurements: a retrieved document match does not establish that the generated answer is correct, grounded, appropriately refused or well written in the intended language.

This feature records assessments, not truth verification or acceptance scores. A different author/reviewer account is required; two accounts do not prove two independent people. No model provider is invoked and no source prompt, answer text or citation excerpt is copied into the review record.

## Dashboard workflow

1. Open the inference dashboard and expand **Independent generated-answer reviews**. Operator and approver roles can use this panel.
2. Enter a completed inference call ID from the current workspace/environment. Suggestions use the current history page and omit your own answers. The original author may inspect their answer but cannot record its independent review.
3. Inspect the saved answer and available evidence excerpts. Compare with the original task and approved references. Original prompts are not retained here, so reviewers must supply that context themselves. Use `uncertain` when a judgement cannot be substantiated.
4. Record correctness, grounding, expected answer/refusal behaviour, observed behaviour, English/Arabic/bilingual language and language quality. Confirm that you inspected the answer before recording the assessment.
5. Your latest 20 assessments are shown with current-source status. A changed answer is marked changed. When the answer or evidence is no longer accessible, labels are withheld. Refresh history to obtain current status; a saved assessment is not a live monitor.
6. If a submission response is lost, recover the original review. A different assessment cannot replace an unacknowledged intent. If no review was recorded, **Cancel unrecorded request** creates a cancellation receipt that fences late submissions using the same key. If the review already exists, this control recovers it and never deletes it. The browser retains only its key and request fingerprint, isolated by workspace/user/environment.

To correct an assessment, inspect the current saved answer and append a new assessment. Existing records are immutable; a newer assessment does not erase an earlier one. No automatic averaging, quality percentage, passing grade or readiness promotion is produced.

## API and access

- `POST /v1/inference-answer-reviews/source` with `{call_id}` returns a currently visible completed answer, excerpts, source digest and whether the caller differs from its author. CSRF protection is required. This creates no review.
- `POST /v1/inference-answer-reviews` with `{call_id, expected_source_digest, labels, reviewed: true}` and a 16–100 character alphanumeric/underscore/hyphen `Idempotency-Key` creates a review. The source digest binds answer, citations, source type, author, model version and original request hash. The server checks current access, digest and distinct accounts at admission.
- `GET /v1/inference-answer-reviews?limit=20` returns only the caller's latest records, up to 50. An owner does not receive another reviewer's private history through this endpoint. Current source visibility and fingerprint are checked on reads.
- `POST /v1/inference-answer-reviews/recover` with `{key}` recovers the caller's existing receipt without a new review or provider call. Recovery remains possible after source removal, but labels remain withheld.
- `POST /v1/inference-answer-reviews/cancel-intent` with `{key}` returns an already recorded review or writes an empty cancellation receipt. Organization serialization shared with review admission makes the first operation authoritative; a later submission cannot override cancellation. Cancelled intents are omitted from assessment history.

All routes require an active human session and current environment membership. Operator or approver permission is required. Source evidence uses the existing inference read-time document ACL/version checks; this feature grants no additional document access. Reviews are excluded from generic workbench history.

Labels are fixed enumerations, with no free-text rationale or expected-answer copy:

| Field | Allowed values |
| --- | --- |
| correctness | correct, incorrect, uncertain |
| grounding | supported, unsupported, not_applicable, uncertain |
| expected_behavior | answer, refuse |
| observed_behavior | answer, refusal, mixed, uncertain |
| language | English, Arabic, Bilingual |
| language_quality | acceptable, unacceptable, uncertain |

Only the source call ID, digest, labels and intent fingerprints are stored alongside normal reviewer/scope/timestamp metadata. Audit events store review/call IDs, not answer text or ratings. Cancellation receipts store only the key hash and normal reviewer/scope metadata. The environment has a capacity of 1000 review/cancellation receipts; idempotent replay/recovery remains available at capacity. No automatic deletion is added.

## Verification and remaining boundaries

Disposable API tests cover no review on preview, author separation, role/CSRF/tenant boundaries, strict labels, source revalidation, actual document ACL revocation, retention withholding, private history, append-only assessments, idempotency/recovery, bounded capacity and audit/body separation. Existing inference-document, retention and workbench tests protect shared access paths. Frontend checks cover uncertain submission recovery, rejected stale evidence and the connected build.

These are source-development checks using synthetic saved answers. They do not establish reviewer competence, inter-rater agreement, representative generated-answer quality, benchmark acceptance, refusal safety or production readiness. No live model/customer traffic, active database changes, credentials, merges or deployments are included.
