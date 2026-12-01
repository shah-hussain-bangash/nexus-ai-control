import { test } from "node:test";
import assert from "node:assert/strict";
import { operationalMonitorRequest } from "../src/operationalMonitorRequest.ts";
import { liveIntentScope, sendLiveIntent } from "../src/liveIntent.ts";
import { readRecovery } from "../src/inferenceRecovery.ts";

function storage() {
  const data = new Map<string, string>();
  return {
    getItem: (key: string) => data.get(key) ?? null,
    setItem: (key: string, value: string) => {
      data.set(key, value);
    },
    removeItem: (key: string) => {
      data.delete(key);
    },
  };
}
test("monitor review pins both current revisions and does not request process startup", () => {
  const body = operationalMonitorRequest(
    2,
    4,
    true,
    60,
    " Reviewed alert thresholds. ",
  );
  assert.equal(body.expected_version, 2);
  assert.equal(body.expected_alert_policy_version, 4);
  assert.equal(body.note, "Reviewed alert thresholds.");
  assert.ok(!("start_worker" in body));
  assert.equal(
    operationalMonitorRequest(2, 4, false, 3600, "Disable periodic checks.")
      .enabled,
    false,
  );
});
test("monitor input rejects invalid schedule, revision and review reason", () => {
  for (const interval of [59, 3601, 60.5, Number.NaN])
    assert.throws(() =>
      operationalMonitorRequest(
        1,
        2,
        true,
        interval,
        "Reviewed current thresholds.",
      ),
    );
  assert.throws(() =>
    operationalMonitorRequest(-1, 2, true, 60, "Reviewed current thresholds."),
  );
  assert.throws(() =>
    operationalMonitorRequest(
      1,
      Number.NaN,
      true,
      60,
      "Reviewed current thresholds.",
    ),
  );
  assert.throws(() => operationalMonitorRequest(1, 2, true, 60, "short"));
});
test("monitor recovery is separate from manual samples, account and environment", () => {
  const scope = liveIntentScope(
    "ops-monitor-policy",
    "org",
    "owner",
    "staging",
  );
  assert.notEqual(
    scope,
    liveIntentScope("ops-alert-policy", "org", "owner", "staging"),
  );
  assert.notEqual(
    scope,
    liveIntentScope("ops-alert-sample", "org", "owner", "staging"),
  );
  assert.notEqual(
    scope,
    liveIntentScope("ops-monitor-policy", "org", "other", "staging"),
  );
  assert.notEqual(
    scope,
    liveIntentScope("ops-monitor-policy", "org", "owner", "development"),
  );
});
test("a changed alert-policy rejection clears only the rejected monitor intent", async () => {
  const saved = storage();
  const scope = liveIntentScope(
    "ops-monitor-policy",
    "org",
    "owner",
    "staging",
  );
  await assert.rejects(
    sendLiveIntent(
      saved,
      scope,
      { expected_alert_policy_version: 1 },
      async () => {
        throw Object.assign(Error("Thresholds changed"), {
          status: 409,
          code: "MONITOR_ALERT_POLICY_CHANGED",
        });
      },
      () => "monitor-test-intent-001",
    ),
  );
  assert.equal(readRecovery(saved, scope), null);
});
