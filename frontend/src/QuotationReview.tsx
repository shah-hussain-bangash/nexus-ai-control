import { useEffect, useRef, useState } from "react";
import { api } from "./api";
import { Modal } from "./RuntimeDialog";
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
  const sequence = useRef(0), active = useRef(true);
  useEffect(() => { active.current = true; return () => { active.current = false; sequence.current++; }; }, []);
  function change(next: QuotationDraft, attestationOnly = false) {
    sequence.current++; setDraft(attestationOnly ? next : { ...next, compared_with_source: false }); setResult(null); setError("");
  }
  function close() {
    sequence.current++; setOpen(false); setBusy(false); setResult(null); setError("");
  }
  function line(index: number, field: keyof QuotationLine, value: string) {
    change({ ...draft, lines: draft.lines.map((row, i) => i === index ? { ...row, [field]: value } : row) });
  }
  async function check(event: React.FormEvent) {
    event.preventDefault(); setError(""); setResult(null);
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
  return <>
    <button className="btn btn-outline" onClick={() => { setOpen(true); change(emptyDraft()); }}>
      Check quotation arithmetic
    </button>
    {open && <Modal title="Review quotation arithmetic" onClose={close}>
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
      {result && <section aria-label="Quotation arithmetic result">
        <h3>{result.arithmetic_consistent ? "Arithmetic consistent" : "Differences found"}</h3>
        <p>Difference = stated minus calculated, in {result.currency}.</p>
        <table><thead><tr><th>Amount</th><th>Stated</th><th>Calculated</th><th>Difference</th></tr></thead>
          <tbody>
            {result.lines.map(row => <tr key={row.position}><th>Line {row.position}</th>
              <td>{row.stated}</td><td>{row.calculated}</td><td>{row.difference}</td></tr>)}
            {(["subtotal", "tax", "total"] as const).map(name => <tr key={name}><th>{name}</th>
              <td>{result.summary[name].stated}</td><td>{result.summary[name].calculated}</td><td>{result.summary[name].difference}</td></tr>)}
          </tbody></table>
        <p>Source version {result.source.version} was current at calculation.
          Entered values are not automatically verified against source text.
          No approval or purchase was created. A changed source needs a fresh review.</p>
      </section>}
    </Modal>}
  </>;
}
