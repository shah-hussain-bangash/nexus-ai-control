import { test } from "node:test";
import assert from "node:assert/strict";
import { quotationRequest, checkedQuotationResult, type QuotationDraft } from "../src/quotationReview.ts";
const source = { id: "source-quotation", version: 1, content_hash: "a".repeat(64), env: "staging" };
function draft(): QuotationDraft {
  return { currency: "AED", lines: [{ description: "مضخة pump", quantity: "2", unit_price: "10", stated_total: "20" }],
    stated_subtotal: "20", tax_percent: "5", stated_tax: "1", stated_total: "21", compared_with_source: true };
}
function response() {
  const row = (value: string) => ({ calculated: value, stated: value, difference: "0.00", matches: true });
  return { format: "nexus-quotation-arithmetic-v1", currency: "AED",
    source: { document_id: source.id, version: 1, content_hash: source.content_hash, environment: "staging" },
    lines: [{ ...row("20.00"), position: 1 }], summary: { subtotal: row("20.00"), tax: row("1.00"), total: row("21.00") },
    mismatches: [] as string[], arithmetic_consistent: true, values_verified_from_source: false,
    approval_granted: false, purchase_created: false, provider_calls: 0 };
}
test("a reviewed request pins source identity and copies typed string values", () => {
  const input = draft(), request = quotationRequest(source, input);
  assert.equal(request.expected_content_hash, source.content_hash);
  assert.equal(request.expected_version, 1);
  assert.equal(request.lines[0].quantity, "2");
  input.lines[0].stated_total = "999";
  assert.equal(request.lines[0].stated_total, "20");
});
test("unreviewed or absent sources cannot form quotation requests", () => {
  assert.throws(() => quotationRequest(source, { ...draft(), compared_with_source: false }));
  for (const patch of [{ version: 0 }, { version: 1.5 }, { content_hash: "bad" }, { env: "" }, { id: "" }])
    assert.throws(() => quotationRequest({ ...source, ...patch }, draft()));
});
test("unsupported numeric spellings, bounds and row counts are refused", () => {
  for (const value of ["NaN", "Infinity", "-1", "+1", "01", "1e3", "1,000", "١", "1\n", "1.001", "1000000000"])
    assert.throws(() => quotationRequest(source, { ...draft(), stated_total: value }));
  for (const value of ["0", "0.000", "1.0001", "1000000"]) {
    const input = draft(); input.lines[0].quantity = value;
    assert.throws(() => quotationRequest(source, input));
  }
  assert.throws(() => quotationRequest(source, { ...draft(), tax_percent: "100.001" }));
  assert.throws(() => quotationRequest(source, { ...draft(), lines: [] }));
  assert.throws(() => quotationRequest(source, { ...draft(), lines: Array(26).fill(draft().lines[0]) }));
});
test("a matching stateless response can be displayed without granting execution", () => {
  const result = checkedQuotationResult(response(), source, quotationRequest(source, draft()));
  assert.equal(result.arithmetic_consistent, true);
  assert.equal(result.summary.total.calculated, "21.00");
  assert.deepEqual(result.mismatches, []);
  assert.equal("approval_granted" in result, false);
});
test("changed source, environment, currency or asserted authority invalidates a result", () => {
  for (const patch of [{ currency: "USD" }, { approval_granted: true }, { purchase_created: true },
    { values_verified_from_source: true }, { provider_calls: 1 }, { format: "different" }])
    assert.throws(() => checkedQuotationResult({ ...response(), ...patch }, source, quotationRequest(source, draft())));
  for (const patch of [{ version: 2 }, { content_hash: "b".repeat(64) }, { environment: "production" }, { document_id: "other" }])
    assert.throws(() => checkedQuotationResult({ ...response(), source: { ...response().source, ...patch } },
      source, quotationRequest(source, draft())));
  assert.throws(() => checkedQuotationResult(response(), { ...source, version: 2 }, quotationRequest(source, draft())));
});
test("returned stated values must match the exact typed request", () => {
  const input = response(); input.lines[0].stated = "21.00";
  assert.throws(() => checkedQuotationResult(input, source, quotationRequest(source, draft())));
  const total = response(); total.summary.total.stated = "22.00";
  assert.throws(() => checkedQuotationResult(total, source, quotationRequest(source, draft())));
});
test("line order, finite string amounts and mismatch status must agree", () => {
  for (const patch of [{ position: 2 }, { calculated: "NaN" }, { difference: "-0.00" }, { matches: false }]) {
    const input = response(); Object.assign(input.lines[0], patch);
    assert.throws(() => checkedQuotationResult(input, source, quotationRequest(source, draft())));
  }
  assert.throws(() => checkedQuotationResult({ ...response(), lines: [] }, source, quotationRequest(source, draft())));
  assert.throws(() => checkedQuotationResult({ ...response(), arithmetic_consistent: false }, source, quotationRequest(source, draft())));
  assert.throws(() => checkedQuotationResult({ ...response(), mismatches: ["total"] }, source, quotationRequest(source, draft())));
});
test("an honestly reported difference is displayed as a failed arithmetic comparison", () => {
  const input = response();
  input.summary.total = { calculated: "22.00", stated: "21.00", difference: "-1.00", matches: false };
  input.mismatches = ["total"]; input.arithmetic_consistent = false;
  assert.equal(checkedQuotationResult(input, source, quotationRequest(source, draft())).arithmetic_consistent, false);
});
