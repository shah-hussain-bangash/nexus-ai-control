export type SourcePin = { id: string; version: number; content_hash: string; env: string };
export type QuotationLine = { description: string; quantity: string; unit_price: string; stated_total: string };
export type QuotationDraft = {
  currency: "AED" | "USD" | "EUR"; lines: QuotationLine[];
  stated_subtotal: string; tax_percent: string; stated_tax: string; stated_total: string;
  compared_with_source: boolean;
};
export type QuotationRequest = Omit<QuotationDraft, "compared_with_source"> & {
  compared_with_source: true; expected_version: number; expected_content_hash: string;
};
type AmountCheck = { calculated: string; stated: string; difference: string; matches: boolean };
export type QuotationResult = {
  source: { document_id: string; version: number; content_hash: string; environment: string };
  currency: string; lines: (AmountCheck & { position: number })[];
  summary: { subtotal: AmountCheck; tax: AmountCheck; total: AmountCheck };
  mismatches: string[]; arithmetic_consistent: boolean;
};
const money = /^(0|[1-9][0-9]{0,8})(\.[0-9]{1,2})?$/;
const quantity = /^(0|[1-9][0-9]{0,5})(\.[0-9]{1,3})?$/;
const percent = /^(0|[1-9][0-9]?|100)(\.[0-9]{1,3})?$/;
function decimal(value: unknown, pattern: RegExp): value is string {
  return typeof value === "string" && value === value.trim() && !/[\r\n]/.test(value) && pattern.test(value);
}
export function quotationRequest(source: SourcePin, draft: QuotationDraft): QuotationRequest {
  if (!source.id || !Number.isSafeInteger(source.version) || source.version < 1 ||
      !/^[a-f0-9]{64}$/.test(source.content_hash) || source.content_hash.length !== 64 || !source.env)
    throw new Error("Refresh the source before checking quotation arithmetic.");
  if (!["AED", "USD", "EUR"].includes(draft.currency) || draft.compared_with_source !== true)
    throw new Error("Compare the entered values with the quotation and confirm the review.");
  if (!Array.isArray(draft.lines) || draft.lines.length < 1 || draft.lines.length > 25)
    throw new Error("Enter between one and 25 quotation lines.");
  for (const line of draft.lines) {
    if (typeof line.description !== "string" || !line.description.trim() || line.description.length > 120 || /[\u0000-\u001f\u007f\uD800-\uDFFF]/u.test(line.description) ||
        !decimal(line.quantity, quantity) || !/[1-9]/.test(line.quantity) ||
        !decimal(line.unit_price, money) || !decimal(line.stated_total, money))
      throw new Error("Use visible line descriptions and plain nonnegative decimal amounts; quantities must be positive.");
  }
  if (![draft.stated_subtotal, draft.stated_tax, draft.stated_total].every(v => decimal(v, money)) ||
      !decimal(draft.tax_percent, percent) || (/^100\./.test(draft.tax_percent) && /[1-9]/.test(draft.tax_percent.split(".")[1])))
    throw new Error("Enter plain decimal totals and a tax rate from zero through 100; no commas or currency symbols.");
  return {
    expected_version: source.version, expected_content_hash: source.content_hash,
    currency: draft.currency, lines: draft.lines.map(line => ({ ...line, description: line.description.trim() })),
    stated_subtotal: draft.stated_subtotal, tax_percent: draft.tax_percent,
    stated_tax: draft.stated_tax, stated_total: draft.stated_total, compared_with_source: true,
  };
}
function canonicalMoney(value: string) {
  const [whole, fraction = ""] = value.split(".");
  return whole + "." + fraction.padEnd(2, "0");
}
function record(value: unknown): Record<string, unknown> {
  if (!value || typeof value !== "object" || Array.isArray(value)) throw new Error("Invalid quotation result. Check again.");
  return value as Record<string, unknown>;
}
function amount(value: unknown): AmountCheck {
  const row = record(value);
  const positive = /^(0|[1-9][0-9]{0,17})\.[0-9]{2}$/;
  const signed = /^-?(0|[1-9][0-9]{0,17})\.[0-9]{2}$/;
  if (!decimal(row.calculated, positive) || !decimal(row.stated, positive) ||
      !decimal(row.difference, signed) || row.difference === "-0.00" ||
      typeof row.matches !== "boolean" || row.matches !== (row.difference === "0.00"))
    throw new Error("Invalid quotation amount result. Check again.");
  return { calculated: row.calculated, stated: row.stated, difference: row.difference, matches: row.matches };
}
export function checkedQuotationResult(value: unknown, source: SourcePin, request: QuotationRequest): QuotationResult {
  const data = record(value), pin = record(data.source);
  if (request.expected_version !== source.version || request.expected_content_hash !== source.content_hash ||
      data.format !== "nexus-quotation-arithmetic-v1" || data.currency !== request.currency ||
      pin.document_id !== source.id || pin.version !== request.expected_version ||
      pin.content_hash !== request.expected_content_hash || pin.environment !== source.env ||
      data.values_verified_from_source !== false || data.approval_granted !== false ||
      data.purchase_created !== false || data.provider_calls !== 0 ||
      !Array.isArray(data.lines) || data.lines.length !== request.lines.length)
    throw new Error("Quotation result does not match the reviewed source and request.");
  const mismatches: string[] = [];
  const lines = data.lines.map((value, index) => {
    const row = record(value);
    if (row.position !== index + 1) throw new Error("Invalid quotation line order.");
    const checked = amount(row);
    if (checked.stated !== canonicalMoney(request.lines[index].stated_total))
      throw new Error("Quotation line values do not match the entered request.");
    if (!checked.matches) mismatches.push("line:" + (index + 1));
    return { ...checked, position: index + 1 };
  });
  const totals = record(data.summary);
  const summary = { subtotal: amount(totals.subtotal), tax: amount(totals.tax), total: amount(totals.total) };
  for (const name of ["subtotal", "tax", "total"] as const) {
    if (summary[name].stated !== canonicalMoney(request[("stated_" + name) as "stated_subtotal" | "stated_tax" | "stated_total"]))
      throw new Error("Quotation totals do not match the entered request.");
    if (!summary[name].matches) mismatches.push(name);
  }
  if (JSON.stringify(data.mismatches) !== JSON.stringify(mismatches) ||
      data.arithmetic_consistent !== (mismatches.length === 0))
    throw new Error("Quotation result status does not match its stated differences.");
  return { source: { document_id: source.id, version: request.expected_version,
                     content_hash: request.expected_content_hash, environment: source.env },
           currency: request.currency, lines, summary, mismatches,
           arithmetic_consistent: mismatches.length === 0 };
}
