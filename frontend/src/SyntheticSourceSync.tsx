import { useEffect, useRef, useState } from "react";
import { api } from "./api";
import { sessionContext } from "./sessionContext";
import { liveIntentScope, sendLiveIntent } from "./liveIntent";
import { readRecovery, acknowledgeRecovery, type RecoveryRecord } from "./inferenceRecovery";

type Proposed = {title: string; content: string; allowed_roles: string[]; version: number};
type Plan = {cursor: number; next_cursor: number; complete: boolean; preview_digest: string;
  changes: {external_id: string; operation: string; previous_version: number | null; proposed: Proposed | null}[]};
type Receipt = {id: string; status: string; committed_cursor?: number; current_cursor: number; replayed: boolean};

export function SyntheticSourceSync({me, onApplied}: {
  me: Record<string, any>; onApplied: () => void;
}) {
  const scope = liveIntentScope("synthetic-source-sync", me.user.org_id, me.user.id, me.environment);
  const [plan, setPlan] = useState<Plan | null>(null);
  const [pending, setPending] = useState<RecoveryRecord | null>(null);
  const [note, setNote] = useState(""), [reviewed, setReviewed] = useState(false);
  const [busy, setBusy] = useState(false), [error, setError] = useState(""), [notice, setNotice] = useState("");
  const ticket = useRef(0);
  useEffect(() => {
    const clear = () => {ticket.current++; setPlan(null); setPending(null); setNote(""); setReviewed(false); setError(""); setNotice(""); setBusy(false);};
    clear();
    try {setPending(readRecovery(sessionStorage, scope, true));} catch (e) {setError((e as Error).message);}
    const stop = sessionContext.subscribe(clear);
    return () => {ticket.current++; stop();};
  }, [scope]);
  async function load() {
    const current = ++ticket.current, snapshot = sessionContext.capture();
    setBusy(true); setPlan(null); setReviewed(false); setError("");
    try {
      const value = await api<Plan>("/v1/synthetic-source-sync");
      if (current === ticket.current && sessionContext.current(snapshot)) setPlan(value);
    } catch (e) {if (current === ticket.current && sessionContext.current(snapshot)) setError((e as Error).message);}
    finally {if (current === ticket.current) setBusy(false);}
  }
  async function action(command: "apply" | "recover" | "cancel-pending") {
    if (busy || command === "apply" && (!plan || plan.complete || pending || !reviewed || note.trim().length < 5) ||
        command !== "apply" && !pending) return;
    const current = ++ticket.current, snapshot = sessionContext.capture();
    setBusy(true); setError(""); setNotice("");
    const valid = () => current === ticket.current && sessionContext.current(snapshot);
    try {
      let value: Receipt;
      if (command === "apply") {
        const body = {expected_cursor: plan!.cursor, preview_digest: plan!.preview_digest, reviewed: true, note: note.trim()};
        value = await sendLiveIntent(sessionStorage, scope, body, key =>
          api<Receipt>("/v1/synthetic-source-sync/apply", "POST", body, key));
      } else {
        value = await api<Receipt>("/v1/synthetic-source-sync/" + command, "POST", {key: pending!.key});
        acknowledgeRecovery(sessionStorage, scope, pending!, value);
      }
      if (valid()) {
        setPending(null); setPlan(null); setReviewed(false); setNote("");
        setNotice(value.status === "cancelled"
          ? "Pending sync cancelled. A delayed request using that key cannot apply changes."
          : "Source snapshot " + value.committed_cursor + " committed. Current checkpoint: " + value.current_cursor + ".");
        onApplied();
      }
    } catch (e) {
      if (valid()) {
        setError((e as Error).message); setPlan(null); setReviewed(false);
        try {setPending(readRecovery(sessionStorage, scope, true));} catch (stored) {setError((stored as Error).message);}
      }
    } finally {if (current === ticket.current) setBusy(false);}
  }
  return <section className="panel runtime-card" aria-label="Synthetic source synchronization">
    <h3>Synthetic source synchronization</h3>
    <p>Review three reference snapshots: add two sources, update policy text and revoke auditor access, then remove deleted supplier terms. Local edits stop synchronization for review. No customer system is connected.</p>
    <button className="btn btn-outline" disabled={busy || !!pending} onClick={() => void load()}>Preview next source snapshot</button>
    {pending && <div className="ops-alert">
      <p>A synchronization request is awaiting confirmation. Recover its result or cancel the pending key before a new review.</p>
      <button className="btn" disabled={busy} onClick={() => void action("recover")}>Recover source synchronization</button>
      <button className="btn" disabled={busy} onClick={() => void action("cancel-pending")}>Cancel pending synchronization</button>
    </div>}
    {error && <p role="alert" className="error">{error}</p>}
    {notice && <p role="status">{notice}</p>}
    {plan && <div>
      <p>Source checkpoint: {plan.cursor} / 3{plan.complete ? " · Reference synchronization complete." : " · Proposed snapshot: " + plan.next_cursor}</p>
      {plan.changes.map(change => <article className="ops-alert" key={change.external_id}>
        <strong>{change.operation.toUpperCase()} · {change.external_id}</strong>
        {change.proposed ? <>
          <p>{change.proposed.title} · version {change.proposed.version}</p>
          <blockquote>{change.proposed.content}</blockquote>
          <p>Additional reader roles: {change.proposed.allowed_roles.join(", ") || "none"}. Author and owner/security access remains.</p>
        </> : <p>Remove active content and search chunks. Earlier citations will no longer resolve.</p>}
      </article>)}
      {!plan.complete && <form onSubmit={e => {e.preventDefault(); void action("apply");}}>
        <label className="field"><span>Source synchronization review note</span>
          <input required minLength={5} maxLength={500} disabled={busy} value={note} onChange={e => {setNote(e.target.value); setReviewed(false);}} /></label>
        <label><input type="checkbox" checked={reviewed} disabled={busy} onChange={e => setReviewed(e.target.checked)} /> I reviewed the source text, reader access and deletions.</label>
        <button className="btn btn-primary" disabled={busy || !reviewed || note.trim().length < 5}>Apply reviewed source snapshot</button>
      </form>}
    </div>}
  </section>;
}
