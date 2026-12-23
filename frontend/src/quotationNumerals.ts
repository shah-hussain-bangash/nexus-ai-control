import type { QuotationDraft } from "./quotationReview.ts";

export type NumeralChange = { field: string; typed: string; converted: string };
export type NumeralPreview = { changes: NumeralChange[]; next: QuotationDraft };
const plain = /^[0-9\u0660-\u0669\u06f0-\u06f9]+(?:[.\u066b][0-9\u0660-\u0669\u06f0-\u06f9]+)?$/u;

function convert(value: string, field: string) {
  if (typeof value !== "string" || value.length > 32 ||
      (value !== "" && value.match(plain)?.[0] !== value) ||
      [/[0-9]/.test(value), /[\u0660-\u0669]/u.test(value), /[\u06f0-\u06f9]/u.test(value)].filter(Boolean).length > 1)
    throw new Error(field + " needs manual editing. Use one digit family and an optional decimal separator; grouping, spaces, signs and symbols are unsupported.");
  return Array.from(value, char => {
    const code = char.codePointAt(0)!;
    if (code >= 0x0660 && code <= 0x0669) return String(code - 0x0660);
    if (code >= 0x06f0 && code <= 0x06f9) return String(code - 0x06f0);
    return code === 0x066b ? "." : char;
  }).join("");
}

export function previewQuotationNumerals(draft: QuotationDraft): NumeralPreview {
  if (!Array.isArray(draft.lines) || draft.lines.length < 1 || draft.lines.length > 25)
    throw new Error("Enter between one and 25 quotation lines.");
  const changes: NumeralChange[] = [];
  const change = (value: string, field: string) => {
    const converted = convert(value, field);
    if (converted !== value) changes.push({ field, typed: value, converted });
    return converted;
  };
  const next = { ...draft, compared_with_source: false, lines: draft.lines.map((line, index) => ({
    ...line,
    quantity: change(line.quantity, "Line " + (index + 1) + " quantity"),
    unit_price: change(line.unit_price, "Line " + (index + 1) + " unit price"),
    stated_total: change(line.stated_total, "Line " + (index + 1) + " stated total"),
  })) };
  for (const [key, field] of [
    ["stated_subtotal", "Stated subtotal"], ["tax_percent", "Entered tax percent"],
    ["stated_tax", "Stated tax"], ["stated_total", "Stated grand total"],
  ] as const) next[key] = change(draft[key], field);
  return { changes, next };
}
