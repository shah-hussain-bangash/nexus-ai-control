import { test } from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { canonicalEvidence } from "../src/supplierEvidence.ts";
import { quotationRequest, type QuotationDraft } from "../src/quotationReview.ts";
import { verifyQuotationEvidence, quotationEvidenceFilename } from "../src/quotationEvidence.ts";
const source = { id: "source-quotation", version: 1, content_hash: "a".repeat(64), env: "staging" };
const context = { workspace_id: "workspace", user_id: "reviewer", environment: "staging", revision: 1, binding_id: "binding" };
function draft(): QuotationDraft {
  return { currency: "AED", lines: [{ description: "مضخة 🛠 sensor", quantity: "2", unit_price: "10", stated_total: "20" }],
    stated_subtotal: "20", tax_percent: "5", stated_tax: "1", stated_total: "21", compared_with_source: true };
}
function payload() {
  const row = (value: string) => ({ calculated: value, stated: value, difference: "0.00", matches: true });
  return { format: "nexus-quotation-review-evidence", format_version: 1,
    exported_at_utc: "2026-12-22T01:02:03.123456Z", source_release: "0.16.2",
    scope: { workspace_id: "workspace", account_id: "reviewer", environment: "staging" },
    entered_values: quotationRequest(source, draft()),
    review: { format: "nexus-quotation-arithmetic-v1", currency: "AED",
      rounding: "ROUND_HALF_UP: each line to 2 decimals; tax once on calculated subtotal",
      source: { document_id: source.id, version: 1, content_hash: source.content_hash, environment: "staging" },
      lines: [{ ...row("20.00"), position: 1 }],
      summary: { subtotal: row("20.00"), tax: row("1.00"), total: row("21.00") },
      mismatches: [] as string[], arithmetic_consistent: true, values_verified_from_source: false,
      approval_granted: false, purchase_created: false, provider_calls: 0, boundary: "Arithmetic only." },
    all_development_complete: false, customer_acceptance: false, production_ready: false,
    boundary: "Private unsigned quotation snapshot." };
}
function seal(value = payload()) {
  return { payload: value, integrity: { algorithm: "sha256", canonicalization: "sorted-ascii-json-v1",
    digest: createHash("sha256").update(canonicalEvidence(value)).digest("hex"), authenticated_signature: false } };
}
const request = () => quotationRequest(source, draft());
test("a private bilingual packet verifies against the exact entered request and context", async () => {
  const report = seal();
  assert.equal(await verifyQuotationEvidence(report, source, request(), context), report);
  assert.equal(report.integrity.authenticated_signature, false);
});
test("checksum mismatch and unsupported integrity claims are refused", async () => {
  const changed = seal(); changed.payload.exported_at_utc = "2026-12-22T01:02:04.123456Z";
  await assert.rejects(verifyQuotationEvidence(changed, source, request(), context), /checksum/);
  for (const patch of [{ algorithm: "other" }, { canonicalization: "other" },
    { authenticated_signature: true }, { digest: "invalid" }]) {
    const report = seal(); Object.assign(report.integrity, patch);
    await assert.rejects(verifyQuotationEvidence(report, source, request(), context));
  }
});
test("a checksum cannot substitute for matching source and account scope", async () => {
  for (const patch of [{ workspace_id: "other" }, { account_id: "other" }, { environment: "production" }]) {
    const p = payload(); Object.assign(p.scope, patch);
    await assert.rejects(verifyQuotationEvidence(seal(p), source, request(), context));
  }
  await assert.rejects(verifyQuotationEvidence(seal(), source, request(), null));
  await assert.rejects(verifyQuotationEvidence(seal(), { ...source, version: 2 }, request(), context));
});
test("changed input descriptions or amounts cannot be downloaded as this review", async () => {
  for (const patch of [{ description: "different reviewed line" }, { quantity: "3" }, { unit_price: "11" }]) {
    const p = payload(); Object.assign(p.entered_values.lines[0], patch);
    await assert.rejects(verifyQuotationEvidence(seal(p), source, request(), context));
  }
});
test("claims of approval or acceptance and contradictory outcomes are rejected", async () => {
  for (const patch of [{ all_development_complete: true }, { customer_acceptance: true }, { production_ready: true }]) {
    const p = payload(); Object.assign(p, patch);
    await assert.rejects(verifyQuotationEvidence(seal(p), source, request(), context));
  }
  for (const patch of [{ approval_granted: true }, { purchase_created: true },
    { values_verified_from_source: true }, { provider_calls: 1 }, { arithmetic_consistent: false }]) {
    const p = payload(); Object.assign(p.review, patch);
    await assert.rejects(verifyQuotationEvidence(seal(p), source, request(), context));
  }
});
test("unexpected fields, unsupported policy and malformed export metadata are rejected", async () => {
  for (const alter of [
    (p: ReturnType<typeof payload>) => Object.assign(p, { source_text: "excluded text" }),
    (p: ReturnType<typeof payload>) => Object.assign(p.review, { raw_notes: "excluded notes" }),
    (p: ReturnType<typeof payload>) => { p.review.rounding = "other"; },
    (p: ReturnType<typeof payload>) => { p.exported_at_utc = "not a date"; },
  ]) {
    const p = payload(); alter(p);
    await assert.rejects(verifyQuotationEvidence(seal(p), source, request(), context));
  }
});
test("declared arithmetic differences stay visible in a downloadable packet", async () => {
  const p = payload();
  p.review.summary.total = { calculated: "22.00", stated: "21.00", difference: "-1.00", matches: false };
  p.review.mismatches = ["total"]; p.review.arithmetic_consistent = false;
  const report = await verifyQuotationEvidence(seal(p), source, request(), context);
  assert.equal(report.payload.review.arithmetic_consistent, false);
});
test("descriptions use valid single-line Unicode and filenames exclude path characters", () => {
  for (const description of ["bad\nline", "bad\tline", "bad\u007fline", "\ud800"]) {
    const input = draft(); input.lines[0].description = description;
    assert.throws(() => quotationRequest(source, input));
  }
  const name = quotationEvidenceFilename({ ...source, id: "../source:حساس/test" });
  assert.match(name, /^nexus-quotation-evidence-[a-zA-Z0-9_-]+-v1\.json$/);
  assert.equal(name.includes("/"), false);
});
