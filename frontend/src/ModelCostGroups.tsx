import { useEffect, useRef, useState } from "react";
import { api } from "./api";
import { liveIntentScope, sendLiveIntent } from "./liveIntent";
import { readRecovery, acknowledgeRecovery } from "./inferenceRecovery";
import { costGroupRequest, type CostGroup } from "./costGroupRequest";
import { formatMicroUsd } from "./modelSpendingRequest";
type Row = Record<string, any>;
export function ModelCostGroups({ me }: { me: Row }) {
  const [data, setData] = useState<Row | null>(null),
    [history, setHistory] = useState<Row[]>([]),
    [groups, setGroups] = useState<CostGroup[]>([]),
    [assignments, setAssignments] = useState<Record<string, string>>({});
  const [period, setPeriod] = useState(""),
    [note, setNote] = useState(""),
    [message, setMessage] = useState(""),
    [busy, setBusy] = useState(false);
  const generation = useRef(0),
    canRead = me.permissions?.includes("export"),
    owner = me.permissions?.includes("members");
  const scope = liveIntentScope(
    "model-cost-groups",
    me.user.org_id,
    me.user.id,
    me.environment,
  );
  async function refresh() {
    const sequence = ++generation.current;
    const [current, previous] = await Promise.all([
      api("/v1/model-cost-groups?period=" + encodeURIComponent(period)),
      api("/v1/model-cost-groups/history"),
    ]);
    if (sequence !== generation.current) return;
    setData(current);
    setHistory(previous.items);
    setPeriod(current.report.period);
    setGroups(
      current.policy.groups.map((g: Row) => ({ id: g.id, label: g.label })),
    );
    setAssignments(
      Object.fromEntries(
        current.policy.groups.flatMap((g: Row) =>
          g.models.map((m: Row) => [m.model_id, g.id]),
        ),
      ),
    );
  }
  useEffect(() => {
    if (canRead) void refresh().catch((e) => setMessage(e.message));
    return () => {
      generation.current++;
    };
  }, [canRead]);
  async function act(task?: () => Promise<Row>) {
    setBusy(true);
    setMessage("");
    try {
      const row = task ? await task() : null;
      await refresh();
      setNote("");
      setMessage(
        row
          ? `Mapping receipt ${row.id}: version ${row.version}, ${row.status}. Loaded the current effective mapping; recovery does not reactivate an earlier version.`
          : "Selected month reloaded. No ledger or provider state changed.",
      );
    } catch (e) {
      setMessage((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  if (!canRead) return null;
  function add() {
    let number = 1;
    const names = new Set(groups.map((g) => g.label.toLowerCase()));
    while (names.has("cost group " + number)) number++;
    setGroups((before) => [
      ...before,
      { id: crypto.randomUUID(), label: "Cost group " + number },
    ]);
  }
  return (
    <details className="panel runtime-card">
      <summary>Monthly model cost groups</summary>
      <p>
        Combine recorded model-route costs into owner-defined groups. This uses
        the app's operator-priced ledger, not verified provider invoices or
        account balances. Held reservations remain estimates.
      </p>
      {message && <p role="status">{message}</p>}
      <label className="field">
        <span>UTC accounting month</span>
        <input
          type="month"
          value={period}
          disabled={busy}
          onChange={(e) => setPeriod(e.target.value)}
        />
      </label>
      <button className="btn" disabled={busy} onClick={() => void act()}>
        Reload selected month (discards mapping edits)
      </button>
      <button
        className="btn"
        disabled={busy}
        onClick={() =>
          void act(async () => {
            const pending = readRecovery(sessionStorage, scope);
            if (!pending)
              throw Error(
                "No unacknowledged mapping for this account and environment.",
              );
            const row = await api("/v1/model-cost-groups/recover", "POST", {
              key: pending.key,
            });
            acknowledgeRecovery(sessionStorage, scope, pending, row);
            return row;
          })
        }
      >
        Recover mapping receipt
      </button>
      {data && (
        <>
          <p>
            {data.report.period} · USD · saved mapping version{" "}
            {data.report.mapping_version} · {data.scope.environment} · sampled{" "}
            {new Date(data.report.sampled_at * 1000).toLocaleString()}
          </p>
          <p>
            The current saved mapping is applied to this month, including
            historical calls. A mapping change reattributes the report; the
            ledger and budgets stay unchanged. Unassigned includes unmatched and
            legacy routes.
          </p>
          <div className="runtime-table">
            <table>
              <thead>
                <tr>
                  <th>Group</th>
                  <th>Recorded charged cost</th>
                  <th>Held reservations</th>
                  <th>Calls</th>
                  <th>Charged</th>
                  <th>Pending</th>
                  <th>Unknown</th>
                  <th>Other states</th>
                </tr>
              </thead>
              <tbody>
                {[
                  ...data.report.groups.map((row: Row) => ({
                    ...row,
                    id: "group:" + row.id,
                  })),
                  {
                    id: "unassigned-summary",
                    label: "Unassigned",
                    ...data.report.unassigned,
                  },
                  {
                    id: "total-summary",
                    label: "All routes",
                    ...data.report.total,
                  },
                ].map((row: Row) => (
                  <tr key={row.id}>
                    <th scope="row">{row.label}</th>
                    <td>{formatMicroUsd(row.spent_micro_usd)}</td>
                    <td>{formatMicroUsd(row.held_micro_usd)}</td>
                    <td>{row.calls}</td>
                    <td>{row.charged_calls}</td>
                    <td>{row.pending_calls}</td>
                    <td>{row.unknown_calls}</td>
                    <td>{row.other_calls}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              void act(() => {
                const body = costGroupRequest(
                  data.policy.version,
                  groups,
                  data.models,
                  assignments,
                  note,
                );
                return sendLiveIntent(sessionStorage, scope, body, (key) =>
                  api("/v1/model-cost-groups", "PUT", body, key),
                );
              });
            }}
          >
            <fieldset disabled={busy || !owner}>
              <legend>
                Review group mapping (up to 20 groups, 200 assigned routes)
              </legend>
              {groups.map((group) => (
                <div key={group.id}>
                  <label className="field">
                    <span>Group name</span>
                    <input
                      required
                      minLength={2}
                      maxLength={80}
                      value={group.label}
                      onChange={(e) =>
                        setGroups((before) =>
                          before.map((g) =>
                            g.id === group.id
                              ? { ...g, label: e.target.value }
                              : g,
                          ),
                        )
                      }
                    />
                  </label>
                  <button
                    type="button"
                    className="btn"
                    onClick={() => {
                      setGroups((before) =>
                        before.filter((g) => g.id !== group.id),
                      );
                      setAssignments((before) =>
                        Object.fromEntries(
                          Object.entries(before).filter(
                            ([, id]) => id !== group.id,
                          ),
                        ),
                      );
                    }}
                  >
                    Remove group from proposed mapping
                  </button>
                </div>
              ))}
              <button
                className="btn"
                type="button"
                disabled={groups.length >= 20}
                onClick={add}
              >
                Add cost group
              </button>
              <p>
                Removing a group moves its routes to Unassigned after saving. It
                removes no calls or charges. Archived routes can be grouped for
                historical reporting.
              </p>
              {data.models.map((model: Row) => (
                <label className="field" key={model.id}>
                  <span>
                    {model.name} · v{model.version} · {model.status}
                  </span>
                  <select
                    value={assignments[model.id] ?? ""}
                    onChange={(e) =>
                      setAssignments((before) => ({
                        ...before,
                        [model.id]: e.target.value,
                      }))
                    }
                  >
                    <option value="">Unassigned</option>
                    {groups.map((group) => (
                      <option key={group.id} value={group.id}>
                        {group.label}
                      </option>
                    ))}
                  </select>
                </label>
              ))}
              {owner && (
                <>
                  <label className="field">
                    <span>Mapping reason (10–1000 characters; no secrets)</span>
                    <input
                      required
                      minLength={10}
                      maxLength={1000}
                      value={note}
                      onChange={(e) => setNote(e.target.value)}
                    />
                  </label>
                  <button
                    className="btn btn-primary"
                    disabled={note.trim().length < 10}
                  >
                    Save reviewed cost mapping
                  </button>
                </>
              )}
            </fieldset>
          </form>
          <h4>Recent mapping revisions (latest 20)</h4>
          {history.map((row) => (
            <p key={row.id}>
              Version {row.version} · {row.status} · {row.groups.length} groups
              · {row.note}
            </p>
          ))}
          <p>{data.boundary}</p>
        </>
      )}
    </details>
  );
}
