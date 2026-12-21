import { useEffect, useRef, useState } from "react";
import { api, ApiError } from "./api";
import { sessionContext } from "./sessionContext";
import { checkedReferenceList, usableReference, type ReferenceEvidence } from "./referenceEvidence";

export function ReferenceEvidencePicker({selected, onSelect, now, disabled}: {
  selected: ReferenceEvidence | null; onSelect: (value: ReferenceEvidence | null) => void;
  now: number; disabled: boolean;
}) {
  const [rows, setRows] = useState<ReferenceEvidence[]>([]);
  const [busy, setBusy] = useState(false), [error, setError] = useState("");
  const [loaded, setLoaded] = useState(false), [passage, setPassage] = useState("");
  const epoch = useRef(0);
  useEffect(() => {
    const clear = () => {epoch.current++; setRows([]); onSelect(null); setPassage(""); setError(""); setBusy(false); setLoaded(false);};
    const unsubscribe = sessionContext.subscribe(clear);
    void load();
    return () => {epoch.current++; unsubscribe();};
  }, []);
  async function load() {
    const ticket = ++epoch.current, snapshot = sessionContext.capture();
    setBusy(true); setError(""); setPassage(""); setRows([]); onSelect(null); setLoaded(false);
    try {
      const result = checkedReferenceList(await api("/v1/reference-evidence"));
      if (ticket === epoch.current && sessionContext.current(snapshot)) {setRows(result); setLoaded(true);}
    } catch (e) {
      if (ticket === epoch.current && sessionContext.current(snapshot))
        setError(e instanceof ApiError && e.code === "REFERENCE_CONSUMER_REQUIRED"
          ? "Workspace sign-in does not grant reference consumer access. An administrator must explicitly grant it."
          : (e as Error).message);
    } finally {if (ticket === epoch.current) setBusy(false);}
  }
  async function inspect(record: ReferenceEvidence) {
    if (!record.source || disabled || busy) return;
    const ticket = ++epoch.current, snapshot = sessionContext.capture(), pin = record.source;
    setBusy(true); setPassage(""); setError("");
    try {
      const value = await api("/v1/documents/" + encodeURIComponent(pin.document_id) +
        "/citations/" + pin.document_version + "/" + pin.chunk);
      if (value.sha256 !== pin.sha256 || value.content_hash !== pin.document_sha256)
        throw Error("The pinned passage changed. Refresh reference evidence.");
      if (ticket === epoch.current && sessionContext.current(snapshot)) setPassage(value.excerpt);
    } catch (e) {
      if (ticket === epoch.current && sessionContext.current(snapshot)) {onSelect(null); setError((e as Error).message);}
    } finally {if (ticket === epoch.current) setBusy(false);}
  }
  return <section aria-label="Reference evidence selection" className="ops-alert">
    <h3>Reference evidence</h3>
    <p>Local synthetic handoff only. Recorded producer review does not approve an action or establish native NAWA access.</p>
    <button className="btn btn-outline" type="button" disabled={disabled || busy} onClick={() => void load()}>Refresh reference evidence</button>
    {busy && <p role="status">Checking permitted reference evidence…</p>}
    {error && <p className="error" role="alert">{error}</p>}
    {loaded && !rows.length && <p>No reference evidence is visible to this account in this environment.</p>}
    {rows.map(row => <article key={row.evidence_id} className="ops-alert">
      <strong>Evidence {row.evidence_id} · revision {row.revision}</strong>
      <p>Recorded status: {row.status}. {usableReference(row, now)
        ? "Current for evidence review; independent approvals still apply."
        : "Unavailable for new work: check withdrawal, expiry, application grants and source access."}</p>
      <p>Expires <time dateTime={new Date(row.expires_at * 1000).toISOString()}>{new Date(row.expires_at * 1000).toLocaleString()}</time>.</p>
      {row.source ? <p>Source {row.source.document_id} · version {row.source.document_version} · passage {row.source.chunk}</p>
        : <p>Source details withheld because the pinned document is not currently readable.</p>}
      <div className="live-actions">
        <button className="btn btn-outline" type="button" disabled={disabled || busy || !row.source}
          onClick={() => void inspect(row)}>Read reference passage</button>
        <button className="btn btn-outline" type="button" aria-pressed={selected?.evidence_id === row.evidence_id}
          disabled={disabled || busy || !usableReference(row, now)} onClick={() => {setPassage(""); onSelect(row);}}>
          {selected?.evidence_id === row.evidence_id ? "Reference selected" : "Use reference evidence"}
        </button>
      </div>
    </article>)}
    {passage && <blockquote aria-label="Reference source passage">{passage}</blockquote>}
  </section>;
}
