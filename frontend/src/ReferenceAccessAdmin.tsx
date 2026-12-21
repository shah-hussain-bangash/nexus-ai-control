import { useEffect, useRef, useState } from "react";
import { api, ApiError } from "./api";
import { sessionContext } from "./sessionContext";
import { Modal } from "./RuntimeDialog";
import {
  referenceAccessDirectory,
  referenceAccessChange,
  referenceAccessAcknowledged,
  type ReferenceAccess,
} from "./referenceAccess";
type Me = {
  user: { id: string; org_id: string };
  environment: string;
  mode: string;
  synthetic: boolean;
  permissions?: string[];
};
const message = (e: unknown) =>
  e instanceof Error ? e.message : "Reference access could not be loaded.";

export function ReferenceAccessAdmin({ me }: { me: Me }) {
  const allowed =
    me.mode === "local" &&
    me.synthetic &&
    me.permissions?.includes("policy") &&
    me.permissions?.includes("members");
  const [members, setMembers] = useState<ReferenceAccess[]>([]),
    [draft, setDraft] = useState<ReferenceAccess | null>(null);
  const [producer, setProducer] = useState(false),
    [consumer, setConsumer] = useState(false);
  const [note, setNote] = useState(""),
    [reviewed, setReviewed] = useState(false);
  const [loading, setLoading] = useState(false),
    [busy, setBusy] = useState(false),
    [needsRefresh, setNeedsRefresh] = useState(true);
  const [error, setError] = useState(""),
    [notice, setNotice] = useState("");
  const mounted = useRef(false),
    epoch = useRef(0);
  const scope = JSON.stringify([me.user.org_id, me.user.id, me.environment]);
  useEffect(() => {
    mounted.current = true;
    const unsubscribe = sessionContext.subscribe(() => {
      epoch.current++;
      setMembers([]);
      setDraft(null);
      setNote("");
      setReviewed(false);
      setNeedsRefresh(true);
      setLoading(false);
      setBusy(false);
      setNotice("");
      setError("");
    });
    if (allowed) void refresh();
    return () => {
      mounted.current = false;
      epoch.current++;
      unsubscribe();
    };
  }, [scope, allowed]);
  async function refresh(clearNotice = true) {
    const ticket = ++epoch.current,
      snapshot = sessionContext.capture();
    const current = () =>
      mounted.current &&
      epoch.current === ticket &&
      sessionContext.current(snapshot);
    setLoading(true);
    setNeedsRefresh(true);
    setDraft(null);
    setNote("");
    setReviewed(false);
    setError("");
    if (clearNotice) setNotice("");
    try {
      const [directory, entitlements] = await Promise.all([
        api("/v1/member-admin"),
        api("/v1/reference-evidence/entitlements"),
      ]);
      const rows = referenceAccessDirectory(directory, entitlements);
      if (!current()) return false;
      setMembers(rows);
      setNeedsRefresh(false);
      return true;
    } catch (e) {
      if (current()) {
        setMembers([]);
        setError(message(e));
      }
      return false;
    } finally {
      if (current()) setLoading(false);
    }
  }
  function open(member: ReferenceAccess) {
    if (busy || loading || needsRefresh || !member.active) return;
    setDraft({ ...member });
    setProducer(member.producer);
    setConsumer(member.consumer);
    setNote("");
    setReviewed(false);
    setError("");
    setNotice("");
  }
  async function save(event: React.FormEvent) {
    event.preventDefault();
    if (!allowed || !draft || busy || loading || needsRefresh) return;
    let payload;
    try {
      payload = referenceAccessChange(
        draft,
        producer,
        consumer,
        note,
        reviewed,
      );
    } catch (e) {
      setError(message(e));
      return;
    }
    const snapshot = sessionContext.capture(),
      ticket = ++epoch.current,
      subject = draft;
    const current = () =>
      mounted.current &&
      epoch.current === ticket &&
      sessionContext.current(snapshot);
    setBusy(true);
    setError("");
    setNotice("");
    try {
      const result = await api(
        "/v1/reference-evidence/entitlements/" + encodeURIComponent(subject.id),
        "PUT",
        payload,
      );
      if (!current()) return;
      referenceAccessAcknowledged(result, subject, payload);
      setDraft(null);
      const refreshed = await refresh(false);
      if (mounted.current && sessionContext.current(snapshot))
        setNotice(
          refreshed
            ? "Reference access change recorded. Current saved access is shown below."
            : "Reference access change acknowledged, but the directory could not refresh. Refresh saved access before continuing.",
        );
    } catch (e) {
      if (current()) {
        setNeedsRefresh(true);
        setError(
          e instanceof ApiError && e.status === 409
            ? "Reference access changed while you were reviewing. Refresh saved access and review again."
            : message(e) +
                " The outcome may be unconfirmed. Refresh saved access before another change; this screen will not resend automatically.",
        );
      }
    } finally {
      if (mounted.current && sessionContext.current(snapshot)) setBusy(false);
    }
  }
  if (!allowed) return null;
  const locked = busy || loading || needsRefresh;
  return (
    <section
      className="panel runtime-card"
      aria-label="Reference application access"
    >
      <div className="live-actions">
        <div>
          <h2>Reference application access</h2>
          <p>
            Explicit producer and consumer grants for {me.environment}.
            Workspace sign-in creates neither grant.
          </p>
        </div>
        <button
          className="btn"
          disabled={busy || loading}
          onClick={() => void refresh()}
        >
          Refresh reference access
        </button>
      </div>
      <p>
        Local synthetic handoff only. These grants do not establish native NAWA
        membership, grant document access or approve a purchase. Changing a member's
        grant version invalidates their earlier consumer authority and evidence
        they published. Restoring the flags requires a fresh reviewed evidence
        revision for that authority. Other consumers retain their own access.
      </p>
      {loading && <p role="status">Loading saved reference access…</p>}
      {error && !draft && (
        <p className="ops-alert error" role="alert">
          {error}
        </p>
      )}
      {notice && <p role="status">{notice}</p>}
      {needsRefresh && !loading && (
        <p>
          Refresh saved access before making another change. Check the current
          member and version; refreshing never resends a change.
        </p>
      )}
      <div className="runtime-table">
        <table>
          <thead>
            <tr>
              <th>Member</th>
              <th>Producer</th>
              <th>Consumer</th>
              <th>Grant version</th>
              <th>Manage</th>
            </tr>
          </thead>
          <tbody>
            {members.map((member) => (
              <tr key={member.id}>
                <td>
                  <strong>{member.name}</strong>
                  <br />
                  {member.email}
                  <br />
                  {member.active ? "Active" : "Inactive"} · {member.role}
                </td>
                <td>{member.producer ? "Granted" : "Not granted"}</td>
                <td>{member.consumer ? "Granted" : "Not granted"}</td>
                <td>{member.version || "No saved grant"}</td>
                <td>
                  <button
                    className="btn"
                    disabled={locked || !member.active}
                    aria-label={"Review reference access for " + member.name}
                    onClick={() => open(member)}
                  >
                    Review access
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!loading && !needsRefresh && !members.length && (
        <p>No workspace members are available.</p>
      )}
      <p className="muted">
        Up to 200 explicit grant records per environment. Historical run records
        remain governed by existing workspace retention rules. Removing
        application access cannot undo a dispatched business effect.
      </p>
      {draft && (
        <Modal
          title="Review reference application access"
          onClose={() => {
            if (!busy) setDraft(null);
          }}
        >
          <form className="runtime-form" onSubmit={save}>
            <p>
              Member: <strong>{draft.name}</strong> · {draft.email}.
              Environment: <strong>{me.environment}</strong>. Expected grant
              version: {draft.version}.
            </p>
            <p>
              Saved access: producer{" "}
              {draft.producer ? "granted" : "not granted"}; consumer{" "}
              {draft.consumer ? "granted" : "not granted"}.
            </p>
            <fieldset disabled={locked}>
              <legend>Proposed reference access</legend>
              <label>
                <input
                  type="checkbox"
                  checked={producer}
                  onChange={(e) => {
                    setProducer(e.target.checked);
                    setReviewed(false);
                  }}
                />{" "}
                Producer access
              </label>
              <label>
                <input
                  type="checkbox"
                  checked={consumer}
                  onChange={(e) => {
                    setConsumer(e.target.checked);
                    setReviewed(false);
                  }}
                />{" "}
                Consumer access
              </label>
              <p>
                Proposed access: producer {producer ? "granted" : "not granted"}
                ; consumer {consumer ? "granted" : "not granted"}. This changes
                application access and invalidates this member's earlier consumer
                authority and any evidence they published.
              </p>
              <label>
                Reference access change reason
                <input
                  required
                  minLength={5}
                  maxLength={500}
                  value={note}
                  onChange={(e) => {
                    setNote(e.target.value);
                    setReviewed(false);
                  }}
                />
              </label>
              <label>
                <input
                  type="checkbox"
                  checked={reviewed}
                  onChange={(e) => setReviewed(e.target.checked)}
                />{" "}
                I reviewed this member, environment and exact reference access
                change.
              </label>
            </fieldset>
            {error && (
              <p className="error" role="alert">
                {error}
              </p>
            )}
            <footer>
              <button
                type="button"
                className="btn"
                disabled={busy}
                onClick={() => setDraft(null)}
              >
                Close review
              </button>
              <button
                className="btn btn-primary"
                disabled={
                  locked ||
                  !reviewed ||
                  note.trim().length < 5 ||
                  (producer === draft.producer && consumer === draft.consumer)
                }
              >
                {busy
                  ? "Saving reference access…"
                  : "Save reviewed reference access"}
              </button>
            </footer>
          </form>
        </Modal>
      )}
    </section>
  );
}
