import { purchaseArguments } from "./liveRequests.ts";

type Row = Record<string, any>;
export type ReferenceSource = {
  system: "nawa-reference"; document_id: string; document_version: number;
  document_sha256: string; chunk: number; sha256: string;
};
export type ReferenceEvidence = {
  id: string; evidence_id: string; revision: number;
  event_type: "evidence.reviewed" | "evidence.withdrawn";
  status: "reviewed" | "withdrawn" | "expired"; expires_at: number; event_sha256: string;
  source: ReferenceSource | null; source_readable: boolean; evidence_current: boolean;
};
export type ReferenceRequest = {
  agent_id: string; tool_id: string; arguments: ReturnType<typeof purchaseArguments>;
};
export type ReferencePreview = {
  workflow: Row; preview_digest: string; proposal_evidence: Row;
};
const hash = /^[a-f0-9]{64}$/;
const opaque = /^[A-Za-z0-9_-]{1,64}$/;
const uuid = /^[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}$/;
function object(value: unknown): Row {
  if (!value || typeof value !== "object" || Array.isArray(value))
    throw Error("Reference evidence response is incomplete. Refresh before proceeding.");
  return value as Row;
}
function matches(pattern: RegExp, value: unknown): value is string {
  return typeof value === "string" && pattern.test(value);
}
function integer(value: unknown, maximum = Number.MAX_SAFE_INTEGER) {
  return Number.isSafeInteger(value) && Number(value) >= 1 && Number(value) <= maximum;
}
function source(value: unknown): ReferenceSource {
  const row = object(value);
  if (row.system !== "nawa-reference" || !matches(opaque, row.document_id) ||
      !integer(row.document_version, 2147483647) || !integer(row.chunk, 2147483647) ||
      !matches(hash, row.document_sha256) || !matches(hash, row.sha256))
    throw Error("Reference source metadata is invalid. Refresh before proceeding.");
  return row as ReferenceSource;
}
export function checkedReferenceList(value: unknown): ReferenceEvidence[] {
  const root = object(value);
  if (!Array.isArray(root.items) || root.items.length > 100)
    throw Error("Reference evidence list is invalid.");
  const seen = new Set<string>();
  return root.items.map((item: unknown) => {
    const row = object(item);
    if (!matches(hash, row.id) || !matches(uuid, row.evidence_id) || !integer(row.revision, 20) ||
        !integer(row.expires_at) || !Number.isFinite(new Date(row.expires_at * 1000).getTime()) || !matches(hash, row.event_sha256) ||
        !["evidence.reviewed", "evidence.withdrawn"].includes(row.event_type) ||
        !["reviewed", "withdrawn", "expired"].includes(row.status) ||
        typeof row.source_readable !== "boolean" || typeof row.evidence_current !== "boolean" ||
        (row.source_readable ? row.source === null : row.source !== null) ||
        (row.event_type === "evidence.withdrawn" ? row.status !== "withdrawn" : row.status === "withdrawn") ||
        (row.evidence_current && (!row.source_readable || row.status !== "reviewed")) || seen.has(row.evidence_id))
      throw Error("Reference evidence metadata is inconsistent. Refresh before proceeding.");
    seen.add(row.evidence_id);
    return {...row, source: row.source_readable ? source(row.source) : null} as ReferenceEvidence;
  });
}
export function usableReference(value: ReferenceEvidence | null, seconds = Date.now() / 1000) {
  return !!(value && value.evidence_current && value.source_readable && value.source &&
    value.status === "reviewed" && value.event_type === "evidence.reviewed" && value.expires_at > seconds);
}
export function referenceRequest(agent: string, tool: string, supplier: string, amount: string, purpose: string): ReferenceRequest {
  if (!opaque.test(agent) || !opaque.test(tool))
    throw Error("Choose an active agent and validated purchase tool.");
  const purchaseArgs = purchaseArguments(supplier, amount, purpose);
  purchaseArgs.amount = purchaseArgs.amount.replace(/^0+(?=\d)/, "");
  return {agent_id: agent, tool_id: tool, arguments: purchaseArgs};
}
function sameArguments(left: Row, right: Row) {
  return Object.keys(right).every(key => left[key] === right[key]) &&
    Object.keys(left).length === Object.keys(right).length;
}
export function checkedReferencePreview(value: unknown, evidence: ReferenceEvidence, request: ReferenceRequest): ReferencePreview {
  const root = object(value), workflow = object(root.workflow), binding = object(root.proposal_evidence);
  const steps = workflow.steps;
  const ref = object(binding.handoff);
  const pin = Array.isArray(binding.sources) && binding.sources.length === 1 ? object(binding.sources[0]) : {};
  const expected = evidence.source;
  if (!usableReference(evidence) || !matches(hash, root.preview_digest) || !expected ||
      binding.version !== 2 || ref.evidence_id !== evidence.evidence_id || ref.revision !== evidence.revision ||
      ref.event_sha256 !== evidence.event_sha256 ||
      !["document_id", "document_version", "document_sha256", "chunk", "sha256"].every(key => pin[key] === (expected as Row)[key]) ||
      workflow.agent_id !== request.agent_id || !Array.isArray(steps) || steps.length !== 4 ||
      steps.map(step => step?.kind).join(",") !== "checkpoint,approval,governed_action,output" ||
      steps[2].tool_id !== request.tool_id || steps[2].request?.action !== "purchase:create" ||
      steps[2].request?.resource !== "purchase_requests" || steps[2].request?.simulation !== "normal" ||
      steps[2].request?.schema_version !== "1" || steps[2].request?.tool_version !== "1.0" ||
      !sameArguments(object(steps[2].request?.arguments), request.arguments))
    throw Error("The reference preview does not match the selected evidence and request. Preview again.");
  return root as ReferencePreview;
}
export function referenceQueueBody(preview: ReferencePreview, request: ReferenceRequest, reviewed: boolean, note: string) {
  if (reviewed !== true || note.trim().length < 5 || note.length > 500 || /[\u0000-\u001f\u007f]/.test(note))
    throw Error("Review the exact reference request and add a visible one-line note.");
  return {...request, preview_digest: preview.preview_digest, reviewed: true, note: note.trim()};
}
export function referenceNeedsFreshReview(error: unknown) {
  const row = error as {status?: unknown; code?: unknown} | null;
  return !!row && row.status === 409 && ["REFERENCE_EVIDENCE_CHANGED", "REFERENCE_TOOL_UNAVAILABLE",
    "REFERENCE_INTENT_CANCELLED"].includes(String(row.code));
}
export function checkedReferenceRun(value: unknown, expectedReview?: string) {
  const run = object(value);
  const states = ["queued", "processing", "waiting_action", "waiting_review", "paused", "cancelling",
    "outcome_unknown", "succeeded", "cancelled", "failed", "rejected", "expired"];
  if (typeof run.id !== "string" || !opaque.test(run.id) || !states.includes(run.status) ||
      !run.definition?.handoff_source?.reference || run.definition?.proposal_evidence?.version !== 2 ||
      (expectedReview !== undefined && run.definition.handoff_source.review_digest !== expectedReview))
    throw Error("The reference request outcome is incomplete. Recover the original run before proceeding.");
  return run as Row & {id: string; status: string};
}

export function checkedReferenceCancellation(value: unknown) {
  const root = object(value);
  if (root.run === null) {
    if (!matches(hash, root.id) || root.status !== "cancelled")
      throw Error("The cancellation receipt is incomplete. Keep the original recovery key.");
    return root as Row & {id: string; status: string};
  }
  const run = checkedReferenceRun(root.run);
  if (root.id !== run.id || root.status !== run.status)
    throw Error("The recovered operation receipt is inconsistent.");
  return {...root, id: run.id, status: run.status, run};
}
