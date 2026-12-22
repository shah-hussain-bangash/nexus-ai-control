import { canonicalEvidence } from "./supplierEvidence.ts";
import { quotationReviewFields } from "./quotationEvidence.ts";
import { checkedComparison, type ComparisonRequest } from "./quotationComparison.ts";
import type { SourcePin } from "./quotationReview.ts";
import type { SessionContext } from "./sessionContext";
export type ComparisonEvidence = {
  payload: {
    format: string; format_version: number; exported_at_utc: string; source_release: string;
    scope: { workspace_id: string; account_id: string; environment: string };
    comparison_input: ComparisonRequest; comparison: Record<string, unknown>;
    all_development_complete: false; customer_acceptance: false; production_ready: false; boundary: string;
  };
  integrity: { algorithm: string; canonicalization: string; digest: string; authenticated_signature: false };
};
function object(value: unknown): Record<string, unknown> {
  if (!value || typeof value !== "object" || Array.isArray(value)) throw new Error("Comparison evidence has an invalid shape.");
  return value as Record<string, unknown>;
}
function fields(value: Record<string, unknown>, names: string[]) {
  const keys = Object.keys(value);
  if (keys.length !== names.length || keys.some(name => !names.includes(name)))
    throw new Error("Comparison evidence contains unexpected or missing fields.");
}
export async function verifyComparisonEvidence(value: unknown, sources: [SourcePin, SourcePin],
  request: ComparisonRequest, context: SessionContext | null): Promise<ComparisonEvidence> {
  const data=object(value);fields(data,["payload","integrity"]);
  const p=object(data.payload), i=object(data.integrity), scope=object(p.scope);
  fields(p,["format","format_version","exported_at_utc","source_release","scope","comparison_input",
    "comparison","all_development_complete","customer_acceptance","production_ready","boundary"]);
  fields(i,["algorithm","canonicalization","digest","authenticated_signature"]);
  fields(scope,["workspace_id","account_id","environment"]);
  if (!context || p.format !== "nexus-quotation-comparison-evidence" || p.format_version !== 1 ||
      scope.workspace_id !== context.workspace_id || scope.account_id !== context.user_id ||
      scope.environment !== context.environment || sources.some(s => s.env !== context.environment) ||
      p.all_development_complete !== false || p.customer_acceptance !== false || p.production_ready !== false ||
      typeof p.exported_at_utc !== "string" ||
      !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{6}Z$/.test(p.exported_at_utc) ||
      !Number.isFinite(Date.parse(p.exported_at_utc)) || typeof p.source_release !== "string" ||
      !p.source_release || p.source_release.length > 32 || typeof p.boundary !== "string" ||
      !p.boundary || p.boundary.length > 1500 ||
      canonicalEvidence(p.comparison_input) !== canonicalEvidence(request) ||
      i.algorithm !== "sha256" || i.canonicalization !== "sorted-ascii-json-v1" ||
      i.authenticated_signature !== false || typeof i.digest !== "string" ||
      i.digest.length !== 64 || !/^[a-f0-9]{64}$/.test(i.digest))
    throw new Error("Comparison evidence does not match this request, source pair or account context.");
  const c=object(p.comparison);
  fields(c,["format","scope","quotes","item_refs","comparable","reasons","currency","rows","totals",
    "lower_entered_total","values_verified_from_source","item_equivalence_verified","supplier_identity_verified",
    "approval_granted","purchase_created","provider_calls","all_development_complete","customer_acceptance","production_ready","boundary"]);
  fields(object(c.scope),["workspace_id","account_id","environment"]);
  if (typeof c.boundary !== "string" || !c.boundary || c.boundary.length > 1500 ||
      !Array.isArray(c.quotes) || c.quotes.length !== 2 || !Array.isArray(c.rows))
    throw new Error("Comparison evidence has invalid result metadata.");
  for (const item of c.quotes) {
    const quote=object(item);fields(quote,["label","review"]);
    quotationReviewFields(quote.review);
  }
  for (const item of c.rows) fields(object(item),["position","item_ref","first","second","difference"]);
  if (c.totals !== null) {
    const totals=object(c.totals);fields(totals,["subtotal","tax","total"]);
    for (const name of ["subtotal","tax","total"]) fields(object(totals[name]),["first","second","difference"]);
  }
  checkedComparison(c,sources,request,context);
  const hash=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(canonicalEvidence(p)));
  const actual=Array.from(new Uint8Array(hash), n => n.toString(16).padStart(2,"0")).join("");
  if (actual !== i.digest) throw new Error("Comparison evidence checksum failed. Prepare it again.");
  return value as ComparisonEvidence;
}
export function comparisonEvidenceFilename(sources: [SourcePin, SourcePin]) {
  return "nexus-comparison-" + sources.map(s => s.id.replace(/[^a-zA-Z0-9-]/g,"_").slice(0,40)+"-v"+s.version).join("--")+".json";
}
