import { useEffect, useId, useRef, useState } from "react";
import { previewQuotationNumerals, type NumeralPreview } from "./quotationNumerals";
import type { QuotationDraft } from "./quotationReview";
import { QuotationTable } from "./QuotationTable";

type Feedback = { input: QuotationDraft; preview?: NumeralPreview; error?: string; notice?: string };
export function QuotationNumeralPreview({ draft, label, disabled, onApply }: {
  draft: QuotationDraft; label: string; disabled: boolean; onApply: (next: QuotationDraft) => void;
}) {
  const [feedback, setFeedback] = useState<Feedback | null>(null);
  const heading = useRef<HTMLHeadingElement>(null), boundaryId = useId();
  const current = !disabled && feedback?.input === draft ? feedback : null;
  useEffect(() => { setFeedback(null); }, [draft, disabled]);
  useEffect(() => { if (current?.preview) heading.current?.focus(); }, [current]);
  function preview() {
    try {
      const value = previewQuotationNumerals(draft);
      setFeedback(value.changes.length ? { input: draft, preview: value } :
        { input: draft, notice: "No supported numeral conversions are needed." });
    } catch (error) { setFeedback({ input: draft, error: (error as Error).message }); }
  }
  function apply() {
    if (disabled || !current?.preview || current.input !== draft) return;
    onApply(current.preview.next);
    setFeedback(null);
  }
  return <section aria-label={label + " numeral conversion"}>
    <p>Typed Arabic-Indic digits can be previewed as plain digits. This does not recognize
      or correct OCR, verify source values or change amounts by inference.</p>
    <button type="button" className="btn btn-outline" disabled={disabled}
      aria-label={label + " preview numeral conversions"} onClick={preview}>Preview typed numeral conversions</button>
    {current?.error && <p className="error" role="alert">{current.error}</p>}
    {current?.notice && <p role="status">{current.notice}</p>}
    {current?.preview && <>
      <h4 ref={heading} tabIndex={-1} className="quotation-result-heading" aria-describedby={boundaryId}>
        {label} numeral conversion preview
      </h4>
      <QuotationTable label={label + " numeral conversion preview"}>
        <table><thead><tr><th scope="col">Field</th><th scope="col">Typed</th><th scope="col">Converted</th></tr></thead>
          <tbody>{current.preview.changes.map(change => <tr key={change.field}>
            <th scope="row">{change.field}</th><td><bdi dir="ltr">{change.typed}</bdi></td>
            <td><bdi dir="ltr">{change.converted}</bdi></td></tr>)}</tbody></table>
      </QuotationTable>
      <p id={boundaryId}>Review every conversion against the source. Applying clears the result
        and review confirmation. Existing quantity, precision and amount limits still apply.</p>
      <button type="button" className="btn btn-outline" disabled={disabled}
        aria-label={label + " apply numeral conversions"} onClick={apply}>Apply reviewed conversions</button>
    </>}
  </section>;
}
