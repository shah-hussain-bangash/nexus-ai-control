import { canonicalEvidence } from "./supplierEvidence.ts";
import { checkedQuotationResult, type QuotationRequest, type SourcePin } from "./quotationReview.ts";
import type { SessionContext } from "./sessionContext";
export type QuotationEvidence = {
  payload: {
    format: string; format_version: number; exported_at_utc: string; source_release: string;
    scope: { workspace_id: string; account_id: string; environment: string };
    entered_values: QuotationRequest; review: Record<string, unknown>;
    all_development_complete: false; customer_acceptance: false; production_ready: false; boundary: string;
  };
  integrity: { algorithm: string; canonicalization: string; digest: string; authenticated_signature: false };
};
function object(value: unknown): Record<string, unknown> {
  if (!value || typeof value !== "object" || Array.isArray(value)) throw new Error("Quotation evidence has an invalid shape.");
  return value as Record<string, unknown>;
}
function keys(value: Record<string, unknown>, allowed: string[]) {
  const actual = Object.keys(value);
  if (actual.length !== allowed.length || actual.some(name => !allowed.includes(name)))
    throw new Error("Quotation evidence contains unexpected or missing fields.");
}
export function quotationReviewFields(value: unknown) {
  const review = object(value);
  keys(review, ["format", "currency", "rounding", "lines", "summary", "mismatches",
    "arithmetic_consistent", "values_verified_from_source", "approval_granted",
    "purchase_created", "provider_calls", "boundary", "source"]);
  keys(object(review.source), ["document_id", "version", "content_hash", "environment"]);
  keys(object(review.summary), ["subtotal", "tax", "total"]);
  if (review.rounding !== "ROUND_HALF_UP: each line to 2 decimals; tax once on calculated subtotal" ||
      typeof review.boundary !== "string" || review.boundary.length > 1000)
    throw new Error("Quotation evidence uses an unsupported calculation policy.");
  if (!Array.isArray(review.lines)) throw new Error("Quotation evidence has invalid lines.");
  for (const line of review.lines) keys(object(line), ["position", "calculated", "stated", "difference", "matches"]);
  for (const name of ["subtotal", "tax", "total"]) keys(object(object(review.summary)[name]),
    ["calculated", "stated", "difference", "matches"]);
  return review;
}
export async function verifyQuotationEvidence(
  value: unknown, source: SourcePin, request: QuotationRequest, context: SessionContext | null,
): Promise<QuotationEvidence> {
  const data = object(value);
  keys(data, ["payload", "integrity"]);
  const p = object(data.payload), i = object(data.integrity), scope = object(p.scope);
  keys(p, ["format", "format_version", "exported_at_utc", "source_release", "scope",
    "entered_values", "review", "all_development_complete", "customer_acceptance", "production_ready", "boundary"]);
  keys(i, ["algorithm", "canonicalization", "digest", "authenticated_signature"]);
  keys(scope, ["workspace_id", "account_id", "environment"]);
  if (!context || p.format !== "nexus-quotation-review-evidence" || p.format_version !== 1 ||
      scope.workspace_id !== context.workspace_id || scope.account_id !== context.user_id ||
      scope.environment !== context.environment || source.env !== context.environment ||
      p.all_development_complete !== false || p.customer_acceptance !== false || p.production_ready !== false ||
      typeof p.exported_at_utc !== "string" ||
      !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{6}Z$/.test(p.exported_at_utc) ||
      !Number.isFinite(Date.parse(p.exported_at_utc)) ||
      typeof p.source_release !== "string" || !p.source_release || p.source_release.length > 32 ||
      typeof p.boundary !== "string" || !p.boundary || p.boundary.length > 1500 ||
      canonicalEvidence(p.entered_values) !== canonicalEvidence(request) ||
      i.algorithm !== "sha256" || i.canonicalization !== "sorted-ascii-json-v1" ||
      i.authenticated_signature !== false || typeof i.digest !== "string" ||
      i.digest.length !== 64 || !/^[a-f0-9]{64}$/.test(i.digest))
    throw new Error("Quotation evidence does not match this source, entered values or account context.");
  const review = quotationReviewFields(p.review);
  checkedQuotationResult(review, source, request);
  const hash = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(canonicalEvidence(p)));
  const actual = Array.from(new Uint8Array(hash), n => n.toString(16).padStart(2, "0")).join("");
  if (actual !== i.digest) throw new Error("Quotation evidence checksum failed. Prepare it again.");
  return value as QuotationEvidence;
}
export function quotationEvidenceFilename(source: SourcePin) {
  return "nexus-quotation-evidence-" + source.id.replace(/[^a-zA-Z0-9-]/g, "_").slice(0,80) + "-v" + source.version + ".json";
}
