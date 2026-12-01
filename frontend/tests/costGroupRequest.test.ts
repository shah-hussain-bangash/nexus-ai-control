import test from "node:test";
import assert from "node:assert/strict";
import { costGroupRequest } from "../src/costGroupRequest.ts";
import { formatMicroUsd } from "../src/modelSpendingRequest.ts";
import { liveIntentScope } from "../src/liveIntent.ts";
const groups = [
    { id: "team-a", label: "Team A" },
    { id: "team-b", label: "Team B" },
  ],
  models = [
    { id: "first", version: 3 },
    { id: "archived", version: 4 },
  ],
  note = "Reviewed monthly operator cost attribution.";
test("cost mapping pins route versions and assigns a route to one selected group", () => {
  const result = costGroupRequest(
    2,
    groups,
    models,
    { first: "team-a", archived: "team-b" },
    note,
  );
  assert.deepEqual(result.groups[0].models, [
    { model_id: "first", expected_model_version: 3 },
  ]);
  assert.deepEqual(result.groups[1].models, [
    { model_id: "archived", expected_model_version: 4 },
  ]);
  assert.equal(result.expected_version, 2);
  assert.ok(!("charged" in result));
  assert.deepEqual(costGroupRequest(2, [], models, {}, note).groups, []);
});
test("invalid groups and unavailable assignments are rejected before submission", () => {
  assert.throws(() =>
    costGroupRequest(
      0,
      [groups[0], { id: "other", label: "team a" }],
      models,
      {},
      note,
    ),
  );
  assert.throws(() =>
    costGroupRequest(
      0,
      [{ id: "summary", label: "Unassigned" }],
      models,
      {},
      note,
    ),
  );
  assert.throws(() =>
    costGroupRequest(0, groups, models, { first: "missing-group" }, note),
  );
  assert.throws(() =>
    costGroupRequest(0, groups, models, { missing: "team-a" }, note),
  );
  assert.throws(() => costGroupRequest(0, groups, models, {}, "short"));
});
test("group money display preserves integer micro-USD values above floating precision", () => {
  assert.equal(formatMicroUsd("9007199254740993"), "$9,007,199,254.740993");
  assert.equal(formatMicroUsd("0"), "$0.000000");
});
test("group recovery is distinct from route limits, other actors and environments", () => {
  const scope = liveIntentScope("model-cost-groups", "org", "owner", "staging");
  assert.notEqual(
    scope,
    liveIntentScope("model-spend-policy", "org", "owner", "staging"),
  );
  assert.notEqual(
    scope,
    liveIntentScope("model-cost-groups", "org", "other", "staging"),
  );
  assert.notEqual(
    scope,
    liveIntentScope("model-cost-groups", "org", "owner", "development"),
  );
});
