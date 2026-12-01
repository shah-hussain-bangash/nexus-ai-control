import { useEffect, useRef, useState } from "react";
import { api } from "./api";
import { liveIntentScope, sendLiveIntent } from "./liveIntent";
import { acknowledgeRecovery, readRecovery } from "./inferenceRecovery";
import { automaticAlertRouteRequest } from "./automaticAlertRouteRequest";
type Row = Record<string, any>;
const BASE = "/v1/alert-routing";
const reasons: Record<string, string> = {
  disabled: "Automatic routing is disabled.",
  route_owner_revoked:
    "The route's configuring owner no longer has the required access.",
  configuring_owner_revoked:
    "A configuring owner no longer has the required access.",
  monitor_policy_changed:
    "Monitor settings changed or monitoring is disabled. Review the route again.",
  delivery_policy_changed:
    "Delivery settings changed or delivery is disabled. Review the route again.",
  alert_policy_changed:
    "Alert thresholds changed. Review the monitor and route again.",
  destination_changed:
    "The receiver changed or is unavailable. Review delivery and the route again.",
  notification_history_capacity:
    "The retained notification history is full. Existing receipts were preserved.",
  configuration_inconsistent:
    "Conflicting current configuration requires owner review.",
};
export function AutomaticAlertRouting({ me }: { me: Row }) {
  const [data, setData] = useState<Row | null>(null),
    [history, setHistory] = useState<Row[]>([]);
  const [enabled, setEnabled] = useState(false),
    [note, setNote] = useState("");
  const [busy, setBusy] = useState(false),
    [message, setMessage] = useState("");
  const generation = useRef(0);
  const owner = me.permissions?.includes("members");
  const scope = liveIntentScope(
    "automatic-alert-route",
    me.user.org_id,
    me.user.id,
    me.environment,
  );
  async function refresh() {
    const sequence = ++generation.current;
    const [current, revisions] = await Promise.all([
      api(BASE),
      api(BASE + "/history"),
    ]);
    if (sequence !== generation.current) return;
    setData(current);
    setHistory(revisions.items);
    setEnabled(current.policy.enabled);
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
          ? "Route receipt acknowledged. No monitor or delivery process was started."
          : "Saved route and monitor queue state reloaded. No check or send was triggered.",
      );
    } catch (e) {
      setMessage((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function recover() {
    const pending = readRecovery(sessionStorage, scope);
    if (!pending)
      throw Error(
        "No unacknowledged route receipt for this account and environment.",
      );
    const row = await api(BASE + "/recover", "POST", { key: pending.key });
    acknowledgeRecovery(sessionStorage, scope, pending, row);
    return row;
  }
  return (
    <details className="panel runtime-card">
      <summary>Automatic monitor alert routing</summary>
      <h3>Reviewed periodic firing alerts · {me.environment}</h3>
      <p>
        Disabled by default. After owner approval, a running monitor can queue a
        firing episode. A separate delivery worker checks current authorization
        and observations before one send attempt. Saving this form starts
        neither process.
      </p>
      {message && <p role="status">{message}</p>}
      <button className="btn" disabled={busy} onClick={() => void act()}>
        Reload route and dependencies (discards edits)
      </button>
      <button className="btn" disabled={busy} onClick={() => void act(recover)}>
        Recover route receipt without activating it
      </button>
      {data && (
        <>
          <p>
            Route version {data.policy.version} ·{" "}
            {data.policy.enabled ? "enabled" : "disabled"}
          </p>
          {data.blocked_reason && (
            <p role="status">
              {reasons[data.blocked_reason] || "The route needs owner review."}
            </p>
          )}
          <p>
            Reviewed monitor {data.policy.monitor_version} · current monitor{" "}
            {data.monitor.version}; reviewed delivery{" "}
            {data.policy.delivery_version} · current delivery{" "}
            {data.delivery.version}.
          </p>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              void act(() => {
                const body = automaticAlertRouteRequest(
                  data.policy.version,
                  data.monitor as { version: number; enabled: boolean },
                  data.delivery as { version: number; enabled: boolean },
                  enabled,
                  note,
                );
                return sendLiveIntent(sessionStorage, scope, body, (key) =>
                  api(BASE, "PUT", body, key),
                );
              });
            }}
          >
            <fieldset disabled={busy || !owner}>
              <legend>Owner route review</legend>
              <label>
                <input
                  type="checkbox"
                  checked={enabled}
                  onChange={(e) => setEnabled(e.target.checked)}
                />
                Route new firing episodes using these exact policies
              </label>
              <label className="field">
                <span>Review reason</span>
                <textarea
                  required
                  minLength={10}
                  maxLength={500}
                  value={note}
                  onChange={(e) => setNote(e.target.value)}
                />
              </label>
              <p>
                A new route review can queue an already-firing condition at the
                next monitor check. Disabling blocks new claims; a send already
                admitted may finish.
              </p>
              <button className="btn" type="submit">
                Save reviewed automatic route
              </button>
            </fieldset>
          </form>
          <h4>Last saved monitor routing state</h4>
          {data.last_routing ? (
            <p>
              {data.last_routing.status}
              {data.last_routing.reason
                ? " · " +
                  (reasons[data.last_routing.reason] ||
                    "Configuration or observation prevents routing.")
                : ""}
              {data.last_routing.notification_id
                ? " · notification " + data.last_routing.notification_id
                : ""}
            </p>
          ) : (
            <p>No monitor routing observation recorded.</p>
          )}
          <p>
            Inspect queued, accepted, cancelled, pending or unknown intents in
            the delivery history above. An unchanged firing episode does not
            create repeated sends. A condition that clears and later fires
            starts a new episode. Receipt recovery never queues or sends;
            pending or unknown intents are never retried.
          </p>
          <h4>Recent route receipts</h4>
          {history.map((row) => (
            <p key={row.id}>
              Version {row.version} · {row.status} ·{" "}
              {row.enabled ? "enabled" : "disabled"} · monitor{" "}
              {row.monitor_version} · delivery {row.delivery_version}
            </p>
          ))}
          <p>{data.boundary}</p>
        </>
      )}
    </details>
  );
}
