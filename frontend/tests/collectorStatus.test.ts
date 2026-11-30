import { test } from "node:test";
import assert from "node:assert/strict";
import {
  collectorStatus,
  collectorStateLabel,
} from "../src/collectorStatus.ts";
const profile = {
  state: "authorized",
  credential_source: "file",
  endpoint: "/metrics/operational",
  header: "X-Nexus-Operational-Metrics-Token",
  boundary: "Binding only; collector connection not tested.",
};
test("collector authorization is presented as binding status rather than a tested monitoring connection", () => {
  assert.equal(collectorStatus(profile).state, "authorized");
  assert.match(collectorStateLabel.authorized, /not tested/);
  assert.match(collectorStateLabel.blocked, /Blocked/);
  assert.equal(
    collectorStatus({
      ...profile,
      state: "not_bound_here",
      credential_source: "not_disclosed",
    }).state,
    "not_bound_here",
  );
});
test("collector status rejects secrets, paths and unknown endpoint metadata", () => {
  for (const change of [
    { token: "PRIVATE" },
    { owner_id: "PRIVATE" },
    { path: "PRIVATE" },
    { endpoint: "https://example.invalid" },
    { state: "healthy" },
    { credential_source: "PRIVATE/path" },
  ])
    assert.throws(() => collectorStatus({ ...profile, ...change }));
});
