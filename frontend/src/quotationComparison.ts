import { quotationRequest, checkedQuotationResult, type SourcePin, type QuotationDraft, type QuotationRequest, type QuotationResult } from "./quotationReview.ts";
import type { SessionContext } from "./sessionContext";
export type ComparisonRequest = {
  quotes: [{ document_id: string; label: string; values: QuotationRequest }, { document_id: string; label: string; values: QuotationRequest }];
  item_refs: string[]; compared_scope: true;
};
type Pair = { first: string; second: string; difference: string };
export type ComparisonResult = {
  comparable: boolean; reasons: string[]; currency: string | null;
  quotes: { label: string; review: QuotationResult }[];
  rows: (Pair & { position: number; item_ref: string })[];
  totals: Record<"subtotal" | "tax" | "total", Pair> | null;
  lower_entered_total: "first" | "second" | "equal" | null;
};
function visible(value: string, maximum: number) {
  if (typeof value !== "string" || !value.trim() || value.trim().length > maximum ||
      /[\u0000-\u001f\u007f\uD800-\uDFFF]/u.test(value))
    throw new Error("Use visible single-line labels and unique item references.");
  return value.trim();
}
export function comparisonRequest(sources: [SourcePin, SourcePin], drafts: [QuotationDraft, QuotationDraft],
  labels: [string, string], refs: string[], confirmed: boolean): ComparisonRequest {
  if (confirmed !== true) throw new Error("Compare both sources and confirm the mapped scope first.");
  if (sources[0].id === sources[1].id || sources[0].env !== sources[1].env)
    throw new Error("Choose two different sources in the same environment.");
  const names = labels.map(value => visible(value, 80));
  if (names[0] === names[1]) throw new Error("Use distinct quotation labels.");
  if (!Array.isArray(refs) || refs.length < 1 || refs.length > 25) throw new Error("Map between one and 25 basket items.");
  const normalized = refs.map(value => visible(value, 64));
  if (new Set(normalized).size !== normalized.length) throw new Error("Use a unique item reference per row.");
  const quotes = sources.map((source, i) => ({ document_id: source.id, label: names[i],
    values: quotationRequest(source, { ...drafts[i], compared_with_source: true }) }));
  return { quotes: [quotes[0], quotes[1]], item_refs: normalized, compared_scope: true };
}
function object(value: unknown): Record<string, unknown> {
  if (!value || typeof value !== "object" || Array.isArray(value)) throw new Error("Invalid quotation comparison.");
  return value as Record<string, unknown>;
}
function numeric(value: string) {
  const [whole, fraction = ""] = value.split(".");
  const trimmed = fraction.replace(/0+$/, "");
  return whole + (trimmed ? "." + trimmed : "");
}
function cents(value: string) {
  if (typeof value !== "string" || !/^(0|[1-9][0-9]{0,17})\.[0-9]{2}$/.test(value))
    throw new Error("Invalid comparison amount.");
  return BigInt(value.replace(".", ""));
}
function delta(first: string, second: string) {
  const value = cents(second) - cents(first), magnitude = value < 0n ? -value : value;
  return (value < 0n ? "-" : "") + (magnitude / 100n).toString() + "." + (magnitude % 100n).toString().padStart(2, "0");
}
function pair(value: unknown, first: string, second: string): Pair {
  const row = object(value);
  if (row.first !== first || row.second !== second || row.difference !== delta(first, second))
    throw new Error("Comparison differences do not match the reviewed amounts.");
  return { first, second, difference: row.difference as string };
}
export function checkedComparison(value: unknown, sources: [SourcePin, SourcePin], request: ComparisonRequest,
  context: SessionContext | null): ComparisonResult {
  const data = object(value), scope = object(data.scope);
  if (!context || data.format !== "nexus-quotation-comparison-v1" ||
      scope.workspace_id !== context.workspace_id || scope.account_id !== context.user_id ||
      scope.environment !== context.environment || sources.some(s => s.env !== context.environment) ||
      data.provider_calls !== 0 || !Array.isArray(data.quotes) || data.quotes.length !== 2 ||
      JSON.stringify(data.item_refs) !== JSON.stringify(request.item_refs))
    throw new Error("Comparison does not match this account, source selection or basket.");
  for (const flag of ["values_verified_from_source", "item_equivalence_verified", "supplier_identity_verified",
    "approval_granted", "purchase_created", "all_development_complete", "customer_acceptance", "production_ready"])
    if (data[flag] !== false) throw new Error("Comparison contains an unsupported authority claim.");
  const quotes = data.quotes.map((item, i) => {
    const quote = object(item);
    if (quote.label !== request.quotes[i].label) throw new Error("Quotation labels changed.");
    return { label: request.quotes[i].label, review: checkedQuotationResult(quote.review, sources[i], request.quotes[i].values) };
  });
  const [first, second] = request.quotes.map(q => q.values);
  const reasons: string[] = [];
  quotes.forEach((q, i) => { if (!q.review.arithmetic_consistent) reasons.push("arithmetic:" + (i === 0 ? "first" : "second")); });
  const sameCurrency = first.currency === second.currency;
  if (!sameCurrency) reasons.push("currency_mismatch");
  if (first.lines.length !== second.lines.length || first.lines.length !== request.item_refs.length)
    reasons.push("line_count_mismatch");
  else first.lines.forEach((line, index) => {
    if (numeric(line.quantity) !== numeric(second.lines[index].quantity)) reasons.push("quantity:" + (index + 1));
  });
  if (numeric(first.tax_percent) !== numeric(second.tax_percent)) reasons.push("tax_rate_mismatch");
  if (JSON.stringify(data.reasons) !== JSON.stringify(reasons) || data.comparable !== (reasons.length === 0) ||
      data.currency !== (sameCurrency ? first.currency : null) || !Array.isArray(data.rows))
    throw new Error("Comparison status does not match the reviewed scope and arithmetic.");
  if (reasons.length) {
    if (data.rows.length || data.totals !== null || data.lower_entered_total !== null)
      throw new Error("An incomparable basket cannot contain ranked price differences.");
    return { comparable: false, reasons, currency: sameCurrency ? first.currency : null, quotes, rows: [], totals: null, lower_entered_total: null };
  }
  if (data.rows.length !== request.item_refs.length) throw new Error("Comparison row count changed.");
  const rows = data.rows.map((item, index) => {
    const row = object(item);
    if (row.position !== index + 1 || row.item_ref !== request.item_refs[index]) throw new Error("Comparison item mapping changed.");
    return { ...pair(row, quotes[0].review.lines[index].calculated, quotes[1].review.lines[index].calculated),
      position: index + 1, item_ref: request.item_refs[index] };
  });
  const summary = object(data.totals);
  const totals = { subtotal: pair(summary.subtotal, quotes[0].review.summary.subtotal.calculated, quotes[1].review.summary.subtotal.calculated),
    tax: pair(summary.tax, quotes[0].review.summary.tax.calculated, quotes[1].review.summary.tax.calculated),
    total: pair(summary.total, quotes[0].review.summary.total.calculated, quotes[1].review.summary.total.calculated) };
  const sign = cents(totals.total.second) - cents(totals.total.first);
  const lower = sign < 0n ? "second" : sign > 0n ? "first" : "equal";
  if (data.lower_entered_total !== lower) throw new Error("Lower entered total does not match the compared amounts.");
  return { comparable: true, reasons: [], currency: first.currency, quotes, rows, totals, lower_entered_total: lower };
}
