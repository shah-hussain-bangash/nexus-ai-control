import type { ReferenceSource } from "./referenceEvidence.ts";
type Row = Record<string, any>;
type Store = Pick<Storage, "getItem" | "setItem" | "removeItem">;
export type Publication = {
  schema_version: "reference-reviewed-evidence/1";
  event_type: "evidence.reviewed";
  evidence_id: string;
  revision: 1;
  source: ReferenceSource;
  subject_ids: string[];
  issued_at: number;
  expires_at: number;
  review_ref: string;
};
const opaque = /^[A-Za-z0-9_-]{1,64}$/,
  hash = /^[a-f0-9]{64}$/,
  uuid = /^[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}$/;
function object(value: unknown): Row {
  if (!value || typeof value !== "object" || Array.isArray(value))
    throw Error("Reference publication metadata is incomplete.");
  return value as Row;
}
function exact(value: Row, keys: string[]) {
  if (Object.keys(value).sort().join(",") !== keys.sort().join(","))
    throw Error("Reference publication metadata has unexpected fields.");
}
function matches(re: RegExp, value: unknown) {
  return typeof value === "string" && re.test(value);
}
function integer(value: unknown, max = 2147483647) {
  return (
    Number.isSafeInteger(value) && Number(value) >= 1 && Number(value) <= max
  );
}
function sourcePin(value: unknown): ReferenceSource {
  const v = object(value);
  exact(v, [
    "system",
    "document_id",
    "document_version",
    "document_sha256",
    "chunk",
    "sha256",
  ]);
  if (
    v.system !== "nawa-reference" ||
    !matches(opaque, v.document_id) ||
    !integer(v.document_version) ||
    !integer(v.chunk) ||
    !matches(hash, v.document_sha256) ||
    !matches(hash, v.sha256)
  )
    throw Error("Reference source pin is invalid.");
  return {
    system: "nawa-reference",
    document_id: v.document_id,
    document_version: v.document_version,
    document_sha256: v.document_sha256,
    chunk: v.chunk,
    sha256: v.sha256,
  };
}
export function publicationSource(
  document: Row,
  citation: unknown,
  expectedChunk = 1,
) {
  const c = object(citation);
  if (
    document.status !== "indexed" ||
    c.verified_current !== true ||
    c.chunk !== expectedChunk ||
    c.id !== document.id ||
    c.version !== document.version ||
    c.content_hash !== document.content_hash ||
    typeof c.excerpt !== "string" ||
    !c.excerpt ||
    c.excerpt.length > 32768
  )
    throw Error(
      "The passage does not match the current selected document. Inspect it again.",
    );
  return {
    source: sourcePin({
      system: "nawa-reference",
      document_id: c.id,
      document_version: c.version,
      document_sha256: c.content_hash,
      chunk: c.chunk,
      sha256: c.sha256,
    }),
    excerpt: c.excerpt as string,
  };
}
export function checkedPublication(value: unknown): Publication {
  const v = object(value);
  exact(v, [
    "schema_version",
    "event_type",
    "evidence_id",
    "revision",
    "source",
    "subject_ids",
    "issued_at",
    "expires_at",
    "review_ref",
  ]);
  if (
    v.schema_version !== "reference-reviewed-evidence/1" ||
    v.event_type !== "evidence.reviewed" ||
    v.revision !== 1 ||
    !matches(uuid, v.evidence_id) ||
    !matches(opaque, v.review_ref) ||
    !integer(v.issued_at, Number.MAX_SAFE_INTEGER) ||
    !integer(v.expires_at, Number.MAX_SAFE_INTEGER) ||
    v.issued_at >= v.expires_at ||
    v.expires_at > v.issued_at + 3600 ||
    !Array.isArray(v.subject_ids) ||
    v.subject_ids.length < 1 ||
    v.subject_ids.length > 30 ||
    v.subject_ids.some((id: unknown) => !matches(opaque, id)) ||
    new Set(v.subject_ids).size !== v.subject_ids.length
  )
    throw Error("Reference publication metadata is invalid.");
  return {
    schema_version: "reference-reviewed-evidence/1",
    event_type: "evidence.reviewed",
    evidence_id: v.evidence_id,
    revision: 1,
    source: sourcePin(v.source),
    subject_ids: [...v.subject_ids].sort(),
    issued_at: v.issued_at,
    expires_at: v.expires_at,
    review_ref: v.review_ref,
  };
}
export function publicationDraft(
  source: ReferenceSource,
  subjects: string[],
  minutes: string,
  now = Math.floor(Date.now() / 1000),
  makeId = () => crypto.randomUUID() as string,
) {
  if (!/^\d{1,2}$/.test(minutes) || Number(minutes) < 5 || Number(minutes) > 60)
    throw Error("Choose recipients and a 5–60 minute lifetime.");
  const id = makeId();
  return checkedPublication({
    schema_version: "reference-reviewed-evidence/1",
    event_type: "evidence.reviewed",
    evidence_id: id,
    revision: 1,
    source,
    subject_ids: subjects,
    issued_at: now,
    expires_at: now + Number(minutes) * 60,
    review_ref: "console-" + id,
  });
}
export function readPublication(
  storage: Store,
  scope: string,
): Publication | null {
  const raw = storage.getItem(scope);
  if (raw === null) return null;
  if (raw.length > 16384)
    throw Error(
      "Saved reference metadata is too large. Resolve the original delivery before proceeding.",
    );
  const record = object(JSON.parse(raw));
  exact(record, ["version", "scope", "event"]);
  if (record.version !== 1 || record.scope !== scope)
    throw Error("Saved reference delivery belongs to another context.");
  return checkedPublication(record.event);
}
export function savePublication(
  storage: Store,
  scope: string,
  event: Publication,
) {
  const next = checkedPublication(event),
    prior = readPublication(storage, scope);
  if (prior && JSON.stringify(prior) !== JSON.stringify(next))
    throw Error("Resolve the original reference delivery before replacing it.");
  const value = JSON.stringify({ version: 1, scope, event: next });
  if (value.length > 16384)
    throw Error("Reference metadata exceeds this tab's delivery bound.");
  storage.setItem(scope, value);
  if (storage.getItem(scope) !== value)
    throw Error(
      "The tab could not retain the original metadata for delivery recovery.",
    );
  return next;
}
export function clearPublication(
  storage: Store,
  scope: string,
  event: Publication,
) {
  const current = readPublication(storage, scope);
  if (
    current &&
    JSON.stringify(current) === JSON.stringify(checkedPublication(event))
  )
    storage.removeItem(scope);
}
export function checkedPublicationReceipt(value: unknown, event: Publication) {
  const r = object(value),
    submitted = checkedPublication(event);
  if (
    !matches(hash, r.id) ||
    r.evidence_id !== submitted.evidence_id ||
    r.revision !== 1 ||
    r.event_type !== "evidence.reviewed" ||
    r.expires_at !== submitted.expires_at ||
    !matches(hash, r.event_sha256) ||
    !["reviewed", "expired"].includes(r.status) ||
    typeof r.replayed !== "boolean" ||
    JSON.stringify(sourcePin(r.source)) !== JSON.stringify(submitted.source) ||
    (r.replayed && !integer(r.current_revision, 20))
  )
    throw Error(
      "The publication receipt is incomplete. Keep and retry the original metadata delivery.",
    );
  return r as Row & { id: string; status: string };
}

export function confirmPublication(event: Publication, reviewed: boolean) {
  if (reviewed !== true)
    throw Error(
      "Review the exact source, recipients and expiry before publishing.",
    );
  if (event.expires_at <= Math.floor(Date.now() / 1000))
    throw Error("The preview expired. Prepare a new review before publishing.");
  return checkedPublication(event);
}
