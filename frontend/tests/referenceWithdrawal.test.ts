import { test } from "node:test";
import assert from "node:assert/strict";
import {
  checkedPublishedReferences,
  checkedWithdrawal,
  withdrawalDraft,
  confirmWithdrawal,
  checkedWithdrawalReceipt,
  withdrawalRejectedPermanently,
} from "../src/referenceWithdrawal.ts";
import {
  readDelivery,
  saveDelivery,
  clearDelivery,
} from "../src/referenceDelivery.ts";
const hash = "a".repeat(64),
  id = "12345678-1234-1234-1234-123456789abc";
function history() {
  return {
    id: hash,
    evidence_id: id,
    revision: 1,
    event_type: "evidence.reviewed",
    status: "reviewed",
    expires_at: Math.floor(Date.now() / 1000) + 600,
    event_sha256: hash,
    producer_id: "owner",
    subject_ids: ["owner", "reviewer"],
    can_withdraw: true,
    source: {
      system: "nawa-reference",
      document_id: "document-1",
      document_version: 1,
      document_sha256: hash,
      chunk: 1,
      sha256: hash,
    },
  };
}
function owned() {
  return checkedPublishedReferences({ items: [history()] }, "owner")[0];
}
test("published metadata belongs to the exact actor and cannot imply new source access", () => {
  const row = owned();
  assert.equal(row.producer_id, "owner");
  assert.equal(row.can_withdraw, true);
  assert.equal(
    checkedPublishedReferences(
      { items: [{ ...history(), can_withdraw: false }] },
      "owner",
    )[0].can_withdraw,
    false,
  );
  for (const other of [
    { ...history(), producer_id: "other" },
    { ...history(), can_withdraw: "true" },
    { ...history(), revision: 20 },
    { ...history(), event_type: "evidence.withdrawn", status: "withdrawn" },
    { ...history(), source: { ...history().source, chunk: 0 } },
  ])
    assert.throws(() =>
      checkedPublishedReferences({ items: [other] }, "owner"),
    );
  assert.throws(() =>
    checkedPublishedReferences({ items: [history(), history()] }, "owner"),
  );
});
test("withdrawal preserves the recorded source and recipient set and advances exactly one revision", () => {
  const row = owned(),
    event = withdrawalDraft(row, "review_revoked");
  assert.deepEqual(event.source, row.source);
  assert.deepEqual(event.subject_ids, row.subject_ids);
  assert.equal(event.withdraws_revision, 1);
  assert.equal(event.revision, 2);
  assert.equal(event.expires_at - event.issued_at, 600);
  assert.throws(() =>
    withdrawalDraft({ ...row, can_withdraw: false }, "review_revoked"),
  );
  assert.throws(() => withdrawalDraft(row, "unrecognized"));
  assert.throws(() =>
    checkedWithdrawal({ ...event, review_ref: "not-a-new-review" }),
  );
  assert.throws(() => checkedWithdrawal({ ...event, revision: 3 }));
  assert.throws(() =>
    checkedWithdrawal({ ...event, subject_ids: ["owner", "owner"] }),
  );
  assert.throws(() => confirmWithdrawal(event, false));
  assert.equal(confirmWithdrawal(event, true).evidence_id, id);
  assert.throws(() =>
    confirmWithdrawal(withdrawalDraft(row, "expired", 1000), true),
  );
});
test("original withdrawal metadata survives reload and late receipts cannot erase a different attempt", () => {
  const values = new Map<string, string>(),
    store = {
      getItem: (k: string) => values.get(k) ?? null,
      setItem: (k: string, v: string) => {
        values.set(k, v);
      },
      removeItem: (k: string) => {
        values.delete(k);
      },
    };
  const event = withdrawalDraft(owned(), "source_changed"),
    scope = "withdrawal:owner:staging";
  saveDelivery(store, scope, event, checkedWithdrawal);
  assert.deepEqual(readDelivery(store, scope, checkedWithdrawal), event);
  const other = { ...event, reason: "access_revoked" as const };
  assert.throws(() => saveDelivery(store, scope, other, checkedWithdrawal));
  clearDelivery(store, scope, other, checkedWithdrawal);
  assert(readDelivery(store, scope, checkedWithdrawal));
  store.setItem("other", store.getItem(scope)!);
  assert.throws(() => readDelivery(store, "other", checkedWithdrawal));
  clearDelivery(store, scope, event, checkedWithdrawal);
  assert.equal(readDelivery(store, scope, checkedWithdrawal), null);
});
test("withdrawal receipt and permanent refusal handling never turn clock skew or a future gap into success", () => {
  const event = withdrawalDraft(owned(), "review_revoked");
  const receipt = {
    id: hash,
    event_sha256: hash,
    evidence_id: id,
    revision: 2,
    event_type: "evidence.withdrawn",
    status: "withdrawn",
    expires_at: event.expires_at,
    source: event.source,
    replayed: false,
  };
  assert.equal(checkedWithdrawalReceipt(receipt, event).status, "withdrawn");
  assert.equal(
    checkedWithdrawalReceipt(
      { ...receipt, replayed: true, current_revision: 3 },
      event,
    ).current_revision,
    3,
  );
  for (const changed of [
    { ...receipt, revision: 3 },
    { ...receipt, status: "reviewed" },
    { ...receipt, replayed: true },
    { ...receipt, source: { ...event.source, document_version: 2 } },
  ])
    assert.throws(() => checkedWithdrawalReceipt(changed, event));
  assert(
    withdrawalRejectedPermanently({
      status: 409,
      code: "REFERENCE_EVENT_CONFLICT",
    }),
  );
  assert(
    withdrawalRejectedPermanently({
      status: 409,
      code: "REFERENCE_EVENT_EXPIRED",
    }),
  );
  assert(
    !withdrawalRejectedPermanently({
      status: 409,
      code: "REFERENCE_EVENT_CLOCK_SKEW",
    }),
  );
  assert(
    !withdrawalRejectedPermanently({
      status: 409,
      code: "REFERENCE_REVISION_ORDER",
    }),
  );
  assert(
    !withdrawalRejectedPermanently({
      status: 403,
      code: "REFERENCE_PRODUCER_REQUIRED",
    }),
  );
});
