import { test } from "node:test";
import assert from "node:assert/strict";
import { liveIntentScope, sendLiveIntent } from "../src/liveIntent.ts";
import { readRecovery, acknowledgeRecovery } from "../src/inferenceRecovery.ts";

function storage() {
  const values = new Map<string, string>();
  return {
    getItem: (k: string) => values.get(k) ?? null,
    setItem: (k: string, v: string) => {
      values.set(k, v);
    },
    removeItem: (k: string) => {
      values.delete(k);
    },
  };
}
const body = {
  call_id: "call",
  expected_source_digest: "a".repeat(64),
  labels: { correctness: "uncertain" },
  reviewed: true,
};

test("an unacknowledged answer review retains one recovery intent within its reviewer scope", async () => {
  const store = storage(),
    scope = liveIntentScope("answer-review", "org", "reviewer", "staging");
  await assert.rejects(
    sendLiveIntent(
      store,
      scope,
      body,
      async () => {
        throw Error("Lost response");
      },
      () => "original-review-key",
    ),
  );
  const record = readRecovery(store, scope)!;
  assert.equal(record.key, "original-review-key");
  assert.equal(
    readRecovery(
      store,
      liveIntentScope("answer-review", "org", "author", "staging"),
    ),
    null,
  );
  assert.equal(
    readRecovery(
      store,
      liveIntentScope("answer-review", "org", "reviewer", "development"),
    ),
    null,
  );
  await assert.rejects(
    sendLiveIntent(store, scope, { ...body, call_id: "another" }, async () => ({
      id: "review",
      status: "recorded",
    })),
  );
  acknowledgeRecovery(store, scope, record, {
    id: "original-review",
    status: "recorded",
  });
  assert.equal(readRecovery(store, scope), null);
});

test("changed or unavailable answer evidence releases a rejected assessment intent", async () => {
  for (const code of [
    "ANSWER_REVIEW_SOURCE_CHANGED",
    "ANSWER_REVIEW_SOURCE_UNAVAILABLE",
    "ANSWER_REVIEW_INTENT_CANCELLED",
  ]) {
    const store = storage(),
      scope = liveIntentScope("answer-review", "org", "reviewer", "staging");
    await assert.rejects(
      sendLiveIntent(
        store,
        scope,
        body,
        async () => {
          throw Object.assign(Error("Source unavailable"), {
            status: 409,
            code,
          });
        },
        () => "rejected-review-key",
      ),
    );
    assert.equal(readRecovery(store, scope), null);
  }
});
