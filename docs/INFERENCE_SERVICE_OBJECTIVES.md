# Objectives over recorded inference outcomes

Operations → Signals includes **Recorded inference service objectives**.
Owners can configure completion and recorded-duration targets; operators can
save point-in-time measurements. Evaluation is disabled by default.

## What is measured

The denominator is all inference calls in the current workspace/environment
whose creation times fall in a bounded rolling window of 1–30 days. The window
ends **five minutes before the sampling time**. It is half-open: start included,
end excluded. All calls in the newest five minutes are excluded, including fast
completed calls, so fresh unresolved calls are not selectively omitted.

Two fixed objectives use this same denominator:

- **Recorded completion:** rows whose stored status is completed.
- **Timely recorded completion:** completed rows with a stored positive finite
  duration no greater than the configured 1–300000 millisecond threshold.

Matured pending, unknown, reconciled and other noncompleted statuses count as
noncompletion. Reconciled usage does not fabricate a completed answer. A completed
call with missing, zero, negative or nonfinite timing does not count as timely;
these cases are reported separately. Zero may be an unmeasured default value.
Answer/excerpt retention does not remove the call, status or timing from these
measurements. Archived model routes and older model IDs remain included.

Timing uses the local duration already recorded by inference execution. It is
not total browser request latency: preparation, retrieval, admission delays and
final answer delivery/access checks are not comprehensively measured. Completion
does not prove that the answer was delivered to an authorized user, grounded,
correct, bilingual or accepted by a customer. Unknown outcomes remain failures
for this recorded-completion objective even if a remote provider did work.

These objectives are not uptime, provider-verified service performance, answer
quality, traffic replay, continuous monitoring or production certification.

## Targets, volume and exact decisions

Owner policy defines enabled state, rolling window, minimum call count
(1–1000000), both percentage targets (0.01–100%, two decimal places), duration
threshold and a review reason. Default draft values are seven days, 100 calls,
99% completion, 95% timely completion and 30000 milliseconds.

The API represents percentage targets as integer basis points, 1–10000.
Evaluation compares integer cross-products before formatting percentages.
Counts and numerators/denominators are decimal integer strings so JavaScript
does not lose precision above its ordinary safe-integer range. Percentages are
displayed rounded down to four decimal places; displayed formatting never
decides whether an objective is met.

Possible measurement states are disabled, no data, insufficient data, met and
missed. With no data or fewer calls than the configured minimum, neither
objective is evaluated and no passing result is granted. A sufficient enabled
measurement is met only when both objectives meet their exact targets.

All aggregate readings use one SQL statement. Only coarse counts, timestamps,
policy identifiers and thresholds are returned; no prompts, answers, excerpts,
call IDs, provider endpoints, credentials or prices are included.

## Saved receipts and dashboard workflow

Reload shows a current unsaved measurement and discards policy edits. Owners
review and save policy revisions without changing calls or budgets. Operators
can explicitly save a measurement with a reason; saving does not run a model,
contact a provider, start a worker or route an alert. This is separate from the
operational monitor and notification route.

Saved measurements keep their original counts, window, targets, evaluation and
policy version. They are not recalculated when later call outcomes change.
Earlier-policy measurements are marked stale-policy; changing the ledger alone
does not reinterpret a saved measurement or change that flag. Read its sampling
time and compare with a fresh measurement when current data matters. Receipts
are local unsigned records, not independent attestations.

Same-key replay and own receipt recovery return the original measurement without
resampling. Old policy recovery cannot reactivate it. The browser stores only a
scoped recovery key/fingerprint, not the reason or measurement contents.

## APIs and access

- `GET /v1/inference-service-objectives`: current policy and unsaved measurement.
- `PUT /v1/inference-service-objectives/policy`: owner change with expected
  version, bounded fields, reason, CSRF and an idempotency key.
- `POST /v1/inference-service-objectives/sample`: operator save with expected
  policy version, reason, CSRF and an idempotency key.
- `GET /v1/inference-service-objectives/history?kind=sample`: paginated saved
  measurements; `kind=policy` returns revisions. Default 20, maximum 50.
- `POST /v1/inference-service-objectives/{policy|sample}/recover`: own original
  receipt by key with CSRF, never a new measurement or activation.

Authenticated environment members can read coarse measurements and history.
Only owners change targets; operate permission is required to save a sample.
Workspace/environment and current membership gates apply. Multiple active
policies fail closed. Internal intent keys/hashes are omitted from responses.

Policy history is bounded to 200 revisions, with its last slot reserved for
disabling. Measurement history is bounded to 500 explicit samples. Earlier
records are not deleted at capacity. Existing schema 12 storage is reused and
these records are excluded from generic workbench results. No schema migration,
dependency, environment setting, automatic sampling or runtime configuration
change is introduced.

Focused disposable checks:

```text
python -m pytest tests/test_service_objectives.py tests/test_inference.py tests/test_inference_environment_context.py -q
```

Verification covers exact window/target/duration boundaries, minimum volume,
invalid timing, all recorded outcome states, large integer counts, immutable
samples, preserved accounting, recovery, role/CSRF/scope gates and history bounds.
Representative workload acceptance, external telemetry, uptime/quality SLIs,
process supervision, live-provider acceptance, merging and deployment remain
separate work.
