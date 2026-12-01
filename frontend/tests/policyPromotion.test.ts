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
  target_environment: "development",
  preview_digest: "a".repeat(64),
  confirmation: "APPLY BUSINESS POLICY TO development",
  reason: "Reviewed limit changes.",
};
test("uncertain policy promotion preserves its original intent and rejects changed targets", async () => {
  const store = storage(),
    scope = liveIntentScope("policy-promotion", "org", "owner", "staging");
  await assert.rejects(
    sendLiveIntent(
      store,
      scope,
      body,
      async () => {
        throw Error("Response lost");
      },
      () => "original-policy-key",
    ),
  );
  const pending = readRecovery(store, scope)!;
  assert.equal(pending.key, "original-policy-key");
  await assert.rejects(
    sendLiveIntent(
      store,
      scope,
      { ...body, target_environment: "production" },
      async () => ({ id: "receipt", status: "applied" }),
    ),
  );
  assert.equal(
    readRecovery(
      store,
      liveIntentScope("policy-promotion", "other", "owner", "staging"),
    ),
    null,
  );
  assert.equal(
    readRecovery(
      store,
      liveIntentScope("policy-promotion", "org", "another", "staging"),
    ),
    null,
  );
  acknowledgeRecovery(store, scope, pending, {
    id: "receipt",
    status: "applied",
  });
  assert.equal(readRecovery(store, scope), null);
});
test("rejected stale, busy or cancelled policy promotions release their intent for a new review", async () => {
  for (const code of [
    "POLICY_PROMOTION_CHANGED",
    "POLICY_PROMOTION_TARGET_BUSY",
    "POLICY_PROMOTION_CANCELLED",
  ]) {
    const store = storage(),
      scope = liveIntentScope("policy-promotion", "org", "owner", "staging");
    await assert.rejects(
      sendLiveIntent(
        store,
        scope,
        body,
        async () => {
          throw Object.assign(Error("Rejected"), { status: 409, code });
        },
        () => "rejected-policy-key",
      ),
    );
    assert.equal(readRecovery(store, scope), null);
  }
});
