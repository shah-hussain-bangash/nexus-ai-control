import { useEffect, useId, useRef, useState } from "react";
import { api } from "./api";
import { Modal } from "./RuntimeDialog";
import { QuotationTable } from "./QuotationTable";
import { QuotationNumeralPreview } from "./QuotationNumeralPreview";
import { sessionContext } from "./sessionContext";
import { verifyQuotationEvidence, quotationEvidenceFilename } from "./quotationEvidence";
import { quotationRequest, checkedQuotationResult, type QuotationDraft, type QuotationLine, type QuotationResult, type SourcePin } from "./quotationReview";
const emptyLine = (): QuotationLine => ({ description: "", quantity: "", unit_price: "", stated_total: "" });
const emptyDraft = (): QuotationDraft => ({
  currency: "AED", lines: [emptyLine()], stated_subtotal: "", tax_percent: "",
  stated_tax: "", stated_total: "", compared_with_source: false,
});
export function QuotationReview({ source }: { source: SourcePin & { content: string } }) {
  const [open, setOpen] = useState(false), [draft, setDraft] = useState(emptyDraft);
  const [result, setResult] = useState<QuotationResult | null>(null);
  const [error, setError] = useState(""), [busy, setBusy] = useState(false);
  const [exportNotice, setExportNotice] = useState("");
  const sequence = useRef(0), active = useRef(true);
  const resultHeading = useRef<HTMLHeadingElement>(null), boundaryId = useId();
  useEffect(() => {
    if (open && result) resultHeading.current?.focus();
  }, [open, result]);
  useEffect(() => { active.current = true; return () => { active.current = false; sequence.current++; }; }, []);
  useEffect(() => sessionContext.subscribe(() => {
    sequence.current++; setBusy(false); setResult(null); setExportNotice("");
    setDraft(previous => ({ ...previous, compared_with_source: false }));
    setError("Workspace context changed. Refresh the source before reviewing or exporting.");
  }), []);
  function change(next: QuotationDraft, attestationOnly = false) {
    sequence.current++; setDraft(attestationOnly ? next : { ...next, compared_with_source: false }); setResult(null); setError(""); setExportNotice("");
  }
  function close() {
    sequence.current++; setOpen(false); setBusy(false); setResult(null); setError(""); setExportNotice("");
  }
  function line(index: number, field: keyof QuotationLine, value: string) {
    change({ ...draft, lines: draft.lines.map((row, i) => i === index ? { ...row, [field]: value } : row) });
  }
  async function check(event: React.FormEvent) {
    event.preventDefault(); setError(""); setResult(null); setExportNotice("");
    const token = ++sequence.current;
    try {
      const request = quotationRequest(source, draft);
      setBusy(true);
      const value = await api("/v1/documents/" + encodeURIComponent(source.id) + "/quotation-review", "POST", request);
      if (active.current && sequence.current === token)
        setResult(checkedQuotationResult(value, source, request));
    } catch (e) {
      if (active.current && sequence.current === token) setError((e as Error).message);
    } finally {
      if (active.current && sequence.current === token) setBusy(false);
    }
  }
  async function downloadEvidence() {
    if (!result || busy) return;
    const token = ++sequence.current, snapshot = sessionContext.capture();
    setError(""); setExportNotice(""); setBusy(true);
    try {
      const request = quotationRequest(source, draft);
      const value = await api("/v1/documents/" + encodeURIComponent(source.id) + "/quotation-review/evidence", "POST", request);
      const report = await verifyQuotationEvidence(value, source, request, snapshot.context);
      if (!active.current || sequence.current !== token || !sessionContext.current(snapshot)) return;
      const url = URL.createObjectURL(new Blob([JSON.stringify(report, null, 2)], { type: "application/json" }));
      const link = document.createElement("a");
      link.href = url; link.download = quotationEvidenceFilename(source);
      try { link.click(); } finally { setTimeout(() => URL.revokeObjectURL(url), 1000); }
      setExportNotice("Downloaded a private unsigned quotation snapshot. Its checksum is not proof of authenticity or purchase approval.");
    } catch (e) {
      if (active.current && sequence.current === token && sessionContext.current(snapshot)) {
        setError((e as Error).message); setResult(null);
        setDraft(previous => ({ ...previous, compared_with_source: false }));
      }
    } finally {
      if (active.current && sequence.current === token) setBusy(false);
    }
  }
  return <>
    <button className="btn btn-outline" onClick={() => { setOpen(true); change(emptyDraft()); }}>
      Check quotation arithmetic
    </button>
    {open && <Modal title="Review quotation arithmetic" onClose={close}>
      <div className="quotation-review-content">
      <p>Enter values you compared with the quotation. This checks arithmetic only.
        It does not verify extracted facts, tax treatment or supplier validity, and grants no purchase approval.</p>
      <p>Source version {source.version} · {source.env}</p>
      <details><summary>Read current published source text</summary><pre className="live-document">{source.content}</pre></details>
      <form onSubmit={check}>
        <label>Currency
          <select aria-label="Quotation currency" disabled={busy} value={draft.currency}
            onChange={e => change({ ...draft, currency: e.target.value as QuotationDraft["currency"] })}>
            <option>AED</option><option>USD</option><option>EUR</option>
          </select>
        </label>
        <p>Use plain decimal digits without separators or currency symbols. Up to 25 lines;
          quantities allow three decimal places and amounts allow two. Discounts, charges,
          mixed tax rates and other currency precisions are outside this check.</p>
        {draft.lines.map((row, index) => <fieldset key={index} disabled={busy}>
          <legend>Quotation line {index + 1}</legend>
          <label>Description<input aria-label={"Line " + (index + 1) + " description"} required maxLength={120}
            value={row.description} onChange={e => line(index, "description", e.target.value)} /></label>
          <label>Quantity<input aria-label={"Line " + (index + 1) + " quantity"} required inputMode="decimal"
            value={row.quantity} onChange={e => line(index, "quantity", e.target.value)} /></label>
          <label>Unit price<input aria-label={"Line " + (index + 1) + " unit price"} required inputMode="decimal"
            value={row.unit_price} onChange={e => line(index, "unit_price", e.target.value)} /></label>
          <label>Stated line total<input aria-label={"Line " + (index + 1) + " stated total"} required inputMode="decimal"
            value={row.stated_total} onChange={e => line(index, "stated_total", e.target.value)} /></label>
          <button type="button" className="btn btn-outline" disabled={draft.lines.length === 1}
            onClick={() => change({ ...draft, lines: draft.lines.filter((_, i) => i !== index) })}>Remove line {index + 1}</button>
        </fieldset>)}
        <button type="button" className="btn btn-outline" disabled={busy || draft.lines.length >= 25}
          onClick={() => change({ ...draft, lines: [...draft.lines, emptyLine()] })}>Add quotation line</button>
        {(["stated_subtotal", "tax_percent", "stated_tax", "stated_total"] as const).map(name => {
          const labels = { stated_subtotal: "Stated subtotal", tax_percent: "Entered tax percent",
            stated_tax: "Stated tax", stated_total: "Stated grand total" };
          return <label key={name}>{labels[name]}<input aria-label={labels[name]} required disabled={busy} inputMode="decimal"
            value={draft[name]} onChange={e => change({ ...draft, [name]: e.target.value })} /></label>;
        })}
        <QuotationNumeralPreview label="Quotation" draft={draft} disabled={busy} onApply={next => change(next)} />
        <label><input type="checkbox" disabled={busy} checked={draft.compared_with_source}
          onChange={e => change({ ...draft, compared_with_source: e.target.checked }, true)} />
          I compared these entered values with the quotation.</label>
        <p>Each quantity × price is rounded to two decimals, then summed. Tax is
          rounded once on that calculated subtotal. Half-cent ties round up.
          A different quotation rounding convention may produce differences.</p>
        <button className="btn btn-primary" disabled={busy || !draft.compared_with_source}>
          {busy ? "Checking arithmetic…" : "Check entered totals"}
        </button>
      </form>
      {error && <p className="error" role="alert">{error}</p>}
      {exportNotice && <p role="status">{exportNotice}</p>}
      {result && <section aria-label="Quotation arithmetic result">
        <h3 ref={resultHeading} tabIndex={-1} className="quotation-result-heading" aria-describedby={boundaryId}>{result.arithmetic_consistent ? "Arithmetic consistent" : "Differences found"}</h3>
        <p>Difference = stated minus calculated, in {result.currency}.</p>
        <QuotationTable label="Quotation arithmetic amounts"><table><thead><tr><th scope="col">Amount</th><th scope="col">Stated</th><th scope="col">Calculated</th><th scope="col">Difference</th></tr></thead>
          <tbody>
            {result.lines.map(row => <tr key={row.position}><th scope="row">Line {row.position}</th>
              <td>{row.stated}</td><td>{row.calculated}</td><td>{row.difference}</td></tr>)}
            {(["subtotal", "tax", "total"] as const).map(name => <tr key={name}><th scope="row">{name}</th>
              <td>{result.summary[name].stated}</td><td>{result.summary[name].calculated}</td><td>{result.summary[name].difference}</td></tr>)}
          </tbody></table></QuotationTable>
        <p>The private JSON export includes entered descriptions and amounts.
          Export checks source access and version again; it stores no server-side quotation receipt.</p>
        <button className="btn btn-outline" disabled={busy}
          onClick={downloadEvidence}>{busy ? "Preparing quotation evidence…" : "Download private quotation evidence JSON"}</button>
        <p id={boundaryId}>Source version {result.source.version} was current at calculation.
          Entered values are not automatically verified against source text.
          No approval or purchase was created. A changed source needs a fresh review.</p>
      </section>}
      </div>
    </Modal>}
  </>;
}
