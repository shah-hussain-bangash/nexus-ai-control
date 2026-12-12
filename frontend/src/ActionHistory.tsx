import { useEffect, useState } from "react";
import { RefreshCw, Search } from "lucide-react";
import { api } from "./api";

type Row = Record<string, any>;
type Page = {
  items: Row[];
  has_more: boolean;
  next_cursor: string | null;
  reference_applied?: boolean;
};
const outcomes = [
  ["all", "All outcomes"],
  ["awaiting_approval", "Awaiting approval"],
  ["queued", "Queued"],
  ["executing", "Executing"],
  ["denied", "Denied by policy"],
  ["rejected", "Rejected"],
  ["changes_requested", "Changes requested"],
  ["expired", "Expired"],
  ["failed", "Failed"],
  ["blocked", "Blocked at dispatch"],
  ["outcome_unknown", "Outcome unknown"],
  ["verified", "Verified"],
];

const reviewStatuses = [
  ["all", "All review statuses"],
  ["pending", "Pending"],
  ["approved", "Approved"],
  ["rejected", "Rejected"],
  ["changes_requested", "Changes requested"],
  ["expired", "Expired"],
];
type HistoryProps = {
  renderRows: (rows: Row[]) => React.ReactNode;
  revision: number;
  initialStatus?: string;
};
export function ActionHistory(props: HistoryProps) {
  return <RequestHistory {...props} kind="action" />;
}
export function ApprovalHistory(props: HistoryProps) {
  return <RequestHistory {...props} kind="approval" />;
}

function RequestHistory({
  renderRows,
  revision,
  kind,
  initialStatus = "all",
}: HistoryProps & { kind: "action" | "approval" }) {
  const approvals = kind === "approval";
  const [draft, setDraft] = useState("");
  const [draftReference, setDraftReference] = useState("");
  const [criteria, setCriteria] = useState({
    q: "",
    status: (kind === "action" && initialStatus === "outcome_unknown") ||
      (kind === "approval" && initialStatus === "pending") ? initialStatus : "all",
    reference: "",
  });
  const [cursor, setCursor] = useState("");
  const [previous, setPrevious] = useState<string[]>([]);
  const [savedPage, setSavedPage] = useState<{
    value: Page;
    path: string;
  } | null>(null);
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState("");
  const [reload, setReload] = useState(0);
  const params = new URLSearchParams({ ...criteria, limit: "25" });
  if (cursor) params.set("cursor", cursor);
  const path = `/v1/${kind}-history?` + params;
  const page = !error && savedPage?.path === path ? savedPage.value : null;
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
    if (!approvals) return;
    const interval = setInterval(() => setReload((value) => value + 1), 10000);
    return () => clearInterval(interval);
  }, [approvals]);
  useEffect(() => {
    let active = true;
    setBusy(true);
    setError("");
    api<Page>(path)
      .then((value) => {
        if (criteria.reference && value?.reference_applied !== true)
          throw new Error(
            "Reference lookup is unavailable. Refresh this application or clear the reference filter.",
          );
        if (active) setSavedPage({ value, path });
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
  }, [criteria, cursor, revision, reload, kind, path]);
  return (
    <section
      className="panel action-history"
      aria-labelledby={`${kind}-history-heading`}
      aria-busy={busy}
    >
      <div className="panel-heading">
        <div>
          <h2 id={`${kind}-history-heading`}>
            {approvals ? "Review requests" : "Action ledger"}
          </h2>
          <p>Search all recorded requests in this workspace and environment.</p>
        </div>
        <button
          className="btn btn-outline"
          onClick={latest}
          disabled={busy}
          aria-label={`Refresh ${kind} history`}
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
          setCriteria((value) => ({
            ...value,
            q: draft.trim(),
            reference: draftReference.trim(),
          }));
        }}
      >
        <label className="history-query">
          <Search size={16} aria-hidden="true" />{" "}
          {approvals ? "Search approvals" : "Search actions"}
          <input
            type="search"
            dir="auto"
            maxLength={120}
            value={draft}
            onChange={(e) => setDraft(e.target.value)}
            placeholder="Reference, supplier, agent or purpose…"
          />
        </label>
        <label htmlFor={`${kind}-outcome`}>
          {approvals ? "Review status" : "Outcome"}
        </label>
        <select
          id={`${kind}-outcome`}
          value={criteria.status}
          onChange={(e) => {
            setCursor("");
            setPrevious([]);
            setCriteria((value) => ({ ...value, status: e.target.value }));
          }}
        >
          {(approvals ? reviewStatuses : outcomes).map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
        </select>
        <button className="btn btn-outline" type="submit">
          Search history
        </button>
        <details className="history-reference">
          <summary>Find by request reference</summary>
          <label>
            Request reference
            <input
              type="text"
              dir="ltr"
              maxLength={104}
              value={draftReference}
              onChange={(event) => setDraftReference(event.target.value)}
              placeholder={
                approvals
                  ? "APR-1234ABCD, ACT-1234ABCD or full review ID"
                  : "ACT-1234ABCD or full action ID"
              }
            />
          </label>
          <p>
            Use a full ID or the short reference shown on a record. Text and
            status filters still apply. Select Search history to apply.
          </p>
        </details>
      </form>
      <p className="history-hint">
        Select Search history to apply text. Refresh to include new or changed
        requests.
      </p>
      {busy && !page && (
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
      {page && (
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
            {criteria.reference && (
              <>
                {" "}
                · Reference: <bdi dir="ltr">{criteria.reference}</bdi>
              </>
            )}
          </p>
          {criteria.reference && (page.items.length > 1 || page.has_more) && (
            <p className="history-hint" role="status">
              More than one request matches this reference. Open a record to
              check its full reference.
            </p>
          )}
          {page.items.length ? (
            renderRows(page.items)
          ) : (
            <div className="history-hint">
              <h3>
                {approvals
                  ? "No approvals match these filters"
                  : "No actions match these filters"}
              </h3>
              <p>
                Adjust the text, reference or status filters. Other requests may
                still need attention.
              </p>
            </div>
          )}
          <nav
            className="history-outcomes"
            aria-label={`${approvals ? "Approval" : "Action"} history pages`}
          >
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
