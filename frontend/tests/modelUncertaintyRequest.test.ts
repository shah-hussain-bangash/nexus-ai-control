import test from "node:test";
import assert from "node:assert/strict";
import { modelUncertaintyRequest } from "../src/modelUncertaintyRequest.ts";
import { liveIntentScope } from "../src/liveIntent.ts";
const models = [{ id: "model-route", version: 3, status: "validated" }],
  note = "Reviewed route failure admission limits.";
test("route failure request pins current model versions and blank removes the guard", () => {
  assert.deepEqual(
    modelUncertaintyRequest(2, models, { "model-route": "1" }, note),
    {
      expected_version: 2,
      rules: [
        {
          model_id: "model-route",
          expected_model_version: 3,
          unknown_limit: 1,
        },
      ],
      note,
    },
  );
  assert.deepEqual(
    modelUncertaintyRequest(2, models, { "model-route": "" }, note).rules,
    [],
  );
  assert.equal(
    modelUncertaintyRequest(2, models, { "model-route": "100" }, note).rules[0]
      .unknown_limit,
    100,
  );
});
test("invalid limits and unavailable routes cannot enter a reviewed request", () => {
  for (const value of ["0", "101", "1.5", "1e1", "true", "01", " 1 "])
    assert.throws(() =>
      modelUncertaintyRequest(0, models, { "model-route": value }, note),
    );
  assert.throws(() =>
    modelUncertaintyRequest(0, models, { "foreign-route": "1" }, note),
  );
  assert.throws(() =>
    modelUncertaintyRequest(
      0,
      [{ ...models[0], status: "archived" }],
      { "model-route": "1" },
      note,
    ),
  );
  assert.throws(() => modelUncertaintyRequest(0, models, {}, "   "));
});
test("route failure recovery is separate from spend policy, actor and environment", () => {
  const scope = liveIntentScope(
    "model-uncertainty-policy",
    "org",
    "owner",
    "staging",
  );
  assert.notEqual(
    scope,
    liveIntentScope("model-spend-policy", "org", "owner", "staging"),
  );
  assert.notEqual(
    scope,
    liveIntentScope("model-uncertainty-policy", "org", "other", "staging"),
  );
  assert.notEqual(
    scope,
    liveIntentScope("model-uncertainty-policy", "org", "owner", "development"),
  );
});

test("manual pause is explicit and retains the limit used after resuming", () => {
  const request = modelUncertaintyRequest(
    2,
    models,
    { "model-route": "3" },
    note,
    { "model-route": true },
  );
  assert.deepEqual(request.rules[0], {
    model_id: "model-route",
    expected_model_version: 3,
    unknown_limit: 3,
    paused: true,
  });
  assert.throws(() =>
    modelUncertaintyRequest(2, models, {}, note, { "model-route": true }),
  );
  assert.throws(() =>
    modelUncertaintyRequest(2, models, { foreign: "1" }, note, {
      foreign: true,
    }),
  );
  assert.deepEqual(
    modelUncertaintyRequest(2, models, { "model-route": "3" }, note, {
      "model-route": false,
    }),
    modelUncertaintyRequest(2, models, { "model-route": "3" }, note),
  );
});

test("optional pending limits are bounded and omitted for legacy requests", () => {
  const request = modelUncertaintyRequest(
    2,
    models,
    { "model-route": "3" },
    note,
    {},
    { "model-route": "2" },
  );
  assert.equal(request.rules[0].pending_limit, 2);
  for (const value of ["0", "101", "true", "1.5", "01", " 1 "]) {
    assert.throws(() =>
      modelUncertaintyRequest(
        2,
        models,
        { "model-route": "3" },
        note,
        {},
        { "model-route": value },
      ),
    );
  }
  assert.throws(() =>
    modelUncertaintyRequest(2, models, {}, note, {}, { "model-route": "1" }),
  );
  assert.deepEqual(
    modelUncertaintyRequest(
      2,
      models,
      { "model-route": "3" },
      note,
      {},
      { "model-route": "" },
    ),
    modelUncertaintyRequest(2, models, { "model-route": "3" }, note),
  );
});
