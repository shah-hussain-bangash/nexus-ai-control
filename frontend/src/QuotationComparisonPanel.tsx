import { useEffect, useId, useRef, useState } from "react";
import { api } from "./api";
import { Modal } from "./RuntimeDialog";
import { QuotationTable } from "./QuotationTable";
import { QuotationNumeralPreview } from "./QuotationNumeralPreview";
import { verifyComparisonEvidence, comparisonEvidenceFilename } from "./comparisonEvidence";
import { sessionContext } from "./sessionContext";
import { comparisonRequest, checkedComparison, type ComparisonResult } from "./quotationComparison";
import type { SourcePin, QuotationDraft, QuotationLine } from "./quotationReview";
type Source = SourcePin & { content: string };
type Option = { id: string; title: string };
type SourcePage = { items: { id: string; title: string; env: string }[]; next_offset: number | null };
const blankLine = (): QuotationLine => ({ description: "", quantity: "", unit_price: "", stated_total: "" });
const blank = (): QuotationDraft => ({ currency: "AED", lines: [blankLine()], stated_subtotal: "",
  tax_percent: "", stated_tax: "", stated_total: "", compared_with_source: false });
const sides = ["First quotation", "Second quotation"] as const;
function sourceValue(value: any, id: string, environment: string): Source {
  if (value?.id !== id || value.env !== environment || !Number.isSafeInteger(value.version) ||
      value.version < 1 || typeof value.content_hash !== "string" || !/^[a-f0-9]{64}$/.test(value.content_hash) ||
      typeof value.content !== "string" || value.content.length > 32768)
    throw new Error("Source details are unavailable. Refresh the source list.");
  return { id: value.id, env: value.env, version: value.version, content_hash: value.content_hash, content: value.content };
}
function reasonText(value: string) {
  if (value.startsWith("quantity:")) return "Mapped item " + value.split(":")[1] + " has different quantities.";
  if (value === "arithmetic:first") return "The first quotation contains arithmetic differences.";
  if (value === "arithmetic:second") return "The second quotation contains arithmetic differences.";
  return ({ currency_mismatch: "Currencies differ.", line_count_mismatch: "The mapped basket and quotation line counts differ.",
    tax_rate_mismatch: "Entered tax rates differ." } as Record<string, string>)[value] || value;
}
export function QuotationComparison({ initial }: { initial: Source }) {
  const [open, setOpen] = useState(false), [busy, setBusy] = useState(false), [error, setError] = useState("");
  const [options, setOptions] = useState<Option[]>([]), [sources, setSources] = useState<[Source | null, Source | null]>([null, null]);
  const [drafts, setDrafts] = useState<[QuotationDraft, QuotationDraft]>([blank(), blank()]);
  const [labels, setLabels] = useState<[string, string]>(["First quotation", "Second quotation"]);
  const [refs, setRefs] = useState([""]), [confirmed, setConfirmed] = useState(false);
  const [result, setResult] = useState<ComparisonResult | null>(null);
  const [exportNotice, setExportNotice] = useState("");
  const sequence = useRef(0), active = useRef(true);
  const resultHeading = useRef<HTMLHeadingElement>(null), boundaryId = useId();
  useEffect(() => {
    if (open && result) resultHeading.current?.focus();
  }, [open, result]);
  useEffect(() => { active.current = true; return () => { active.current = false; sequence.current++; }; }, []);
  useEffect(() => sessionContext.subscribe(() => {
    sequence.current++; setBusy(false); setResult(null); setConfirmed(false); setSources([null, null]); setOptions([]); setExportNotice("");
    setError("Workspace context changed. Reopen the comparison and read both sources again.");
  }), []);
  function invalidate() { sequence.current++; setResult(null); setConfirmed(false); setError(""); setExportNotice(""); }
  function close() { invalidate(); setOpen(false); setBusy(false); }
  async function begin() {
    invalidate(); setOpen(true); setBusy(true); setSources([null, null]); setOptions([]);
    setDrafts([blank(), blank()]); setLabels(["First quotation", "Second quotation"]); setRefs([""]);
    const token = ++sequence.current, snapshot = sessionContext.capture();
    try {
      if (!snapshot.context) throw new Error("Sign in and refresh the workspace context.");
      const choices: Option[] = [];
      let offset: number | null = 0;
      for (let page = 0; page < 4 && offset !== null; page++) {
        if (!active.current || sequence.current !== token || !sessionContext.current(snapshot)) return;
        const data: SourcePage = await api<SourcePage>("/v1/documents?limit=50&offset=" + offset);
        if (!Array.isArray(data.items) || data.items.length > 50 ||
            (data.next_offset !== null && (!Number.isSafeInteger(data.next_offset) || data.next_offset <= offset)))
          throw new Error("The source list could not be verified.");
        for (const row of data.items) {
          if (typeof row.id !== "string" || !row.id || typeof row.title !== "string" ||
              row.env !== snapshot.context.environment || choices.some(c => c.id === row.id))
            throw new Error("The source list could not be verified.");
          choices.push({ id: row.id, title: row.title });
        }
        offset = data.next_offset;
      }
      if (offset !== null) throw new Error("This comparison supports a bounded list of 200 sources.");
      if (!active.current || sequence.current !== token || !sessionContext.current(snapshot)) return;
      const first = sourceValue(await api("/v1/documents/" + encodeURIComponent(initial.id)), initial.id, snapshot.context.environment);
      if (active.current && sequence.current === token && sessionContext.current(snapshot)) {
        setOptions(choices); setSources([first, null]);
      }
    } catch (e) { if (active.current && sequence.current === token) setError((e as Error).message); }
    finally { if (active.current && sequence.current === token) setBusy(false); }
  }
  async function select(index: number, id: string) {
    invalidate(); setBusy(true);
    setSources(previous => index === 0 ? [null, previous[1]] : [previous[0], null]);
    setDrafts(previous => { const copy: [QuotationDraft, QuotationDraft] = [...previous]; copy[index] = { ...blank(), lines: refs.map(blankLine) }; return copy; });
    const token = ++sequence.current, snapshot = sessionContext.capture();
    try {
      if (!id) return;
      if (!snapshot.context) throw new Error("Refresh your workspace context.");
      const source = sourceValue(await api("/v1/documents/" + encodeURIComponent(id)), id, snapshot.context.environment);
      if (active.current && sequence.current === token && sessionContext.current(snapshot))
        setSources(previous => index === 0 ? [source, previous[1]] : [previous[0], source]);
    } catch (e) { if (active.current && sequence.current === token) setError((e as Error).message); }
    finally { if (active.current && sequence.current === token) setBusy(false); }
  }
  function edit(index: number, next: QuotationDraft) {
    invalidate(); setDrafts(previous => { const copy: [QuotationDraft, QuotationDraft] = [...previous]; copy[index] = next; return copy; });
  }
  function changeLine(index: number, row: number, key: keyof QuotationLine, value: string) {
    edit(index, { ...drafts[index], lines: drafts[index].lines.map((line, pos) => pos === row ? { ...line, [key]: value } : line) });
  }
  function add() {
    invalidate(); setRefs(previous => [...previous, ""]);
    setDrafts(previous => previous.map(value => ({ ...value, lines: [...value.lines, blankLine()] })) as [QuotationDraft, QuotationDraft]);
  }
  function remove(row: number) {
    invalidate(); setRefs(previous => previous.filter((_, index) => index !== row));
    setDrafts(previous => previous.map(value => ({ ...value, lines: value.lines.filter((_, index) => index !== row) })) as [QuotationDraft, QuotationDraft]);
  }
  async function compare(event: React.FormEvent) {
    event.preventDefault(); setError(""); setResult(null); setExportNotice("");
    const token = ++sequence.current, snapshot = sessionContext.capture();
    try {
      if (!sources[0] || !sources[1]) throw new Error("Read two different quotation sources first.");
      const selected: [Source, Source] = [sources[0], sources[1]];
      const request = comparisonRequest(selected, drafts, labels, refs, confirmed);
      setBusy(true);
      const response = await api("/v1/quotation-comparisons", "POST", request);
      if (active.current && sequence.current === token && sessionContext.current(snapshot))
        setResult(checkedComparison(response, selected, request, snapshot.context));
    } catch (e) { if (active.current && sequence.current === token) { setError((e as Error).message); setConfirmed(false); } }
    finally { if (active.current && sequence.current === token) setBusy(false); }
  }
  async function downloadEvidence() {
    if (!result || busy || !sources[0] || !sources[1]) return;
    const selected: [Source,Source]=[sources[0],sources[1]];
    const token=++sequence.current, snapshot=sessionContext.capture();
    setError("");setExportNotice("");setBusy(true);
    try {
      const request=comparisonRequest(selected,drafts,labels,refs,confirmed);
      const value=await api("/v1/quotation-comparisons/evidence","POST",request);
      const report=await verifyComparisonEvidence(value,selected,request,snapshot.context);
      if (!active.current || sequence.current !== token || !sessionContext.current(snapshot)) return;
      const url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{ type:"application/json" }));
      const link=document.createElement("a");
      link.href=url;link.download=comparisonEvidenceFilename(selected);
      try { link.click(); } finally { setTimeout(() => URL.revokeObjectURL(url),1000); }
      setExportNotice("Downloaded a private unsigned comparison snapshot. It grants no approval or current access.");
    } catch (e) {
      if (active.current && sequence.current === token && sessionContext.current(snapshot)) {
        setError((e as Error).message);setResult(null);setConfirmed(false);
      }
    } finally { if (active.current && sequence.current === token) setBusy(false); }
  }
  return <>
    <button className="btn btn-outline" onClick={begin}>Compare two quotations</button>
    {open && <Modal title="Compare two quotation sources" onClose={close}>
      <div className="quotation-review-content">
      <p>Map the same ordered basket from two sources. Enter values you compared with the originals.
        Price arithmetic does not verify item equivalence, supplier identity, terms or tax treatment, and creates no approval or purchase.</p>
      <form onSubmit={compare}>
        {sides.map((side, index) => <fieldset key={side} disabled={busy}>
          <legend>{side}</legend>
          <label>{side} source<select aria-label={side + " source"} value={sources[index]?.id || ""}
            onChange={e => select(index, e.target.value)}>
            <option value="">Select an indexed source</option>
            {options.map(option => <option key={option.id} value={option.id} disabled={sources[1-index]?.id === option.id}>{option.title}</option>)}
          </select></label>
          <button type="button" className="btn btn-outline" disabled={busy || !sources[index]}
            onClick={() => select(index,sources[index]!.id)}>Reread {side.toLowerCase()} source</button>
          <label>{side} label<input aria-label={side + " label"} required maxLength={80} value={labels[index]}
            onChange={e => { invalidate(); setLabels(previous => index === 0 ? [e.target.value, previous[1]] : [previous[0], e.target.value]); }} /></label>
          {sources[index] && <details><summary>Read {side.toLowerCase()} source text · version {sources[index]!.version}</summary>
            <pre className="live-document">{sources[index]!.content}</pre></details>}
        </fieldset>)}
        {refs.map((reference, row) => <fieldset key={row} disabled={busy}>
          <legend>Mapped basket item {row+1}</legend>
          <label>Item reference<input aria-label={"Item " + (row+1) + " reference"} required maxLength={64} value={reference}
            onChange={e => { invalidate(); setRefs(previous => previous.map((value,i) => i === row ? e.target.value : value)); }} /></label>
          {sides.map((side,index) => <fieldset key={side} disabled={!sources[index]}>
            <legend>{side} · item {row+1}</legend>
            {(["description","quantity","unit_price","stated_total"] as const).map(key => {
              const names = { description:"description", quantity:"quantity", unit_price:"unit price", stated_total:"stated line total" };
              return <label key={key}>{names[key]}<input required
                aria-label={side + " item " + (row+1) + " " + names[key]} maxLength={key === "description" ? 120 : 16}
                inputMode={key === "description" ? "text" : "decimal"} value={drafts[index].lines[row][key]}
                onChange={e => changeLine(index,row,key,e.target.value)} /></label>;
            })}
          </fieldset>)}
          <button type="button" className="btn btn-outline" disabled={refs.length === 1} onClick={() => remove(row)}>Remove basket item {row+1}</button>
        </fieldset>)}
        <button type="button" className="btn btn-outline" disabled={busy || refs.length >= 25} onClick={add}>Add basket item</button>
        {sides.map((side,index) => <fieldset key={side} disabled={busy || !sources[index]}>
          <legend>{side} totals</legend>
          <label>Currency<select aria-label={side+" currency"} value={drafts[index].currency}
            onChange={e => edit(index,{ ...drafts[index], currency:e.target.value as QuotationDraft["currency"] })}>
            <option>AED</option><option>USD</option><option>EUR</option></select></label>
          {(["stated_subtotal","tax_percent","stated_tax","stated_total"] as const).map(key => {
            const names = { stated_subtotal:"stated subtotal", tax_percent:"entered tax percent", stated_tax:"stated tax", stated_total:"stated grand total" };
            return <label key={key}>{names[key]}<input aria-label={side+" "+names[key]} required inputMode="decimal" value={drafts[index][key]}
              onChange={e => edit(index,{ ...drafts[index], [key]:e.target.value })} /></label>;
          })}
        </fieldset>)}
        {sides.map((side,index) => <QuotationNumeralPreview key={side} label={side} draft={drafts[index]}
          disabled={busy || !sources[index]} onApply={next => edit(index,next)} />)}
        <p>Use one to 25 mapped items, the same currency, quantities and one entered tax rate.
          Discounts, extra charges, mixed rates and currency conversion are outside this comparison.
          Each quotation uses the existing two-decimal half-up calculation policy.</p>
        <label><input type="checkbox" disabled={busy} checked={confirmed}
          onChange={e => { sequence.current++; setResult(null); setError(""); setExportNotice(""); setConfirmed(e.target.checked); }} />
          I compared both sources and mapped equivalent items, quantities and tax assumptions.</label>
        <button className="btn btn-primary" disabled={busy || !sources[0] || !sources[1] || !confirmed}>
          {busy ? "Reading or comparing…" : "Compare entered quotations"}</button>
      </form>
      {error && <p className="error" role="alert">{error}</p>}
      {exportNotice && <p role="status">{exportNotice}</p>}
      {result && <section aria-label="Quotation comparison result">
        <h3 ref={resultHeading} tabIndex={-1} className="quotation-result-heading" aria-describedby={boundaryId}>{result.comparable ? "Price comparison ready" : "Quotations need scope or arithmetic review"}</h3>
        {result.reasons.length > 0 && <ul>{result.reasons.map(reason => <li key={reason}>{reasonText(reason)}</li>)}</ul>}
        {!result.comparable && result.quotes.map((quote,index) => <details key={index}>
          <summary>{quote.label} arithmetic · {quote.review.currency}</summary>
          <QuotationTable label={quote.label + " arithmetic amounts"}><table><thead><tr><th scope="col">Amount</th><th scope="col">Stated</th><th scope="col">Calculated</th><th scope="col">Difference</th></tr></thead>
            <tbody>{quote.review.lines.map(row => <tr key={row.position}><th scope="row">Line {row.position}</th>
              <td>{row.stated}</td><td>{row.calculated}</td><td>{row.difference}</td></tr>)}
              {(["subtotal","tax","total"] as const).map(name => <tr key={name}><th scope="row">{name}</th>
                <td>{quote.review.summary[name].stated}</td><td>{quote.review.summary[name].calculated}</td><td>{quote.review.summary[name].difference}</td></tr>)}
            </tbody></table></QuotationTable>
        </details>)}
        {result.comparable && result.totals && <>
          <p>Differences are second quotation minus first, in {result.currency}.</p>
          <QuotationTable label="Quotation comparison amounts"><table><thead><tr><th scope="col">Mapped item</th><th scope="col">{result.quotes[0].label}</th><th scope="col">{result.quotes[1].label}</th><th scope="col">Difference</th></tr></thead>
            <tbody>{result.rows.map(row => <tr key={row.position}><th scope="row">{row.item_ref}</th><td>{row.first}</td><td>{row.second}</td><td>{row.difference}</td></tr>)}
              {(["subtotal","tax","total"] as const).map(name => <tr key={name}><th scope="row">{name}</th>
                <td>{result.totals![name].first}</td><td>{result.totals![name].second}</td><td>{result.totals![name].difference}</td></tr>)}</tbody></table></QuotationTable>
          <p>{result.lower_entered_total === "equal" ? "Entered totals are equal." :
            "Lower entered total: " + result.quotes[result.lower_entered_total === "first" ? 0 : 1].label + "."}</p>
        </>}
        <p>The private export includes both quotations' entered labels, descriptions and amounts.
          Export checks the source pair and access again. No comparison is stored on the server.</p>
        <button type="button" className="btn btn-outline" disabled={busy}
          onClick={downloadEvidence}>{busy ? "Preparing comparison evidence…" : "Download private comparison evidence JSON"}</button>
        <p id={boundaryId}>This is a point-in-time price comparison. Item equivalence, supplier identity and source values remain unverified.
          No recommendation, approval or purchase was created.</p>
      </section>}
      </div>
    </Modal>}
  </>;
}
