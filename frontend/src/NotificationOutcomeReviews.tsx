import { useEffect, useRef, useState } from "react";
import { api } from "./api";
import { liveIntentScope, sendLiveIntent } from "./liveIntent";
import { acknowledgeRecovery, readRecovery } from "./inferenceRecovery";
import { notificationReviewRequest } from "./notificationReviewRequest";
type Row = Record<string, any>;
const BASE = "/v1/alert-notification-reviews";
const outcomes: Record<string, string> = {
  reported_received: "Owner reports receiver receipt",
  reported_not_received: "Owner reports no receiver receipt",
  undetermined: "Still undetermined",
};
export function NotificationOutcomeReviews({ me }: { me: Row }) {
  const [notices, setNotices] = useState<Row[]>([]),
    [history, setHistory] = useState<Row[]>([]),
    [detail, setDetail] = useState<Row | null>(null);
  const [selected, setSelected] = useState(""),
    [outcome, setOutcome] = useState("undetermined"),
    [reference, setReference] = useState(""),
    [note, setNote] = useState("");
  const [busy, setBusy] = useState(false),
    [message, setMessage] = useState("");
  const generation = useRef(0),
    selectedRef = useRef("");
  const scope = liveIntentScope(
    "notification-outcome-review",
    me.user.org_id,
    me.user.id,
    me.environment,
  );
  async function refresh(id = selectedRef.current) {
    const sequence = ++generation.current;
    const [deliveries, reviews, receipt] = await Promise.all([
      api("/v1/alert-notifications/history?limit=50"),
      api(BASE + "/history"),
      id
        ? api(BASE + "?notification_id=" + encodeURIComponent(id))
        : Promise.resolve(null),
    ]);
    if (sequence !== generation.current) return;
    setNotices(deliveries.items);
    setHistory(reviews.items);
    setDetail(receipt);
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
      setReference("");
      setNote("");
      setMessage(
        result
          ? "Review receipt acknowledged. No transport status changed and no notification was sent."
          : "Current receipts reloaded. No investigation report was recorded.",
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
      throw Error("No unacknowledged review for this account and environment.");
    const result = await api(BASE + "/recover", "POST", { key: pending.key });
    acknowledgeRecovery(sessionStorage, scope, pending, result);
    selectedRef.current = result.notification_id;
    setSelected(result.notification_id);
    return result;
  }
  return (
    <details className="panel runtime-card">
      <summary>Owner review of uncertain notification outcomes</summary>
      <h3>Record an investigation · {me.environment}</h3>
      <p>
        These are owner reports, not independently verified receiver or
        human-delivery evidence. Recording or correcting a report never retries,
        requeues or changes the original transport status.
      </p>
      {message && <p role="status">{message}</p>}
      <button className="btn" disabled={busy} onClick={() => void act()}>
        Reload receipts (discards report edits)
      </button>
      <button className="btn" disabled={busy} onClick={() => void act(recover)}>
        Recover review receipt without recording another
      </button>
      <label className="field">
        <span>Recent delivery intent</span>
        <select
          value={selected}
          disabled={busy}
          onChange={(e) => {
            const id = e.target.value;
            selectedRef.current = id;
            setSelected(id);
            setDetail(null);
            setReference("");
            setNote("");
            void refresh(id).catch((error) => setMessage(error.message));
          }}
        >
          <option value="">Choose a receipt</option>
          {notices.map((row) => (
            <option key={row.id} value={row.id}>
              {row.status} · {row.id}
            </option>
          ))}
        </select>
      </label>
      {detail && (
        <>
          <p>
            Original transport status: {detail.notification.status} · current
            review version {detail.latest_version}.
          </p>
          {!detail.reviewable && (
            <p role="status">
              {detail.blocked_reason === "pending_grace_period"
                ? "Wait at least five minutes after admission or claim before reviewing an unfinished attempt."
                : "This receipt is not pending or unknown; an uncertain-outcome report is unavailable."}
            </p>
          )}
          {detail.latest && (
            <p>
              Latest owner report: {outcomes[detail.latest.outcome]} · reference{" "}
              {detail.latest.reference} ·{" "}
              {detail.latest.stale
                ? "transport receipt changed since this review"
                : "matches the current transport receipt"}
              .
            </p>
          )}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              void act(() => {
                const body = notificationReviewRequest(
                  detail.notification.id,
                  detail.snapshot,
                  detail.latest_version,
                  outcome,
                  reference,
                  note,
                );
                return sendLiveIntent(sessionStorage, scope, body, (key) =>
                  api(BASE, "POST", body, key),
                );
              });
            }}
          >
            <fieldset disabled={busy || !detail.reviewable}>
              <legend>Owner-reported findings</legend>
              <label className="field">
                <span>Reported outcome</span>
                <select
                  value={outcome}
                  onChange={(e) => setOutcome(e.target.value)}
                >
                  {Object.entries(outcomes).map(([value, label]) => (
                    <option key={value} value={value}>
                      {label}
                    </option>
                  ))}
                </select>
              </label>
              <label className="field">
                <span>
                  Investigation reference label (not fetched or independently
                  verified)
                </span>
                <input
                  required
                  minLength={3}
                  maxLength={200}
                  value={reference}
                  onChange={(e) => setReference(e.target.value)}
                />
              </label>
              <label className="field">
                <span>Investigation reason; do not include secrets</span>
                <textarea
                  required
                  minLength={20}
                  maxLength={1000}
                  value={note}
                  onChange={(e) => setNote(e.target.value)}
                />
              </label>
              <button className="btn" type="submit">
                Record owner report without resending
              </button>
            </fieldset>
          </form>
          <p>{detail.boundary}</p>
        </>
      )}
      <h4>Recent owner review receipts</h4>
      {history.map((row) => (
        <article key={row.id}>
          <p>
            Review {row.version} · notification {row.notification_id} ·{" "}
            {outcomes[row.outcome]} ·{" "}
            {row.stale
              ? "stale transport snapshot"
              : "current transport snapshot"}
          </p>
          <p>Reference: {row.reference}</p>
          <p>{row.note}</p>
        </article>
      ))}
    </details>
  );
}
