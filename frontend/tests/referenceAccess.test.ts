import { test } from "node:test";
import assert from "node:assert/strict";
import {
  referenceAccessDirectory,
  referenceAccessChange,
  referenceAccessAcknowledged,
} from "../src/referenceAccess.ts";
const person = {
  id: "member-1",
  name: "Synthetic reviewer",
  email: "reviewer@synthetic.invalid",
  active: true,
  role: "approver",
};
function member() {
  return referenceAccessDirectory({ items: [person] }, { items: [] })[0];
}
test("workspace membership never implies reference producer or consumer grants", () => {
  const initial = member();
  assert.equal(initial.version, 0);
  assert.equal(initial.producer, false);
  assert.equal(initial.consumer, false);
  const granted = referenceAccessDirectory(
    { items: [person] },
    {
      items: [
        { user_id: person.id, version: 2, producer: false, consumer: true },
      ],
    },
  )[0];
  assert.equal(granted.version, 2);
  assert.equal(granted.producer, false);
  assert.equal(granted.consumer, true);
  const inactive = referenceAccessDirectory(
    { items: [{ ...person, active: false }] },
    { items: [] },
  )[0];
  assert.throws(() =>
    referenceAccessChange(inactive, true, true, "Explicit grant.", true),
  );
});
test("reference access reviews bind the exact current version and explicit changed flags", () => {
  const initial = member();
  assert.deepEqual(
    referenceAccessChange(
      initial,
      true,
      false,
      "  Explicit synthetic grant.  ",
      true,
    ),
    {
      expected_version: 0,
      producer: true,
      consumer: false,
      note: "Explicit synthetic grant.",
    },
  );
  assert.throws(() =>
    referenceAccessChange(initial, true, false, "Visible note.", false),
  );
  assert.throws(() =>
    referenceAccessChange(initial, false, false, "No change.", true),
  );
  assert.throws(() =>
    referenceAccessChange(initial, true, false, "bad\nnote", true),
  );
  assert.throws(() =>
    referenceAccessChange(
      { ...initial, version: NaN },
      true,
      false,
      "Visible note.",
      true,
    ),
  );
  assert.throws(() =>
    referenceAccessChange(initial, "true" as any, false, "Visible note.", true),
  );
});
test("malformed or duplicate directory and entitlement responses cannot enable editing", () => {
  for (const items of [
    [{ ...person, id: null }],
    [person, person],
    [{ ...person, active: "true" }],
  ])
    assert.throws(() => referenceAccessDirectory({ items }, { items: [] }));
  for (const items of [
    [{ user_id: person.id, version: 0, producer: false, consumer: false }],
    [{ user_id: person.id, version: 1, producer: "true", consumer: false }],
    [1],
    Array(201).fill({}),
    [
      { user_id: person.id, version: 1, producer: false, consumer: true },
      { user_id: person.id, version: 2, producer: false, consumer: true },
    ],
  ])
    assert.throws(() =>
      referenceAccessDirectory({ items: [person] }, { items }),
    );
});
test("access acknowledgements must match the subject, next version and exact requested grants", () => {
  const initial = member(),
    change = referenceAccessChange(
      initial,
      true,
      false,
      "Reviewed exact grant.",
      true,
    );
  const receipt = {
    user_id: initial.id,
    version: 1,
    producer: true,
    consumer: false,
  };
  assert.equal(
    referenceAccessAcknowledged(receipt, initial, change).version,
    1,
  );
  for (const value of [
    null,
    {},
    { ...receipt, user_id: "other" },
    { ...receipt, version: 2 },
    { ...receipt, consumer: true },
  ])
    assert.throws(() => referenceAccessAcknowledged(value, initial, change));
  const now = referenceAccessDirectory(
    { items: [person] },
    { items: [receipt] },
  )[0];
  const revoke = referenceAccessChange(
    now,
    false,
    false,
    "Remove reference access.",
    true,
  );
  assert.equal(revoke.expected_version, 1);
  assert.equal(revoke.producer, false);
});
