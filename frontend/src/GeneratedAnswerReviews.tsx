import { useEffect, useState } from "react";
import { api } from "./api";
import { sessionContext, type ContextSnapshot } from "./sessionContext";
import { liveIntentScope, sendLiveIntent } from "./liveIntent";
import { readRecovery, acknowledgeRecovery } from "./inferenceRecovery";

type Row = Record<string, any>;
const BASE = "/v1/inference-answer-reviews";
const fields: Record<string, { title: string; values: string[] }> = {
  correctness: {
    title: "Correctness against your reference",
    values: ["correct", "incorrect", "uncertain"],
  },
  grounding: {
    title: "Support from the cited evidence",
    values: ["supported", "unsupported", "not_applicable", "uncertain"],
  },
  expected_behavior: {
    title: "Expected behaviour for the original task",
    values: ["answer", "refuse"],
  },
  observed_behavior: {
    title: "Observed behaviour",
    values: ["answer", "refusal", "mixed", "uncertain"],
  },
  language: {
    title: "Language assessed",
    values: ["English", "Arabic", "Bilingual"],
  },
  language_quality: {
    title: "Language quality",
    values: ["acceptable", "unacceptable", "uncertain"],
  },
};
const initial = {
  correctness: "uncertain",
  grounding: "uncertain",
  expected_behavior: "",
  observed_behavior: "uncertain",
  language: "",
  language_quality: "uncertain",
};
export function GeneratedAnswerReviews({
  me,
  calls,
}: {
  me: Row;
  calls: Row[];
}) {
  const scope = liveIntentScope(
    "answer-review",
    me.user.org_id,
    me.user.id,
    me.environment,
  );
  const [call, setCall] = useState(""),
    [busy, setBusy] = useState(false),
    [message, setMessage] = useState("");
  const [labels, setLabels] = useState<Record<string, string>>(initial),
    [confirmed, setConfirmed] = useState(false);
  const [preview, setPreview] = useState<{
    value: Row;
    snapshot: ContextSnapshot;
  } | null>(null);
  const [history, setHistory] = useState<{
    items: Row[];
    snapshot: ContextSnapshot;
  } | null>(null);
  const [pending, setPending] = useState(() =>
    readRecovery(sessionStorage, scope),
  );
  async function refresh() {
    const snapshot = sessionContext.capture();
    const value = await api(BASE);
    if (sessionContext.current(snapshot))
      setHistory({ items: value.items, snapshot });
  }
  useEffect(() => {
    void refresh().catch((e) => setMessage(e.message));
  }, [scope]);
  async function inspect() {
    const snapshot = sessionContext.capture();
    setBusy(true);
    setMessage("");
    setPreview(null);
    setConfirmed(false);
    setLabels(initial);
    try {
      const value = await api(BASE + "/source", "POST", {
        call_id: call.trim(),
      });
      if (sessionContext.current(snapshot)) setPreview({ value, snapshot });
    } catch (e) {
      if (sessionContext.current(snapshot)) setMessage((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function save() {
    if (!preview || !sessionContext.current(preview.snapshot)) return;
    const snapshot = preview.snapshot;
    const body = {
      call_id: preview.value.call_id,
      expected_source_digest: preview.value.source_digest,
      labels,
      reviewed: confirmed,
    };
    setBusy(true);
    setMessage("");
    try {
      await sendLiveIntent<Row & { id: string; status: string }>(
        sessionStorage,
        scope,
        body,
        (key) => api(BASE, "POST", body, key),
      );
      if (sessionContext.current(snapshot)) {
        setPreview(null);
        setConfirmed(false);
        setMessage(
          "Assessment recorded. It does not certify answer quality or production readiness.",
        );
        await refresh();
      }
    } catch (e) {
      if (sessionContext.current(snapshot)) setMessage((e as Error).message);
    } finally {
      setPending(readRecovery(sessionStorage, scope));
      setBusy(false);
    }
  }
  async function recover(cancelUnrecorded = false) {
    if (!pending) return;
    const snapshot = sessionContext.capture();
    setBusy(true);
    setMessage("");
    try {
      const value = await api(
        BASE + (cancelUnrecorded ? "/cancel-intent" : "/recover"),
        "POST",
        { key: pending.key },
      );
      if (sessionContext.current(snapshot)) {
        acknowledgeRecovery(sessionStorage, scope, pending, value);
        setPending(null);
        setPreview(null);
        setMessage(
          value.status === "cancelled"
            ? "Unrecorded intent cancelled. A late submission cannot record an assessment with that key."
            : "Original review recovered without submitting another assessment.",
        );
        await refresh();
      }
    } catch (e) {
      if (sessionContext.current(snapshot)) setMessage((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  const visible = preview && sessionContext.current(preview.snapshot);
  const records =
    history && sessionContext.current(history.snapshot) ? history.items : [];
  return (
    <details className="ops-card">
      <summary>Independent generated-answer reviews</summary>
      <p>
        Review a saved answer from another author account. Compare it with the
        original task and approved references. Original prompts are not retained
        here; choose uncertain when you cannot verify a claim. No model call is
        made.
      </p>
      <label>
        Saved inference call ID
        <input
          value={call}
          list="answer-review-calls"
          maxLength={64}
          disabled={busy || !!pending}
          onChange={(e) => {
            setCall(e.target.value);
            setPreview(null);
          }}
        />
      </label>
      <datalist id="answer-review-calls">
        {calls
          .filter((c) => c.status === "completed" && c.author_id !== me.user.id)
          .map((c) => (
            <option key={c.id} value={c.id} />
          ))}
      </datalist>
      <button
        className="btn btn-outline"
        disabled={busy || !!pending || !call.trim()}
        onClick={inspect}
      >
        Inspect saved answer
      </button>
      {message && (
        <p role="status" className="ops-alert">
          {message}
        </p>
      )}
      {pending && (
        <p>
          A submission is unacknowledged.{" "}
          <button disabled={busy} onClick={() => recover()}>
            Recover original review
          </button>
          <button disabled={busy} onClick={() => recover(true)}>
            Cancel unrecorded request
          </button>{" "}
          Cancellation preserves and recovers any assessment already recorded.
        </p>
      )}
      {visible && (
        <div>
          <h3>Answer to assess</h3>
          <pre className="live-document">{preview.value.answer}</pre>
          <h4>Saved evidence excerpts</h4>
          {Array.isArray(preview.value.citations) &&
          preview.value.citations.length ? (
            preview.value.citations.map((c: Row, i: number) => (
              <pre className="live-document" key={i}>
                {typeof c?.text === "string"
                  ? c.text
                  : typeof c?.excerpt === "string"
                    ? c.excerpt
                    : "No text excerpt available."}
              </pre>
            ))
          ) : (
            <p>
              No saved evidence excerpts. Grounding may be not applicable or
              uncertain.
            </p>
          )}
          {!preview.value.independent_account && (
            <p role="alert">
              You authored this answer. Another authorized account must record
              its independent assessment.
            </p>
          )}
          {Object.entries(fields).map(([key, field]) => (
            <label key={key}>
              {field.title}
              <select
                value={labels[key]}
                disabled={busy || !!pending}
                onChange={(e) => {
                  setLabels({ ...labels, [key]: e.target.value });
                  setConfirmed(false);
                }}
              >
                <option value="">Choose an assessment</option>
                {field.values.map((value) => (
                  <option key={value} value={value}>
                    {value.replaceAll("_", " ")}
                  </option>
                ))}
              </select>
            </label>
          ))}
          <label>
            <input
              type="checkbox"
              checked={confirmed}
              disabled={busy || !!pending}
              onChange={(e) => setConfirmed(e.target.checked)}
            />{" "}
            I inspected this saved answer and its available evidence. These are
            human assessment labels.
          </label>
          <p>{preview.value.boundary}</p>
          <button
            className="btn btn-primary"
            disabled={
              busy ||
              !!pending ||
              !confirmed ||
              !preview.value.independent_account ||
              Object.values(labels).some((value) => !value)
            }
            onClick={save}
          >
            Record assessment
          </button>
        </div>
      )}
      <h3>Your latest 20 assessments</h3>
      <button
        className="btn btn-outline"
        disabled={busy}
        onClick={() => {
          void refresh().catch((e) => setMessage(e.message));
        }}
      >
        Refresh assessments
      </button>
      {!records.length && <p>No assessments available in this view.</p>}
      {records.map((r) => (
        <article key={r.id}>
          <p>
            Call {r.call_id} ·{" "}
            {r.source_current
              ? "Matches current saved answer"
              : r.source_available
                ? "Answer or evidence changed"
                : "Source unavailable; labels withheld"}
          </p>
          {r.labels && (
            <dl>
              {Object.entries(fields).map(([key, field]) => (
                <div key={key}>
                  <dt>{field.title}</dt>
                  <dd>{String(r.labels[key]).replaceAll("_", " ")}</dd>
                </div>
              ))}
            </dl>
          )}
        </article>
      ))}
    </details>
  );
}
