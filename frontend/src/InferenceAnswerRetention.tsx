import { useEffect, useRef, useState } from "react";
import { api } from "./api";
import { liveIntentScope, sendLiveIntent } from "./liveIntent";
import { acknowledgeRecovery, readRecovery } from "./inferenceRecovery";
import {
  answerRetentionConfirmation,
  answerRetentionApplyRequest,
} from "./answerRetentionRequest";
type Row = Record<string, any>;
const BASE = "/v1/inference-answer-retention";
export function InferenceAnswerRetention({ me }: { me: Row }) {
  const [data, setData] = useState<Row | null>(null),
    [offset, setOffset] = useState(0);
  const [enabled, setEnabled] = useState(false),
    [days, setDays] = useState(30);
  const [note, setNote] = useState(""),
    [confirmation, setConfirmation] = useState("");
  const [selected, setSelected] = useState<Row | null>(null);
  const [busy, setBusy] = useState(false),
    [message, setMessage] = useState("");
  const generation = useRef(0);
  const scope = (kind: "policy" | "plan") =>
    liveIntentScope(
      kind === "policy" ? "answer-retention-policy" : "answer-retention-plan",
      me.user.org_id,
      me.user.id,
      me.environment,
    );
  async function refresh() {
    const sequence = ++generation.current;
    const current = await api(BASE + "?offset=" + offset + "&limit=25");
    if (sequence !== generation.current) return;
    setData(current);
    setEnabled(current.policy.enabled);
    setDays(current.policy.minimum_age_days);
    setSelected(null);
    setConfirmation("");
  }
  useEffect(() => {
    void refresh().catch((e) => setMessage(e.message));
    return () => {
      generation.current++;
    };
  }, [offset]);
  async function act(task?: () => Promise<Row>) {
    setBusy(true);
    setMessage("");
    try {
      const row = task ? await task() : null;
      await refresh();
      setNote("");
      setMessage(
        row
          ? "Operation acknowledged: " +
              row.status +
              ". Current policy and inventory reloaded."
          : "Inventory reloaded. No answers were removed.",
      );
      if (row?.status === "previewed") setSelected(row);
    } catch (e) {
      setMessage((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function recover(kind: "policy" | "plan") {
    const pending = readRecovery(sessionStorage, scope(kind));
    if (!pending)
      throw Error(
        "No unacknowledged retention receipt for this account and environment.",
      );
    const row = await api(BASE + "/" + kind + "/recover", "POST", {
      key: pending.key,
    });
    acknowledgeRecovery(sessionStorage, scope(kind), pending, row);
    return row;
  }
  function reviewedNote() {
    if (
      note.trim().length < 10 ||
      note.length > 500 ||
      /[\u0000-\u001f\u007f]/.test(note)
    )
      throw Error("Use a visible 10–500 character review reason.");
    return note.trim();
  }
  return (
    <details className="panel runtime-card">
      <summary>Stored inference answer retention</summary>
      <h3>Review old answers before removal · {me.environment}</h3>
      <p>
        Only answer text and source excerpts of old completed calls are removed.
        Call identities, costs, token counts, provider references and original
        intent protection remain. Pending and uncertain calls are excluded.
        Nothing is removed automatically.
      </p>
      {message && <p role="status">{message}</p>}
      <button className="btn" disabled={busy} onClick={() => void act()}>
        Reload policy and inventory (discards edits)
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
        onClick={() => void act(() => recover("plan"))}
      >
        Recover preview receipt
      </button>
      {data && (
        <>
          <p>
            Policy version {data.policy.version} ·{" "}
            {data.policy.enabled ? "enabled for explicit previews" : "disabled"}{" "}
            · minimum call age {data.policy.minimum_age_days} days
          </p>
          <label className="field">
            <span>Review reason for the next operation</span>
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
                if (!Number.isInteger(days) || days < 7 || days > 3650)
                  throw Error("Choose 7–3650 whole days.");
                const body = {
                  expected_version: data.policy.version,
                  enabled,
                  minimum_age_days: days,
                  note: reviewedNote(),
                };
                return sendLiveIntent(
                  sessionStorage,
                  scope("policy"),
                  body,
                  (key) => api(BASE + "/policy", "PUT", body, key),
                );
              });
            }}
          >
            <fieldset disabled={busy}>
              <legend>Owner policy</legend>
              <label>
                <input
                  type="checkbox"
                  checked={enabled}
                  onChange={(e) => setEnabled(e.target.checked)}
                />
                Enable explicit answer-removal previews
              </label>
              <label className="field">
                <span>Minimum age since call creation, in days (7–3650)</span>
                <input
                  type="number"
                  required
                  min={7}
                  max={3650}
                  step={1}
                  value={Number.isNaN(days) ? "" : days}
                  onChange={(e) => setDays(e.target.valueAsNumber)}
                />
              </label>
              <button className="btn" type="submit">
                Save policy without removing answers
              </button>
            </fieldset>
          </form>
          <h4>Completed-call payload inventory</h4>
          <p>
            Call IDs and ages only. Answer text and excerpts are not exposed in
            this inventory. A hold protects the call from this tool until
            explicitly released.
          </p>
          {!data.items.length && (
            <p>No retained completed-call payloads on this page.</p>
          )}
          {data.items.map((row: Row) => (
            <div key={row.id}>
              <p>
                Call {row.id} · created{" "}
                {new Date(row.created * 1000).toLocaleString()} ·{" "}
                {row.hold.held
                  ? "held"
                  : row.eligible
                    ? "eligible for preview"
                    : "not eligible"}
              </p>
              <button
                className="btn"
                disabled={busy}
                onClick={() =>
                  void act(() =>
                    api(BASE + "/holds/" + row.id, "PUT", {
                      expected_version: row.hold.version,
                      held: !row.hold.held,
                      note: reviewedNote(),
                    }),
                  )
                }
              >
                {row.hold.held ? "Release hold" : "Protect with hold"}
              </button>
            </div>
          ))}
          <button
            className="btn"
            disabled={busy || offset === 0}
            onClick={() => setOffset(Math.max(0, offset - 25))}
          >
            Previous payloads
          </button>
          <button
            className="btn"
            disabled={busy || data.next_offset == null}
            onClick={() => setOffset(data.next_offset)}
          >
            Next payloads
          </button>
          <button
            className="btn"
            disabled={busy || !data.policy.enabled}
            onClick={() =>
              void act(() => {
                const body = {
                  expected_version: data.policy.version,
                  note: reviewedNote(),
                };
                return sendLiveIntent(
                  sessionStorage,
                  scope("plan"),
                  body,
                  (key) => api(BASE + "/plans", "POST", body, key),
                );
              })
            }
          >
            Preview next batch (up to 100 answers)
          </button>
          <h4>Recent removal previews and receipts</h4>
          {data.plans.map((plan: Row) => (
            <p key={plan.id}>
              <button
                className="btn"
                disabled={busy}
                onClick={() => {
                  setSelected(plan);
                  setConfirmation("");
                }}
              >
                Inspect {plan.id}
              </button>{" "}
              {plan.status} · {plan.targets.length} reviewed calls ·{" "}
              {plan.removed_count} removed
            </p>
          ))}
          {selected && (
            <section aria-label="Reviewed answer removal preview">
              <h4>
                Preview {selected.id} · {selected.status}
              </h4>
              <p>
                Policy {selected.policy_version} · expires{" "}
                {new Date(selected.expires * 1000).toLocaleString()} ·{" "}
                {selected.targets.length} target calls.{" "}
                {selected.more_candidates
                  ? "More candidates remain for a separate preview."
                  : ""}
              </p>
              {selected.targets.map((target: Row) => (
                <p key={target.id}>
                  Call {target.id} ·{" "}
                  {new Date(target.created * 1000).toLocaleString()}
                </p>
              ))}
              <p>
                Removal cannot be undone by this tool. Downloaded copies and
                backups are unaffected. A changed call, hold or policy
                invalidates the entire preview.
              </p>
              <label className="field">
                <span>Type {answerRetentionConfirmation}</span>
                <input
                  value={confirmation}
                  onChange={(e) => setConfirmation(e.target.value)}
                  disabled={busy}
                />
              </label>
              <button
                className="btn"
                disabled={busy || selected.status !== "previewed"}
                onClick={() =>
                  void act(() => {
                    const body = answerRetentionApplyRequest(
                      selected as {
                        id: string;
                        status: string;
                        policy_version: number;
                      },
                      data.policy.version,
                      confirmation,
                      reviewedNote(),
                    );
                    return api(
                      BASE + "/plans/" + selected.id + "/apply",
                      "POST",
                      body,
                    );
                  })
                }
              >
                Apply this reviewed removal
              </button>
            </section>
          )}
          <p>{data.boundary}</p>
        </>
      )}
    </details>
  );
}
