import { test } from "node:test";
import assert from "node:assert/strict";
import {
  inferenceObjectiveRequest,
  objectivePercentToBps,
} from "../src/inferenceObjectiveRequest.ts";
import { liveIntentScope } from "../src/liveIntent.ts";
const note = "Reviewed recorded completion objectives.";
test("percentage input converts exactly without floating-point target drift", () => {
  assert.equal(objectivePercentToBps("99.50"), 9950);
  assert.equal(objectivePercentToBps("0.29"), 29);
  assert.equal(objectivePercentToBps("100"), 10000);
  for (const value of ["0", "100.01", "99.999", "NaN", "1e2"])
    assert.throws(() => objectivePercentToBps(value));
});
test("reviewed objective policy submits bounded integers and no execution instruction", () => {
  const body = inferenceObjectiveRequest(
    0,
    true,
    7,
    100,
    9950,
    9500,
    30000,
    note,
  );
  assert.equal(body.completion_target_bps, 9950);
  assert.equal(body.minimum_calls, 100);
  assert.ok(!("send" in body) && !("run_worker" in body));
});
test("objective input rejects fractional bounds and unreviewed reasons", () => {
  assert.throws(() =>
    inferenceObjectiveRequest(0, true, 31, 100, 9900, 9500, 30000, note),
  );
  assert.throws(() =>
    inferenceObjectiveRequest(0, true, 7, 0, 9900, 9500, 30000, note),
  );
  assert.throws(() =>
    inferenceObjectiveRequest(0, true, 7, 100, 9900.5, 9500, 30000, note),
  );
  assert.throws(() =>
    inferenceObjectiveRequest(0, true, 7, 100, 9900, 9500, 30000, "short"),
  );
});
test("objective policy and measurement recoveries remain separate and scoped", () => {
  const policy = liveIntentScope(
    "inference-objective-policy",
    "org",
    "owner",
    "staging",
  );
  assert.notEqual(
    policy,
    liveIntentScope("inference-objective-sample", "org", "owner", "staging"),
  );
  assert.notEqual(
    policy,
    liveIntentScope(
      "inference-objective-policy",
      "org",
      "owner",
      "development",
    ),
  );
});
