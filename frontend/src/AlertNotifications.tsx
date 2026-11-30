import { useEffect, useRef, useState } from "react";
import { api } from "./api";
import { liveIntentScope, sendLiveIntent } from "./liveIntent";
import { acknowledgeRecovery, readRecovery } from "./inferenceRecovery";
import {
  alertNotificationPolicyRequest,
  alertNotificationSendRequest,
} from "./alertNotificationRequest";
type Row = Record<string, any>;
const BASE = "/v1/alert-notifications";
export function AlertNotifications({ me }: { me: Row }) {
  const [data, setData] = useState<Row | null>(null),
    [history, setHistory] = useState<Row[]>([]),
    [samples, setSamples] = useState<Row[]>([]);
  const [enabled, setEnabled] = useState(false),
    [sampleId, setSampleId] = useState(""),
    [note, setNote] = useState("");
  const [busy, setBusy] = useState(false),
    [message, setMessage] = useState("");
  const generation = useRef(0);
  const owner = me.permissions?.includes("members"),
    operator = me.permissions?.includes("operate");
  const scope = (kind: "policy" | "notification") =>
    liveIntentScope(
      kind === "policy" ? "alert-notification-policy" : "alert-notification",
      me.user.org_id,
      me.user.id,
      me.environment,
    );
  async function refresh() {
    const sequence = ++generation.current;
    const [current, notices, checks] = await Promise.all([
      api(BASE),
      api(BASE + "/history"),
      api("/v1/operational-alerts/history?kind=sample"),
    ]);
    if (sequence !== generation.current) return;
    setData(current);
    setHistory(notices.items);
    setSamples(
      checks.items.filter(
        (row: Row) => row.status === "firing" && !row.stale_policy,
      ),
    );
    setEnabled(current.policy.enabled);
    setSampleId("");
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
      const result = task ? await task() : null;
      await refresh();
      setNote("");
      setMessage(
        result
          ? "Receipt " +
              result.id +
              ": " +
              result.status +
              ". Recovery and replay never send another request."
          : "Saved state reloaded. No notification was sent.",
      );
    } catch (e) {
      setMessage((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function recover(kind: "policy" | "notification") {
    const pending = readRecovery(sessionStorage, scope(kind));
    if (!pending)
      throw Error(
        "No unacknowledged delivery receipt for this account and environment.",
      );
    const result = await api(BASE + "/" + kind + "/recover", "POST", {
      key: pending.key,
    });
    acknowledgeRecovery(sessionStorage, scope(kind), pending, result);
    return result;
  }
  return (
    <details className="panel runtime-card">
      <summary>Explicit alert webhook delivery</summary>
      <h3>Send a saved firing alert · {me.environment}</h3>
      <p>
        Delivery is disabled by default. An owner reviews an
        operator-provisioned HTTPS receiver. Operators can then explicitly send
        a fresh saved firing check. Only coarse firing metrics and
        workspace/environment identifiers leave the app; review reasons and
        record contents are not sent.
      </p>
      {message && <p role="status">{message}</p>}
      <button className="btn" disabled={busy} onClick={() => void act()}>
        Reload delivery state (discards edits)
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
        onClick={() => void act(() => recover("notification"))}
      >
        Recover send receipt without resending
      </button>
      {data && (
        <>
          <p>
            Policy version {data.policy.version} ·{" "}
            {data.policy.enabled ? "owner enabled" : "disabled"} · receiver{" "}
            {data.receiver.available
              ? "provisioned for this scope"
              : "not provisioned for this scope"}
          </p>
          <p>
            Receiver host: {data.receiver.configured_host || "not provisioned"}
          </p>
          {!data.receiver.available && (
            <p>
              The operator must provision a compatible scoped receiver and
              signing input before delivery can be enabled. No destination or
              secret is entered here.
            </p>
          )}
          <label className="field">
            <span>Reason for the next policy change or explicit send</span>
            <textarea
              disabled={busy}
              minLength={10}
              maxLength={500}
              value={note}
              onChange={(e) => setNote(e.target.value)}
            />
          </label>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              void act(() => {
                const body = alertNotificationPolicyRequest(
                  data.policy.version,
                  enabled,
                  data.receiver.destination_binding,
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
              <legend>Owner delivery review</legend>
              <label>
                <input
                  type="checkbox"
                  checked={enabled}
                  onChange={(e) => setEnabled(e.target.checked)}
                />
                Allow explicit sends to the provisioned receiver
              </label>
              <button className="btn" type="submit">
                Save delivery policy without sending
              </button>
            </fieldset>
          </form>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              void act(() => {
                const sample = samples.find((row) => row.id === sampleId);
                if (!sample) throw Error("Select a saved firing check.");
                const body = alertNotificationSendRequest(
                  data.policy.version,
                  sample as {
                    id: string;
                    status: string;
                    stale_policy: boolean;
                  },
                  note,
                );
                return sendLiveIntent(
                  sessionStorage,
                  scope("notification"),
                  body,
                  (key) => api(BASE + "/send", "POST", body, key),
                );
              });
            }}
          >
            <fieldset
              disabled={
                busy ||
                !operator ||
                !data.policy.enabled ||
                !data.receiver.available
              }
            >
              <legend>Explicit operator send</legend>
              <label className="field">
                <span>
                  Saved firing check (must be no more than 15 minutes old)
                </span>
                <select
                  required
                  value={sampleId}
                  onChange={(e) => setSampleId(e.target.value)}
                >
                  <option value="">Choose a saved check</option>
                  {samples.map((row) => (
                    <option key={row.id} value={row.id}>
                      {new Date(row.sampled_at * 1000).toLocaleString()} ·{" "}
                      {row.id}
                    </option>
                  ))}
                </select>
              </label>
              <p>
                Record a current manual alert check in the threshold panel above
                first. Each check can be admitted only once per destination,
                including after an uncertain result. Review the ledger before
                creating a new check.
              </p>
              <button className="btn" type="submit">
                Send selected firing alert once
              </button>
            </fieldset>
          </form>
          <h4>Recent delivery intents</h4>
          {!history.length && <p>No notification intent recorded.</p>}
          {history.map((row) => (
            <article key={row.id}>
              <p>
                {row.id} · {row.status} ·{" "}
                {new Date(row.created * 1000).toLocaleString()} · check{" "}
                {row.sample_id}
              </p>
              {row.status === "queued" && (
                <p>
                  Queued by an approved monitor route. A separate worker must
                  recheck authorization and observations before sending.
                </p>
              )}
              {row.status === "cancelled" && (
                <p>
                  Cancelled before transport. Review the route, access, current
                  observation and signing input. This intent will not be
                  retried.
                </p>
              )}
              {row.status === "accepted" && (
                <p>
                  The receiver acknowledged this event. Human notification and
                  downstream delivery have not been verified.
                </p>
              )}
              {["pending", "unknown"].includes(row.status) && (
                <p role="status">
                  Delivery may have occurred. Investigate the receiver using
                  this event ID. No automatic retry is performed.
                </p>
              )}
              <p>
                Firing signals: {row.payload.rules.length} · alert policy{" "}
                {row.payload.alert_policy_version}
              </p>
            </article>
          ))}
          <p>{data.boundary}</p>
        </>
      )}
    </details>
  );
}
