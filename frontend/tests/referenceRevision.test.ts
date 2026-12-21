import { test } from "node:test";
import assert from "node:assert/strict";
import {
  publicationDraft,
  checkedPublication,
  readPublication,
} from "../src/referencePublication.ts";
import {
  checkedReviewEvent,
  reviewRevisionDraft,
  confirmReviewEvent,
  checkedReviewReceipt,
  reviewRejectedPermanently,
} from "../src/referenceRevision.ts";
import {
  readDelivery,
  saveDelivery,
  clearDelivery,
} from "../src/referenceDelivery.ts";
import { checkedPublishedReferences } from "../src/referenceWithdrawal.ts";
const hash = "a".repeat(64),
  id = "12345678-1234-1234-1234-123456789abc";
const source = {
  system: "nawa-reference" as const,
  document_id: "source-1",
  document_version: 2,
  document_sha256: hash,
  chunk: 1,
  sha256: hash,
};
function prior() {
  return checkedPublishedReferences(
    {
      items: [
        {
          id: hash,
          evidence_id: id,
          revision: 2,
          event_type: "evidence.withdrawn",
          status: "withdrawn",
          expires_at: Math.floor(Date.now() / 1000) + 600,
          event_sha256: hash,
          source: { ...source, document_version: 1 },
          subject_ids: ["owner", "reviewer"],
          producer_id: "owner",
          can_withdraw: false,
        },
      ],
    },
    "owner",
  )[0];
}
function revision() {
  return reviewRevisionDraft(
    prior(),
    source,
    ["reviewer", "owner"],
    "10",
    "owner",
  );
}
test("new reviewed revisions preserve the evidence identity and advance a withdrawn predecessor with current pins", () => {
  const previous = prior(),
    event = revision();
  assert.equal(event.evidence_id, previous.evidence_id);
  assert.equal(event.revision, 3);
  assert.equal(event.source.document_version, 2);
  assert.equal(previous.source.document_version, 1);
  assert.deepEqual(event.subject_ids, ["owner", "reviewer"]);
  assert.throws(() =>
    reviewRevisionDraft(previous, source, ["owner"], "10", "other"),
  );
  assert.throws(() =>
    reviewRevisionDraft(
      { ...previous, revision: 20 },
      source,
      ["owner"],
      "10",
      "owner",
    ),
  );
  assert.throws(() =>
    reviewRevisionDraft(previous, source, ["owner"], "61", "owner"),
  );
});
test("wider review validation does not widen the initial-publication contract or accept unbounded metadata", () => {
  const event = revision();
  assert.equal(checkedReviewEvent(event).revision, 3);
  assert.throws(() => checkedPublication(event));
  for (const changed of [
    { ...event, revision: 0 },
    { ...event, revision: 21 },
    { ...event, revision: "3" },
    { ...event, content: "Not reference metadata" },
    { ...event, event_type: "evidence.withdrawn" },
  ])
    assert.throws(() => checkedReviewEvent(changed));
  assert.throws(() => confirmReviewEvent(event, false));
  assert.equal(confirmReviewEvent(event, true).evidence_id, id);
});
test("the metadata format reads legacy initial packets and preserves one original later revision across reload", () => {
  const values = new Map<string, string>(),
    store = {
      getItem: (k: string) => values.get(k) ?? null,
      setItem: (k: string, v: string) => {
        values.set(k, v);
      },
      removeItem: (k: string) => {
        values.delete(k);
      },
    },
    scope = "owner:staging";
  const initial = publicationDraft(source, ["owner"], "10");
  store.setItem(scope, JSON.stringify({ version: 1, scope, event: initial }));
  assert.equal(readDelivery(store, scope, checkedReviewEvent)?.revision, 1);
  clearDelivery(store, scope, initial, checkedReviewEvent);
  const event = revision();
  saveDelivery(store, scope, event, checkedReviewEvent);
  assert.deepEqual(readDelivery(store, scope, checkedReviewEvent), event);
  assert.throws(() => readPublication(store, scope));
  assert.throws(() =>
    saveDelivery(store, scope, { ...event, revision: 4 }, checkedReviewEvent),
  );
  clearDelivery(store, scope, { ...event, revision: 4 }, checkedReviewEvent);
  assert(readDelivery(store, scope, checkedReviewEvent));
  clearDelivery(store, scope, event, checkedReviewEvent);
  assert.equal(readDelivery(store, scope, checkedReviewEvent), null);
});
test("later-revision receipts match the original revision and stale refusal never becomes a replacement", () => {
  const event = revision(),
    receipt = {
      id: hash,
      event_sha256: hash,
      evidence_id: id,
      revision: 3,
      event_type: "evidence.reviewed",
      status: "reviewed",
      expires_at: event.expires_at,
      source: event.source,
      replayed: false,
    };
  assert.equal(checkedReviewReceipt(receipt, event).revision, 3);
  assert.equal(
    checkedReviewReceipt(
      { ...receipt, replayed: true, current_revision: 4 },
      event,
    ).current_revision,
    4,
  );
  for (const changed of [
    { ...receipt, revision: 1 },
    { ...receipt, replayed: true, current_revision: 2 },
    { ...receipt, status: "withdrawn" },
    { ...receipt, source: { ...source, document_version: 1 } },
  ])
    assert.throws(() => checkedReviewReceipt(changed, event));
  assert(
    reviewRejectedPermanently({
      status: 409,
      code: "REFERENCE_EVENT_CONFLICT",
    }),
  );
  assert(
    !reviewRejectedPermanently({
      status: 409,
      code: "REFERENCE_EVENT_CLOCK_SKEW",
    }),
  );
  assert(
    !reviewRejectedPermanently({
      status: 409,
      code: "REFERENCE_REVISION_ORDER",
    }),
  );
  assert(
    !reviewRejectedPermanently({
      status: 403,
      code: "REFERENCE_PRODUCER_REQUIRED",
    }),
  );
});
