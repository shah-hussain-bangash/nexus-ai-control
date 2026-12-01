import { test } from "node:test";
import assert from "node:assert/strict";
import { notificationReviewRequest } from "../src/notificationReviewRequest.ts";
import { liveIntentScope, sendLiveIntent } from "../src/liveIntent.ts";
import { readRecovery } from "../src/inferenceRecovery.ts";
const note = "Investigated the synthetic receiver event record.";
test("owner report pins the reviewed receipt and review version without altering transport status", () => {
  const body = notificationReviewRequest(
    "notice-1",
    "a".repeat(64),
    2,
    "reported_received",
    "TEST-REF",
    note,
  );
  assert.equal(body.expected_review_version, 2);
  assert.equal(body.expected_snapshot, "a".repeat(64));
  assert.ok(!("status" in body) && !("retry" in body));
});
test("investigation cannot claim independent verification or omit a reviewed snapshot", () => {
  assert.throws(() =>
    notificationReviewRequest(
      "notice-1",
      "a".repeat(64),
      0,
      "verified_received",
      "REF",
      note,
    ),
  );
  assert.throws(() =>
    notificationReviewRequest("notice-1", "", 0, "undetermined", "REF", note),
  );
  assert.throws(() =>
    notificationReviewRequest(
      "notice-1",
      "a".repeat(64),
      0,
      "undetermined",
      "REF",
      "short",
    ),
  );
});
test("investigation recovery is separate from delivery intents and environments", () => {
  const scope = liveIntentScope(
    "notification-outcome-review",
    "org",
    "owner",
    "staging",
  );
  assert.notEqual(
    scope,
    liveIntentScope("alert-notification", "org", "owner", "staging"),
  );
  assert.notEqual(
    scope,
    liveIntentScope(
      "notification-outcome-review",
      "org",
      "owner",
      "development",
    ),
  );
});
test("a changed transport receipt clears a definitively rejected investigation intent", async () => {
  const values = new Map<string, string>();
  const storage = {
    getItem: (key: string) => values.get(key) ?? null,
    setItem: (key: string, value: string) => {
      values.set(key, value);
    },
    removeItem: (key: string) => {
      values.delete(key);
    },
  };
  const scope = liveIntentScope(
    "notification-outcome-review",
    "org",
    "owner",
    "staging",
  );
  await assert.rejects(
    sendLiveIntent(
      storage,
      scope,
      { notification_id: "notice-1" },
      async () => {
        throw Object.assign(Error("Receipt changed"), {
          status: 409,
          code: "NOTIFICATION_REVIEW_SOURCE_CHANGED",
        });
      },
      () => "notification-review-key-001",
    ),
  );
  assert.equal(readRecovery(storage, scope), null);
});
