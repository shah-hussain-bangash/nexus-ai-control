import { test } from "node:test";
import assert from "node:assert/strict";
import { automaticAlertRouteRequest } from "../src/automaticAlertRouteRequest.ts";
import { liveIntentScope, sendLiveIntent } from "../src/liveIntent.ts";
import { readRecovery } from "../src/inferenceRecovery.ts";

test("automatic route review pins both enabled dependency revisions without starting a process", () => {
  const body = automaticAlertRouteRequest(
    0,
    { version: 2, enabled: true },
    { version: 3, enabled: true },
    true,
    "Reviewed exact monitor and destination.",
  );
  assert.equal(body.expected_monitor_version, 2);
  assert.equal(body.expected_delivery_version, 3);
  assert.ok(!("start_worker" in body));
  assert.equal(
    automaticAlertRouteRequest(
      4,
      { version: 0, enabled: false },
      { version: 0, enabled: false },
      false,
      "Disable further automatic routing.",
    ).enabled,
    false,
  );
});
test("automatic routing cannot enable with missing dependencies or an unreviewed reason", () => {
  assert.throws(() =>
    automaticAlertRouteRequest(
      0,
      { version: 2, enabled: false },
      { version: 3, enabled: true },
      true,
      "Reviewed dependencies.",
    ),
  );
  assert.throws(() =>
    automaticAlertRouteRequest(
      0,
      { version: 2, enabled: true },
      { version: 0, enabled: false },
      true,
      "Reviewed dependencies.",
    ),
  );
  assert.throws(() =>
    automaticAlertRouteRequest(
      0,
      { version: 2, enabled: true },
      { version: 3, enabled: true },
      true,
      "short",
    ),
  );
});
test("route recovery is separate from delivery and monitor review keys", () => {
  const kinds = [
    "automatic-alert-route",
    "alert-notification-policy",
    "ops-monitor-policy",
  ] as const;
  assert.equal(
    new Set(
      kinds.map((kind) => liveIntentScope(kind, "org", "user", "staging")),
    ).size,
    3,
  );
  assert.notEqual(
    liveIntentScope(kinds[0], "org", "user", "staging"),
    liveIntentScope(kinds[0], "org", "user", "development"),
  );
});
test("changed dependencies clear only a definitively rejected route intent", async () => {
  const data = new Map<string, string>();
  const storage = {
    getItem: (key: string) => data.get(key) ?? null,
    setItem: (key: string, value: string) => {
      data.set(key, value);
    },
    removeItem: (key: string) => {
      data.delete(key);
    },
  };
  const scope = liveIntentScope(
    "automatic-alert-route",
    "org",
    "owner",
    "staging",
  );
  await assert.rejects(
    sendLiveIntent(
      storage,
      scope,
      { expected_monitor_version: 1 },
      async () => {
        throw Object.assign(Error("Monitor changed"), {
          status: 409,
          code: "ALERT_ROUTE_DEPENDENCY_CHANGED",
        });
      },
      () => "automatic-route-test-key",
    ),
  );
  assert.equal(readRecovery(storage, scope), null);
});
