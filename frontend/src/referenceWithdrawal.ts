import type { ReferenceSource } from "./referenceEvidence.ts";
import { checkedReferenceSourcePin } from "./referencePublication.ts";
type Row = Record<string, any>;
export const withdrawalReasons = {
  source_changed: "Source changed",
  access_revoked: "Access revoked",
  review_revoked: "Review revoked",
  expired: "Evidence expired",
  other: "Other reviewed reason",
} as const;
export type WithdrawalReason = keyof typeof withdrawalReasons;
export type PublishedReference = {
  id: string;
  evidence_id: string;
  revision: number;
  event_type: "evidence.reviewed" | "evidence.withdrawn";
  status: "reviewed" | "expired" | "withdrawn";
  expires_at: number;
  event_sha256: string;
  source: ReferenceSource;
  subject_ids: string[];
  producer_id: string;
  can_withdraw: boolean;
};
export type ReferenceWithdrawal = {
  schema_version: "reference-reviewed-evidence/1";
  event_type: "evidence.withdrawn";
  evidence_id: string;
  revision: number;
  source: ReferenceSource;
  subject_ids: string[];
  issued_at: number;
  expires_at: number;
  withdraws_revision: number;
  reason: WithdrawalReason;
};
const hash = /^[a-f0-9]{64}$/,
  uuid = /^[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}$/,
  opaque = /^[A-Za-z0-9_-]{1,64}$/;
function object(value: unknown): Row {
  if (!value || typeof value !== "object" || Array.isArray(value))
    throw Error("Reference withdrawal metadata is incomplete.");
  return value as Row;
}
function matches(pattern: RegExp, value: unknown) {
  return typeof value === "string" && pattern.test(value);
}
function integer(value: unknown, min = 1, max = Number.MAX_SAFE_INTEGER) {
  return (
    Number.isSafeInteger(value) && Number(value) >= min && Number(value) <= max
  );
}
function subjects(value: unknown): string[] {
  if (
    !Array.isArray(value) ||
    value.length < 1 ||
    value.length > 30 ||
    value.some((id) => !matches(opaque, id)) ||
    new Set(value).size !== value.length
  )
    throw Error("The recorded reference recipients are invalid.");
  return [...value].sort();
}
export function checkedPublishedReferences(
  value: unknown,
  actor: string,
): PublishedReference[] {
  const root = object(value),
    seen = new Set<string>();
  if (!Array.isArray(root.items) || root.items.length > 100)
    throw Error("Published reference history is invalid.");
  return root.items.map((item: unknown) => {
    const row = object(item);
    if (
      !matches(hash, row.id) ||
      !matches(uuid, row.evidence_id) ||
      !integer(row.revision, 1, 20) ||
      !matches(hash, row.event_sha256) ||
      !integer(row.expires_at) ||
      !Number.isFinite(new Date(row.expires_at * 1000).getTime()) ||
      !matches(opaque, row.producer_id) ||
      row.producer_id !== actor ||
      typeof row.can_withdraw !== "boolean" ||
      !["evidence.reviewed", "evidence.withdrawn"].includes(row.event_type) ||
      !["reviewed", "withdrawn", "expired"].includes(row.status) ||
      (row.event_type === "evidence.withdrawn"
        ? row.status !== "withdrawn"
        : row.status === "withdrawn") ||
      (row.can_withdraw &&
        (row.event_type !== "evidence.reviewed" || row.revision >= 20)) ||
      seen.has(row.evidence_id)
    )
      throw Error(
        "Published reference metadata is inconsistent. Refresh history.",
      );
    seen.add(row.evidence_id);
    return {
      ...row,
      source: checkedReferenceSourcePin(row.source),
      subject_ids: subjects(row.subject_ids),
    } as PublishedReference;
  });
}
export function checkedWithdrawal(value: unknown): ReferenceWithdrawal {
  const row = object(value);
  const keys = [
    "schema_version",
    "event_type",
    "evidence_id",
    "revision",
    "source",
    "subject_ids",
    "issued_at",
    "expires_at",
    "withdraws_revision",
    "reason",
  ];
  if (
    Object.keys(row).sort().join(",") !== keys.sort().join(",") ||
    row.schema_version !== "reference-reviewed-evidence/1" ||
    row.event_type !== "evidence.withdrawn" ||
    !matches(uuid, row.evidence_id) ||
    !integer(row.revision, 2, 20) ||
    !integer(row.withdraws_revision, 1, 19) ||
    row.revision !== row.withdraws_revision + 1 ||
    !integer(row.issued_at) ||
    !integer(row.expires_at) ||
    row.expires_at <= row.issued_at ||
    row.expires_at > row.issued_at + 3600 ||
    typeof row.reason !== "string" ||
    !Object.hasOwn(withdrawalReasons, row.reason)
  )
    throw Error(
      "Reference withdrawal must preserve the exact previous revision, source and recipients.",
    );
  return {
    schema_version: "reference-reviewed-evidence/1",
    event_type: "evidence.withdrawn",
    evidence_id: row.evidence_id,
    revision: row.revision,
    source: checkedReferenceSourcePin(row.source),
    subject_ids: subjects(row.subject_ids),
    issued_at: row.issued_at,
    expires_at: row.expires_at,
    withdraws_revision: row.withdraws_revision,
    reason: row.reason as WithdrawalReason,
  };
}
export function withdrawalDraft(
  row: PublishedReference,
  reason: string,
  now = Math.floor(Date.now() / 1000),
) {
  if (!row.can_withdraw)
    throw Error(
      "Refresh history and check current producer access, status and revision limit.",
    );
  return checkedWithdrawal({
    schema_version: "reference-reviewed-evidence/1",
    event_type: "evidence.withdrawn",
    evidence_id: row.evidence_id,
    revision: row.revision + 1,
    source: row.source,
    subject_ids: row.subject_ids,
    issued_at: now,
    expires_at: now + 600,
    withdraws_revision: row.revision,
    reason,
  });
}
export function confirmWithdrawal(
  event: ReferenceWithdrawal,
  reviewed: boolean,
) {
  if (reviewed !== true)
    throw Error(
      "Review the exact evidence revision, recipients and withdrawal reason.",
    );
  if (event.expires_at <= Math.floor(Date.now() / 1000))
    throw Error("The withdrawal preview expired. Refresh and review again.");
  return checkedWithdrawal(event);
}
export function checkedWithdrawalReceipt(
  value: unknown,
  event: ReferenceWithdrawal,
) {
  const row = object(value),
    expected = checkedWithdrawal(event);
  if (
    !matches(hash, row.id) ||
    !matches(hash, row.event_sha256) ||
    row.evidence_id !== expected.evidence_id ||
    row.revision !== expected.revision ||
    row.event_type !== "evidence.withdrawn" ||
    row.status !== "withdrawn" ||
    row.expires_at !== expected.expires_at ||
    typeof row.replayed !== "boolean" ||
    JSON.stringify(checkedReferenceSourcePin(row.source)) !==
      JSON.stringify(expected.source) ||
    (row.replayed && !integer(row.current_revision, expected.revision, 20))
  )
    throw Error(
      "The withdrawal receipt is incomplete. Keep and retry the original metadata.",
    );
  return row as Row & { id: string; status: string };
}
export function withdrawalRejectedPermanently(error: unknown) {
  const e = error as { status?: unknown; code?: unknown } | null;
  return (
    !!e &&
    e.status === 409 &&
    [
      "REFERENCE_EVENT_EXPIRED",
      "REFERENCE_EVENT_CONFLICT",
      "REFERENCE_WITHDRAWAL_CONFLICT",
      "REFERENCE_PRODUCER_CONFLICT",
    ].includes(String(e.code))
  );
}
