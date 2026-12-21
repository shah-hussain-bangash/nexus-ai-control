import test from "node:test";
import assert from "node:assert/strict";
import { proposalNeedsFreshReview } from "../src/proposalReviewLifecycle.ts";
import { sendLiveIntent, liveIntentScope } from "../src/liveIntent.ts";
import { readRecovery } from "../src/inferenceRecovery.ts";

function memory() {
  const values = new Map<string, string>();
  return {
    getItem: (key: string) => values.get(key) ?? null,
    setItem: (key: string, value: string) => {
      values.set(key, value);
    },
    removeItem: (key: string) => {
      values.delete(key);
    },
  };
}
const scope = liveIntentScope("plan-proposal", "org", "owner", "staging");
const body = {
  call_id: "synthetic-call",
  agent_id: "agent",
  preview_digest: "a".repeat(64),
  confirmation: "QUEUE REVIEWED PROPOSAL",
};

test("known proposal dependency rejections retire the rejected intent and require fresh review", async () => {
  for (const code of [
    "PROPOSAL_CHANGED",
    "PROPOSAL_EVIDENCE_CHANGED",
    "PROPOSAL_SOURCE_UNAVAILABLE",
    "PROPOSAL_AGENT_INACTIVE",
    "PROPOSAL_TOOL_UNAVAILABLE",
  ]) {
    const storage = memory();
    const error = Object.assign(new Error("Review changed"), {
      status: 409,
      code,
    });
    let sends = 0;
    await assert.rejects(
      sendLiveIntent(
        storage,
        scope,
        body,
        async () => {
          sends++;
          throw error;
        },
        () => "original-proposal-key-0001",
      ),
    );
    assert.equal(proposalNeedsFreshReview(error), true);
    assert.equal(readRecovery(storage, scope), null);
    assert.equal(sends, 1);
  }
});

test("uncertain responses and identity conflicts preserve the original recovery intent", async () => {
  for (const error of [
    new Error("response lost"),
    { status: 503 },
    { status: 409, code: "PROPOSAL_INTENT_CONFLICT" },
    { status: 409, code: "IDEMPOTENCY_CONFLICT" },
    { status: 409, code: "STALE_CONTEXT_RESPONSE" },
  ]) {
    const storage = memory();
    await assert.rejects(
      sendLiveIntent(
        storage,
        scope,
        body,
        async () => {
          throw error;
        },
        () => "original-proposal-key-0001",
      ),
    );
    assert.equal(proposalNeedsFreshReview(error), false);
    assert.equal(
      readRecovery(storage, scope)?.key,
      "original-proposal-key-0001",
    );
    assert.equal(
      readRecovery(
        storage,
        liveIntentScope("plan-proposal", "org", "other", "staging"),
      ),
      null,
    );
  }
});

test("error prose and malformed statuses cannot masquerade as a known rejection", () => {
  for (const error of [
    null,
    "PROPOSAL_CHANGED",
    { status: "409", code: "PROPOSAL_CHANGED" },
    { status: 500, code: "PROPOSAL_CHANGED" },
    { status: 409, message: "PROPOSAL_CHANGED" },
    { status: 409, code: {} },
    { status: 409, code: "PROPOSAL_CONFIRMATION" },
  ]) {
    assert.equal(proposalNeedsFreshReview(error), false);
  }
});
