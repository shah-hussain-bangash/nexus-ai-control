import { test } from "node:test";
import assert from "node:assert/strict";
import {
  alertNotificationPolicyRequest,
  alertNotificationSendRequest,
} from "../src/alertNotificationRequest.ts";
import { liveIntentScope, sendLiveIntent } from "../src/liveIntent.ts";
import { readRecovery } from "../src/inferenceRecovery.ts";
test("delivery policy reviews a server binding without accepting URLs or secrets", () => {
  const body = alertNotificationPolicyRequest(
    0,
    true,
    "a".repeat(64),
    "Reviewed scoped receiver.",
  );
  assert.equal(body.expected_destination_binding, "a".repeat(64));
  assert.ok(!("url" in body) && !("secret" in body));
  assert.throws(() =>
    alertNotificationPolicyRequest(
      0,
      true,
      "https://other.invalid",
      "Reviewed scoped receiver.",
    ),
  );
  assert.equal(
    alertNotificationPolicyRequest(2, false, "", "Disable further sends.")
      .enabled,
    false,
  );
});
test("explicit send requires a saved current firing check and review reason", () => {
  const sample = { id: "check-1", status: "firing", stale_policy: false };
  assert.equal(
    alertNotificationSendRequest(1, sample, "Reviewed alert send.").sample_id,
    sample.id,
  );
  assert.throws(() =>
    alertNotificationSendRequest(
      1,
      { ...sample, stale_policy: true },
      "Reviewed alert send.",
    ),
  );
  assert.throws(() =>
    alertNotificationSendRequest(
      1,
      { ...sample, status: "clear" },
      "Reviewed alert send.",
    ),
  );
  assert.throws(() => alertNotificationSendRequest(1, sample, "short"));
});
test("notification recovery does not share manual-check or policy keys", () => {
  const kinds = [
    "alert-notification",
    "alert-notification-policy",
    "ops-alert-sample",
  ] as const;
  assert.equal(
    new Set(
      kinds.map((kind) => liveIntentScope(kind, "org", "user", "staging")),
    ).size,
    3,
  );
  assert.notEqual(
    liveIntentScope(kinds[0], "org", "user", "staging"),
    liveIntentScope(kinds[0], "org", "user", "production"),
  );
});
test("a duplicate-sample refusal clears the rejected new intent without sending again", async () => {
  const values = new Map<string, string>();
  const store = {
    getItem: (key: string) => values.get(key) ?? null,
    setItem: (key: string, value: string) => {
      values.set(key, value);
    },
    removeItem: (key: string) => {
      values.delete(key);
    },
  };
  const scope = liveIntentScope("alert-notification", "org", "user", "staging");
  await assert.rejects(
    sendLiveIntent(
      store,
      scope,
      { sample_id: "check-1" },
      async () => {
        throw Object.assign(Error("Already admitted"), {
          status: 409,
          code: "NOTIFICATION_SAMPLE_ALREADY_SENT",
        });
      },
      () => "duplicate-sample-key-001",
    ),
  );
  assert.equal(readRecovery(store, scope), null);
});
