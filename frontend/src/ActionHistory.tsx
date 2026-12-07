import { useEffect, useState } from "react";
import { RefreshCw, Search } from "lucide-react";
import { api } from "./api";

type Row = Record<string, any>;
type Page = { items: Row[]; has_more: boolean; next_cursor: string | null };
const outcomes = [
  ["all", "All outcomes"],
  ["awaiting_approval", "Awaiting approval"],
  ["queued", "Queued"],
  ["executing", "Executing"],
  ["denied", "Denied by policy"],
  ["rejected", "Rejected"],
  ["expired", "Expired"],
  ["failed", "Failed"],
  ["blocked", "Blocked at dispatch"],
  ["outcome_unknown", "Outcome unknown"],
  ["verified", "Verified"],
];

export function ActionHistory({
  renderRows,
  revision,
}: {
  renderRows: (rows: Row[]) => React.ReactNode;
  revision: number;
}) {
  const [draft, setDraft] = useState("");
  const [criteria, setCriteria] = useState({ q: "", status: "all" });
  const [cursor, setCursor] = useState("");
  const [previous, setPrevious] = useState<string[]>([]);
  const [page, setPage] = useState<Page | null>(null);
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState("");
  const [reload, setReload] = useState(0);
  function latest() {
    setCursor("");
    setPrevious([]);
    setReload((v) => v + 1);
  }
  useEffect(() => {
    setCursor("");
    setPrevious([]);
  }, [revision]);
  useEffect(() => {
    let active = true;
    setBusy(true);
    setError("");
    setPage(null);
    const params = new URLSearchParams({ ...criteria, limit: "25" });
    if (cursor) params.set("cursor", cursor);
    api<Page>("/v1/action-history?" + params)
      .then((value) => {
        if (active) setPage(value);
      })
      .catch((e: Error) => {
        if (active) setError(e.message);
      })
      .finally(() => {
        if (active) setBusy(false);
      });
    return () => {
      active = false;
    };
  }, [criteria, cursor, revision, reload]);
  return (
    <section
      className="panel action-history"
      aria-labelledby="action-history-heading"
    >
      <div className="panel-heading">
        <div>
          <h2 id="action-history-heading">Action ledger</h2>
          <p>Search all recorded requests in this workspace and environment.</p>
        </div>
        <button
          className="btn btn-outline"
          onClick={latest}
          disabled={busy}
          aria-label="Refresh action history"
        >
          <RefreshCw size={16} /> Latest requests
        </button>
      </div>
      <form
        className="history-outcomes"
        onSubmit={(e) => {
          e.preventDefault();
          setCursor("");
          setPrevious([]);
          setCriteria((value) => ({ ...value, q: draft.trim() }));
        }}
      >
        <label className="history-query">
          <Search size={16} aria-hidden="true" /> Search actions
          <input
            type="search"
            dir="auto"
            maxLength={120}
            value={draft}
            onChange={(e) => setDraft(e.target.value)}
            placeholder="Reference, supplier, agent or purpose…"
          />
        </label>
        <label htmlFor="action-outcome">Outcome</label>
        <select
          id="action-outcome"
          value={criteria.status}
          onChange={(e) => {
            setCursor("");
            setPrevious([]);
            setCriteria((value) => ({ ...value, status: e.target.value }));
          }}
        >
          {outcomes.map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
        </select>
        <button className="btn btn-outline" type="submit">
          Search history
        </button>
      </form>
      <p className="history-hint">
        Select Search history to apply text. Refresh to include new or changed
        requests.
      </p>
      {busy && (
        <p role="status" className="history-hint">
          Loading request history…
        </p>
      )}
      {error && (
        <div className="history-hint" role="alert">
          <p>{error}</p>
          <button className="btn btn-outline" onClick={latest}>
            Start at latest requests
          </button>
        </div>
      )}
      {!busy && page && (
        <>
          <p className="history-hint" role="status">
            Page {previous.length + 1} · {page.items.length}{" "}
            {page.items.length === 1 ? "request" : "requests"}
            {page.has_more ? " · More available" : " · End of results"}
            {criteria.q && (
              <>
                {" "}
                · Search: <bdi>{criteria.q}</bdi>
              </>
            )}
          </p>
          {page.items.length ? (
            renderRows(page.items)
          ) : (
            <div className="history-hint">
              <h3>No actions match these filters</h3>
              <p>
                Clear the search or choose another outcome. Other requests may
                still need attention.
              </p>
            </div>
          )}
          <nav className="history-outcomes" aria-label="Action history pages">
            <button
              className="btn btn-outline"
              disabled={!previous.length}
              onClick={() => {
                setCursor(previous[previous.length - 1]);
                setPrevious((value) => value.slice(0, -1));
              }}
            >
              Previous page
            </button>
            <button
              className="btn btn-outline"
              disabled={!page.has_more || !page.next_cursor}
              onClick={() => {
                setPrevious((value) => [...value, cursor]);
                setCursor(page.next_cursor!);
              }}
            >
              Next page
            </button>
          </nav>
        </>
      )}
    </section>
  );
}
