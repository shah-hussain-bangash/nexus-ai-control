import {
  checkedPublication,
  publicationDraft,
  confirmPublication,
  checkedPublicationReceipt,
  type Publication,
} from "./referencePublication.ts";
import {
  checkedPublishedReferences,
  type PublishedReference,
} from "./referenceWithdrawal.ts";
import type { ReferenceSource } from "./referenceEvidence.ts";
export type ReviewedReferenceEvent = Omit<Publication, "revision"> & {
  revision: number;
};
type Row = Record<string, any>;
function object(value: unknown): Row {
  if (!value || typeof value !== "object" || Array.isArray(value))
    throw Error("Reviewed reference metadata is incomplete.");
  return value as Row;
}
export function checkedReviewEvent(value: unknown): ReviewedReferenceEvent {
  const row = object(value);
  if (
    !Number.isSafeInteger(row.revision) ||
    row.revision < 1 ||
    row.revision > 20
  )
    throw Error("Reviewed reference revisions must be within 1–20.");
  // Reuse the strict shared envelope checks while validating the wider revision separately.
  const common = checkedPublication({ ...row, revision: 1 });
  return { ...common, revision: row.revision };
}
export function reviewRevisionDraft(
  prior: PublishedReference,
  source: ReferenceSource,
  subjects: string[],
  minutes: string,
  actor: string,
  now = Math.floor(Date.now() / 1000),
  makeId = () => crypto.randomUUID() as string,
) {
  const current = checkedPublishedReferences({ items: [prior] }, actor)[0];
  if (current.revision >= 20)
    throw Error(
      "The reference reached its 20-revision limit. A new identity needs a separate explicit review.",
    );
  const draft = publicationDraft(source, subjects, minutes, now, makeId);
  return checkedReviewEvent({
    ...draft,
    evidence_id: current.evidence_id,
    revision: current.revision + 1,
  });
}
export function confirmReviewEvent(
  event: ReviewedReferenceEvent,
  reviewed: boolean,
) {
  const checked = checkedReviewEvent(event);
  confirmPublication({ ...checked, revision: 1 }, reviewed);
  return checked;
}
export function checkedReviewReceipt(
  value: unknown,
  event: ReviewedReferenceEvent,
) {
  const row = object(value),
    expected = checkedReviewEvent(event);
  if (
    row.revision !== expected.revision ||
    (row.replayed &&
      (!Number.isSafeInteger(row.current_revision) ||
        row.current_revision < expected.revision ||
        row.current_revision > 20))
  )
    throw Error(
      "The review receipt does not match the original revision. Recover the original metadata.",
    );
  const receipt = checkedPublicationReceipt(
    { ...row, revision: 1 },
    { ...expected, revision: 1 },
  );
  return { ...receipt, revision: expected.revision };
}
export function reviewRejectedPermanently(error: unknown) {
  const e = error as { status?: unknown; code?: unknown } | null;
  return (
    !!e &&
    e.status === 409 &&
    [
      "REFERENCE_EVENT_EXPIRED",
      "REFERENCE_EVENT_CONFLICT",
      "REFERENCE_PRODUCER_CONFLICT",
    ].includes(String(e.code))
  );
}
