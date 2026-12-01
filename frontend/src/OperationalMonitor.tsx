import { useEffect, useRef, useState } from "react";
import { api } from "./api";
import { liveIntentScope, sendLiveIntent } from "./liveIntent";
import { acknowledgeRecovery, readRecovery } from "./inferenceRecovery";
import { operationalMonitorRequest } from "./operationalMonitorRequest";
import { alertMetrics } from "./operationalAlertRequest";
const reasonText: Record<string, string> = {
  disabled: "Periodic checks are disabled.",
  configuring_owner_revoked:
    "The configuring owner no longer has the required access.",
  alert_policy_changed:
    "Alert thresholds changed. Review them and save a new monitor configuration.",
  no_enabled_rules: "No alert thresholds are enabled.",
};
type Row = Record<string, any>;
const time = (value: number | null) =>
  value == null ? "not observed" : new Date(value * 1000).toLocaleString();
export function OperationalMonitor({ me }: { me: Row }) {
  const [data, setData] = useState<Row | null>(null),
    [history, setHistory] = useState<Row[]>([]);
  const [enabled, setEnabled] = useState(false),
    [interval, setInterval] = useState(60),
    [note, setNote] = useState("");
  const [busy, setBusy] = useState(false),
    [message, setMessage] = useState("");
  const generation = useRef(0);
  const owner = me.permissions?.includes("members");
  const scope = liveIntentScope(
    "ops-monitor-policy",
    me.user.org_id,
    me.user.id,
    me.environment,
  );
  async function refresh() {
    const sequence = ++generation.current;
    const [current, revisions] = await Promise.all([
      api("/v1/operational-monitor"),
      api("/v1/operational-monitor/history"),
    ]);
    if (sequence !== generation.current) return;
    setData(current);
    setHistory(revisions.items);
    setEnabled(current.policy.enabled);
    setInterval(current.policy.interval_seconds);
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
          ? "Receipt acknowledged. Current configuration reloaded; no worker was started."
          : "Latest saved worker state reloaded. No signal check was triggered.",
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
        "No unacknowledged monitor receipt for this account and environment.",
      );
    const result = await api("/v1/operational-monitor/recover", "POST", {
      key: pending.key,
    });
    acknowledgeRecovery(sessionStorage, scope, pending, result);
    return result;
  }
  return (
    <details className="panel runtime-card">
      <summary>Periodic operational monitor</summary>
      <h3>Periodic database checks · {me.environment}</h3>
      <p>
        Enable a schedule after reviewing the alert thresholds above. A
        separately started monitor worker performs checks. Saving here does not
        start a process, send notifications or take corrective actions.
      </p>
      {message && <p role="status">{message}</p>}
      <button className="btn" disabled={busy} onClick={() => void act()}>
        Reload state and configuration (discards edits)
      </button>
      <button className="btn" disabled={busy} onClick={() => void act(recover)}>
        Recover configuration receipt
      </button>
      {data && (
        <>
          <p>
            Configuration version {data.policy.version} · status{" "}
            {data.state.status} · recent check {data.state.fresh ? "yes" : "no"}
          </p>
          <p>
            Last worker check: {time(data.state.checked_at)} · next scheduled
            check: {time(data.state.next_due_at)}
          </p>
          {data.state.blocked_reason && (
            <p role="status">
              Monitoring condition:{" "}
              {reasonText[data.state.blocked_reason] ||
                "The monitor configuration needs review."}{" "}
              Review the current thresholds, membership and monitor
              configuration.
            </p>
          )}
          <p>
            Reviewed alert policy {data.policy.alert_policy_version} · current
            alert policy {data.alert_policy_version}. Changing thresholds
            requires a new monitor review before further signal sampling.
          </p>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              void act(() => {
                const body = operationalMonitorRequest(
                  data.policy.version,
                  data.alert_policy_version,
                  enabled,
                  interval,
                  note,
                );
                return sendLiveIntent(sessionStorage, scope, body, (key) =>
                  api("/v1/operational-monitor", "PUT", body, key),
                );
              });
            }}
          >
            <fieldset disabled={!owner || busy}>
              <legend>Owner configuration</legend>
              <label>
                <input
                  type="checkbox"
                  checked={enabled}
                  onChange={(e) => setEnabled(e.target.checked)}
                />
                Enable periodic checks with the reviewed alert policy
              </label>
              <label className="field">
                <span>Check interval in seconds (60–3600)</span>
                <input
                  type="number"
                  required
                  min={60}
                  max={3600}
                  step={1}
                  value={Number.isNaN(interval) ? "" : interval}
                  onChange={(e) => setInterval(e.target.valueAsNumber)}
                />
              </label>
              <label className="field">
                <span>Review reason</span>
                <textarea
                  required
                  minLength={10}
                  maxLength={1000}
                  value={note}
                  onChange={(e) => setNote(e.target.value)}
                />
              </label>
              <button className="btn" type="submit">
                Save reviewed monitor configuration
              </button>
            </fieldset>
          </form>
          {data.state.sample && (
            <section aria-label="Last periodic signal sample">
              <h4>Last saved sample · {data.state.sample.status}</h4>
              <p>
                Sampled {time(data.state.sample.sampled_at)} with alert policy{" "}
                {data.state.sample.policy_version}. This may be historical when
                monitoring is disabled, blocked or stale.
              </p>
              {data.state.sample.rules.map((rule: Row) => (
                <p key={rule.metric}>
                  {alertMetrics.find(
                    ([metric]) => metric === rule.metric,
                  )?.[1] || "Database signal"}
                  : {rule.value} · {rule.status} · threshold {rule.threshold} ·{" "}
                  {rule.severity}
                </p>
              ))}
            </section>
          )}
          <h4>Recent status transitions (up to 20)</h4>
          {!data.state.transitions.length && (
            <p>No worker observation recorded.</p>
          )}
          {data.state.transitions.map((row: Row, index: number) => (
            <p key={index}>
              {time(row.at)} · {row.status}
              {row.reason
                ? " · " +
                  (reasonText[row.reason] || "Configuration needs review")
                : ""}{" "}
              · monitor {row.monitor_version} · alert policy{" "}
              {row.alert_policy_version}
            </p>
          ))}
          <h4>Recent configuration receipts</h4>
          {history.map((row) => (
            <p key={row.id}>
              Version {row.version} · {row.status} · checks{" "}
              {row.enabled ? "enabled" : "disabled"} · {row.interval_seconds}{" "}
              seconds · alert policy {row.alert_policy_version}
            </p>
          ))}
          <p>{data.boundary}</p>
        </>
      )}
    </details>
  );
}
