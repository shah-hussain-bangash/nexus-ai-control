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
  call_id: "saved-call",
  agent_id: "agent",
  preview_digest: "a".repeat(64),
  confirmation: "QUEUE REVIEWED PROPOSAL",
};

test("an interrupted proposal queue keeps its original key for read-only run recovery", async () => {
  const store = storage(),
    scope = liveIntentScope("plan-proposal", "org", "user", "staging");
  await assert.rejects(
    sendLiveIntent(
      store,
      scope,
      body,
      async () => {
        throw Error("Response lost");
      },
      () => "original-proposal-key",
    ),
  );
  const saved = readRecovery(store, scope)!;
  assert.equal(saved.key, "original-proposal-key");
  assert.equal(
    readRecovery(
      store,
      liveIntentScope("plan-proposal", "org", "user", "production"),
    ),
    null,
  );
  assert.equal(
    readRecovery(store, liveIntentScope("run", "org", "user", "staging")),
    null,
  );
  await assert.rejects(
    sendLiveIntent(store, scope, { ...body, agent_id: "other" }, async () => ({
      id: "run",
      status: "queued",
    })),
  );
  acknowledgeRecovery(store, scope, saved, {
    id: "recovered-run",
    status: "queued",
  });
  assert.equal(readRecovery(store, scope), null);
});

test("a rejected stale proposal releases its key so a new preview can be reviewed", async () => {
  const store = storage(),
    scope = liveIntentScope("plan-proposal", "org", "user", "staging");
  await assert.rejects(
    sendLiveIntent(
      store,
      scope,
      body,
      async () => {
        throw Object.assign(Error("Preview changed"), {
          status: 409,
          code: "PROPOSAL_CHANGED",
        });
      },
      () => "stale-proposal-key",
    ),
  );
  assert.equal(readRecovery(store, scope), null);
});
