import { useEffect, useRef, useState } from "react";
import { api } from "./api";
import { sessionContext } from "./sessionContext";
import { liveIntentScope } from "./liveIntent";
import { readDelivery, saveDelivery, clearDelivery } from "./referenceDelivery";
import {
  checkedPublishedReferences,
  withdrawalDraft,
  confirmWithdrawal,
  checkedWithdrawal,
  checkedWithdrawalReceipt,
  withdrawalReasons,
  withdrawalRejectedPermanently,
  type PublishedReference,
  type ReferenceWithdrawal,
} from "./referenceWithdrawal";
type Row = Record<string, any>;
const message = (e: unknown) =>
  e instanceof Error
    ? e.message
    : "Reference withdrawal could not be confirmed.";
export function ReferenceWithdrawals({
  me,
  onReviewRevision,
}: {
  me: Row;
  onReviewRevision?: (row: PublishedReference) => void;
}) {
  const enabled =
    me.mode === "local" &&
    me.synthetic &&
    me.permissions?.includes("members") &&
    me.permissions?.includes("policy");
  const scope = liveIntentScope(
    "reference-withdrawal",
    me.user.org_id,
    me.user.id,
    me.environment,
  );
  const [rows, setRows] = useState<PublishedReference[]>([]),
    [selected, setSelected] = useState<PublishedReference | null>(null);
  const [reason, setReason] = useState(""),
    [preview, setPreview] = useState<ReferenceWithdrawal | null>(null),
    [reviewed, setReviewed] = useState(false);
  const [pending, setPending] = useState<ReferenceWithdrawal | null>(null),
    [loading, setLoading] = useState(true),
    [saving, setSaving] = useState(false);
  const [blocked, setBlocked] = useState(false),
    [error, setError] = useState(""),
    [notice, setNotice] = useState(""),
    [clock, setClock] = useState(Date.now());
  const mounted = useRef(false),
    loads = useRef(0);
  useEffect(() => {
    mounted.current = true;
    const stop = sessionContext.subscribe(() => {
      loads.current++;
      setRows([]);
      setSelected(null);
      setPreview(null);
      setPending(null);
      setReason("");
      setReviewed(false);
      setLoading(false);
      setSaving(false);
      setBlocked(true);
      setNotice("");
      setError("");
    });
    if (enabled) void refresh();
    return () => {
      mounted.current = false;
      loads.current++;
      stop();
    };
  }, [scope, enabled]);
  useEffect(() => {
    setPreview(null);
    setReviewed(false);
  }, [reason, selected?.evidence_id, selected?.revision]);
  useEffect(() => {
    if (!preview) return;
    const timer = setInterval(() => setClock(Date.now()), 1000);
    return () => clearInterval(timer);
  }, [preview]);
  async function refresh(clearNotice = true) {
    const ticket = ++loads.current,
      snapshot = sessionContext.capture();
    const current = () =>
      mounted.current &&
      loads.current === ticket &&
      sessionContext.current(snapshot);
    setLoading(true);
    setSelected(null);
    setPreview(null);
    setReviewed(false);
    setReason("");
    setError("");
    if (clearNotice) setNotice("");
    let storageReady = false;
    try {
      const saved = readDelivery(sessionStorage, scope, checkedWithdrawal);
      storageReady = true;
      if (current()) {
        setPending(saved);
        setBlocked(false);
      }
      const items = checkedPublishedReferences(
        await api("/v1/reference-evidence/published"),
        me.user.id,
      );
      if (current()) setRows(items);
    } catch (e) {
      if (current()) {
        setRows([]);
        setError(message(e));
        if (!storageReady) setBlocked(true);
      }
    } finally {
      if (current()) setLoading(false);
    }
  }
  function prepare() {
    setError("");
    setNotice("");
    try {
      if (!selected)
        throw Error(
          "Choose your published evidence and refresh its current revision.",
        );
      setPreview(withdrawalDraft(selected, reason));
      setReviewed(false);
      setClock(Date.now());
    } catch (e) {
      setError(message(e));
    }
  }
  async function deliver(original?: ReferenceWithdrawal) {
    if (loading || saving || blocked) return;
    const snapshot = sessionContext.capture();
    const current = () => mounted.current && sessionContext.current(snapshot);
    let event: ReferenceWithdrawal | null = null;
    setError("");
    setNotice("");
    try {
      if (original)
        event = saveDelivery(
          sessionStorage,
          scope,
          original,
          checkedWithdrawal,
        );
      else {
        if (!preview)
          throw Error("Preview and review the exact withdrawal first.");
        event = saveDelivery(
          sessionStorage,
          scope,
          confirmWithdrawal(preview, reviewed),
          checkedWithdrawal,
        );
      }
      setPending(event);
      setSaving(true);
      const result = checkedWithdrawalReceipt(
        await api("/v1/reference-evidence/events", "POST", event),
        event,
      );
      if (!current()) return;
      clearDelivery(sessionStorage, scope, event, checkedWithdrawal);
      setPending(readDelivery(sessionStorage, scope, checkedWithdrawal));
      setPreview(null);
      setSelected(null);
      setReviewed(false);
      await refresh(false);
      if (current())
        setNotice(
          "Withdrawal receipt confirmed for evidence " +
            result.evidence_id +
            ", revision " +
            result.revision +
            ". Earlier review pins cannot authorize new work. Already-dispatched effects still require their normal outcome verification or reconciliation.",
        );
    } catch (e) {
      if (!current()) return;
      if (event && withdrawalRejectedPermanently(e)) {
        try {
          clearDelivery(sessionStorage, scope, event, checkedWithdrawal);
          setPending(readDelivery(sessionStorage, scope, checkedWithdrawal));
          setPreview(null);
          setReviewed(false);
          setSelected(null);
          await refresh(false);
          if (current())
            setError(
              "The server refused this exact withdrawal metadata: " +
                message(e) +
                " This attempt is not a confirmed withdrawal. Check the refreshed history and review any required next action.",
            );
        } catch (storageError) {
          setBlocked(true);
          setError(message(storageError));
        }
      } else {
        try {
          setPending(readDelivery(sessionStorage, scope, checkedWithdrawal));
        } catch {
          setBlocked(true);
        }
        setError(
          message(e) +
            " Resolve any saved original withdrawal before starting another.",
        );
      }
    } finally {
      if (current()) setSaving(false);
    }
  }
  if (!enabled) return null;
  const locked = loading || saving || blocked || !!pending;
  return (
    <section
      className="panel runtime-card"
      aria-label="Published reference evidence"
    >
      <h2>Your published reference evidence</h2>
      <p>
        Own historical reference metadata in {me.environment}. Source
        identifiers and hashes shown here do not restore document access.
        Withdrawal does not need a new source read and cannot undo an
        already-dispatched effect.
      </p>
      <button
        type="button"
        className="btn"
        disabled={loading || saving}
        onClick={() => void refresh()}
      >
        Refresh published reference evidence
      </button>
      {loading && <p role="status">Loading own published metadata…</p>}
      {error && (
        <p className="ops-alert error" role="alert">
          {error}
        </p>
      )}
      {notice && <p role="status">{notice}</p>}
      {pending && (
        <div className="ops-alert" role="status">
          <p>
            Original withdrawal delivery awaiting confirmation: evidence{" "}
            {pending.evidence_id}, revision {pending.revision}. Only its
            original metadata is retained in this tab; no source text. Closing
            this view does not cancel delivery.
          </p>
          <button
            className="btn btn-outline"
            disabled={loading || saving || blocked}
            onClick={() => void deliver(pending)}
          >
            Retry original withdrawal delivery
          </button>
        </div>
      )}
      {!loading && !rows.length && (
        <p>
          No evidence published by this account is recorded in this environment.
        </p>
      )}
      <div className="runtime-table">
        <table>
          <thead>
            <tr>
              <th>Evidence</th>
              <th>Recorded state</th>
              <th>Source metadata</th>
              <th>Manage</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.evidence_id}>
                <td>
                  <code>{row.evidence_id}</code>
                  <br />
                  Revision {row.revision}
                </td>
                <td>
                  {row.status}
                  <br />
                  {row.subject_ids.length} recorded recipients
                </td>
                <td>
                  {row.source.document_id}
                  <br />
                  Version {row.source.document_version} · passage{" "}
                  {row.source.chunk}
                </td>
                <td>
                  <button
                    type="button"
                    className="btn"
                    disabled={locked || !row.can_withdraw}
                    aria-label={"Review withdrawal for " + row.evidence_id}
                    onClick={() => {
                      setSelected(row);
                      setReason("");
                      setPreview(null);
                      setReviewed(false);
                      setError("");
                      setNotice("");
                    }}
                  >
                    Review withdrawal
                  </button>
                  {onReviewRevision && (
                    <button
                      type="button"
                      className="btn"
                      disabled={locked || row.revision >= 20}
                      aria-label={"Review next revision for " + row.evidence_id}
                      onClick={() => onReviewRevision(row)}
                    >
                      Review next revision
                    </button>
                  )}
                  {!row.can_withdraw && (
                    <small>
                      Check current producer access, recorded state and the
                      20-revision limit.
                    </small>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {selected && !pending && (
        <fieldset disabled={locked}>
          <legend>Prepare reference withdrawal</legend>
          <p>
            Evidence {selected.evidence_id} · current recorded revision{" "}
            {selected.revision}. The source pin and recipient set will be
            preserved.
          </p>
          <label>
            Reference withdrawal reason
            <select value={reason} onChange={(e) => setReason(e.target.value)}>
              <option value="">Choose a reviewed reason</option>
              {Object.entries(withdrawalReasons).map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </select>
          </label>
          <button
            type="button"
            className="btn btn-outline"
            disabled={!reason}
            onClick={prepare}
          >
            Preview reference withdrawal
          </button>
        </fieldset>
      )}
      {preview && !pending && (
        <section
          className="ops-alert"
          aria-label="Exact reference withdrawal review"
        >
          <h3>Review withdrawal metadata</h3>
          <p>
            Evidence {preview.evidence_id}. Withdraw revision{" "}
            {preview.withdraws_revision} with new revision {preview.revision}.
            Reason: {withdrawalReasons[preview.reason]}. Source{" "}
            {preview.source.document_id} · version{" "}
            {preview.source.document_version} · passage {preview.source.chunk}.
            The {preview.subject_ids.length} recorded recipients are unchanged.
          </p>
          <p>
            This stops the earlier evidence pins from authorizing new work once
            the server records withdrawal. It is not cancellation or reversal of
            a dispatched purchase.
          </p>
          <label>
            <input
              type="checkbox"
              checked={reviewed}
              disabled={locked}
              onChange={(e) => setReviewed(e.target.checked)}
            />{" "}
            I reviewed this exact evidence revision and withdrawal reason.
          </label>
          <button
            type="button"
            className="btn btn-primary"
            disabled={locked || !reviewed || preview.expires_at * 1000 <= clock}
            onClick={() => void deliver()}
          >
            Withdraw reviewed reference evidence
          </button>
          <button
            type="button"
            className="btn"
            disabled={locked}
            onClick={() => {
              setPreview(null);
              setReviewed(false);
            }}
          >
            Discard withdrawal preview
          </button>
        </section>
      )}
    </section>
  );
}
