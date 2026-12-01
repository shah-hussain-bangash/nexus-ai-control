import { useEffect, useRef, useState } from "react";
import { api } from "./api";
import { liveIntentScope, sendLiveIntent } from "./liveIntent";
import { acknowledgeRecovery, readRecovery } from "./inferenceRecovery";
import {
  inferenceObjectiveRequest,
  objectivePercentToBps,
} from "./inferenceObjectiveRequest";
type Row = Record<string, any>;
const BASE = "/v1/inference-service-objectives";
const labels: Record<string, string> = {
  recorded_completion: "Recorded completion",
  timely_recorded_completion: "Completion within duration target",
};
export function InferenceServiceObjectives({ me }: { me: Row }) {
  const [data, setData] = useState<Row | null>(null),
    [history, setHistory] = useState<Row[]>([]),
    [policies, setPolicies] = useState<Row[]>([]);
  const [enabled, setEnabled] = useState(false),
    [days, setDays] = useState(7),
    [minimum, setMinimum] = useState(100);
  const [completion, setCompletion] = useState("99.00"),
    [timely, setTimely] = useState("95.00"),
    [duration, setDuration] = useState(30000);
  const [note, setNote] = useState(""),
    [busy, setBusy] = useState(false),
    [message, setMessage] = useState("");
  const generation = useRef(0),
    owner = me.permissions?.includes("members"),
    operator = me.permissions?.includes("operate");
  const scope = (kind: "policy" | "sample") =>
    liveIntentScope(
      kind === "policy"
        ? "inference-objective-policy"
        : "inference-objective-sample",
      me.user.org_id,
      me.user.id,
      me.environment,
    );
  async function refresh() {
    const sequence = ++generation.current;
    const [current, samples, revisions] = await Promise.all([
      api(BASE),
      api(BASE + "/history"),
      api(BASE + "/history?kind=policy"),
    ]);
    if (sequence !== generation.current) return;
    setData(current);
    setHistory(samples.items);
    setPolicies(revisions.items);
    const policy = current.policy;
    setEnabled(policy.enabled);
    setDays(policy.window_days);
    setMinimum(policy.minimum_calls);
    setCompletion((policy.completion_target_bps / 100).toFixed(2));
    setTimely((policy.timely_target_bps / 100).toFixed(2));
    setDuration(policy.duration_threshold_ms);
  }
  useEffect(() => {
    void refresh().catch((e) => setMessage(e.message));
    return () => {
      generation.current++;
    };
  }, []);
  async function act(task?: () => Promise<Row>) {
    setBusy(true);
    setMessage("");
    try {
      const row = task ? await task() : null;
      await refresh();
      setNote("");
      setMessage(
        row
          ? "Objective receipt acknowledged. Existing measurements and inference calls were not reinterpreted or changed."
          : "Current readings reloaded. No measurement receipt was saved.",
      );
    } catch (e) {
      setMessage((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function recover(kind: "policy" | "sample") {
    const pending = readRecovery(sessionStorage, scope(kind));
    if (!pending)
      throw Error(
        "No unacknowledged objective receipt for this account and environment.",
      );
    const row = await api(BASE + "/" + kind + "/recover", "POST", {
      key: pending.key,
    });
    acknowledgeRecovery(sessionStorage, scope(kind), pending, row);
    return row;
  }
  function reading(row: Row) {
    return (
      <section aria-label="Recorded inference objective measurement">
        <p>
          Status: {row.status.replaceAll("_", " ")} · {row.counts.total} matured
          calls · minimum {row.minimum_calls}
        </p>
        <p>
          Window: {new Date(row.window_start * 1000).toLocaleString()} to before{" "}
          {new Date(row.window_end_exclusive * 1000).toLocaleString()}.
        </p>
        {row.objectives.map((objective: Row) => (
          <p key={objective.metric}>
            {labels[objective.metric]}: {objective.numerator}/
            {objective.denominator} ·{" "}
            {objective.percent_floor == null
              ? "no data"
              : objective.percent_floor + "%"}{" "}
            · target {(objective.target_bps / 100).toFixed(2)}% ·{" "}
            {objective.status.replaceAll("_", " ")}
          </p>
        ))}
        <p>
          Pending {row.counts.pending} · unknown {row.counts.unknown} ·
          reconciled {row.counts.reconciled} · other {row.counts.other} ·
          completed without valid positive timing{" "}
          {row.counts.completed_without_valid_timing}.
        </p>
      </section>
    );
  }
  return (
    <details className="panel runtime-card">
      <summary>Recorded inference service objectives</summary>
      <h3>Recorded completion and duration · {me.environment}</h3>
      <p>
        Objectives use recorded calls, not uptime or answer-quality
        measurements. The window ends five minutes ago so recent unresolved
        calls are not selectively ignored. Older pending, unknown and reconciled
        calls count as noncompletion. Too little data never produces a passing
        result.
      </p>
      {message && <p role="status">{message}</p>}
      <button className="btn" disabled={busy} onClick={() => void act()}>
        Reload measurements and policy (discards edits)
      </button>
      <button
        className="btn"
        disabled={busy}
        onClick={() => void act(() => recover("policy"))}
      >
        Recover policy receipt
      </button>
      <button
        className="btn"
        disabled={busy}
        onClick={() => void act(() => recover("sample"))}
      >
        Recover measurement without resampling
      </button>
      {data && (
        <>
          <h4>Current unsaved measurement · policy {data.policy.version}</h4>
          {reading(data.live)}
          <label className="field">
            <span>Reason for the next policy change or saved measurement</span>
            <textarea
              minLength={10}
              maxLength={500}
              value={note}
              onChange={(e) => setNote(e.target.value)}
              disabled={busy}
            />
          </label>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              void act(() => {
                const body = inferenceObjectiveRequest(
                  data.policy.version,
                  enabled,
                  days,
                  minimum,
                  objectivePercentToBps(completion),
                  objectivePercentToBps(timely),
                  duration,
                  note,
                );
                return sendLiveIntent(
                  sessionStorage,
                  scope("policy"),
                  body,
                  (key) => api(BASE + "/policy", "PUT", body, key),
                );
              });
            }}
          >
            <fieldset disabled={busy || !owner}>
              <legend>Owner objective policy</legend>
              <label>
                <input
                  type="checkbox"
                  checked={enabled}
                  onChange={(e) => setEnabled(e.target.checked)}
                />
                Enable objective evaluation
              </label>
              {(
                [
                  ["Window days (1–30)", days, setDays, 1, 30],
                  [
                    "Minimum matured calls (1–1000000)",
                    minimum,
                    setMinimum,
                    1,
                    1000000,
                  ],
                  [
                    "Positive recorded-duration threshold in milliseconds (1–300000)",
                    duration,
                    setDuration,
                    1,
                    300000,
                  ],
                ] as const
              ).map(([label, value, setter, min, max]) => (
                <label className="field" key={label}>
                  <span>{label}</span>
                  <input
                    type="number"
                    required
                    step={1}
                    min={min}
                    max={max}
                    value={Number.isNaN(value) ? "" : value}
                    onChange={(e) => setter(e.target.valueAsNumber)}
                  />
                </label>
              ))}
              <label className="field">
                <span>Recorded completion target (%)</span>
                <input
                  type="number"
                  required
                  min="0.01"
                  max="100"
                  step="0.01"
                  value={completion}
                  onChange={(e) => setCompletion(e.target.value)}
                />
              </label>
              <label className="field">
                <span>Completion within recorded-duration target (%)</span>
                <input
                  type="number"
                  required
                  min="0.01"
                  max="100"
                  step="0.01"
                  value={timely}
                  onChange={(e) => setTimely(e.target.value)}
                />
              </label>
              <button className="btn" type="submit">
                Save objective policy
              </button>
            </fieldset>
          </form>
          <button
            className="btn"
            disabled={busy || !operator}
            onClick={() =>
              void act(() => {
                if (
                  note.trim().length < 10 ||
                  note.length > 500 ||
                  /[\u0000-\u001f\u007f]/.test(note)
                )
                  throw Error("Use a visible 10–500 character reason.");
                const body = {
                  expected_version: data.policy.version,
                  note: note.trim(),
                };
                return sendLiveIntent(
                  sessionStorage,
                  scope("sample"),
                  body,
                  (key) => api(BASE + "/sample", "POST", body, key),
                );
              })
            }
          >
            Save current measurement receipt
          </button>
          <h4>Recent saved measurements</h4>
          {history.map((row) => (
            <article key={row.id}>
              <p>
                {row.id} · policy {row.policy_version} ·{" "}
                {row.stale_policy ? "earlier policy" : "current policy"} ·
                sampled {new Date(row.sampled_at * 1000).toLocaleString()}
              </p>
              {reading(row)}
            </article>
          ))}
          <h4>Recent policy revisions</h4>
          {policies.map((row) => (
            <p key={row.id}>
              Version {row.version} · {row.status} ·{" "}
              {row.enabled ? "enabled" : "disabled"} · {row.window_days} days ·
              minimum {row.minimum_calls} calls
            </p>
          ))}
          <p>{data.boundary}</p>
        </>
      )}
    </details>
  );
}
