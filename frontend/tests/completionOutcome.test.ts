import { test } from "node:test";
import assert from "node:assert/strict";
import { completionOutcome } from "../src/completionOutcome.ts";
test("limited, refused and filtered responses retain their distinct meaning", () => {
  assert.match(
    completionOutcome({ response_state: "truncated" })!.detail,
    /incomplete/,
  );
  assert.match(
    completionOutcome({ response_state: "refused", finish_reason: "length" })!
      .detail,
    /refusal text may be incomplete/,
  );
  assert.match(
    completionOutcome({ response_state: "filtered" })!.detail,
    /may still be charged/,
  );
});
test("legacy, hidden or unknown response metadata does not fabricate a completion notice", () => {
  for (const value of [
    undefined,
    null,
    {},
    { response_state: "answer" },
    { response_state: "PRIVATE" },
    { response_state: "refused", withheld: true },
    { response_state: "truncated", answer_removed: true },
  ])
    assert.equal(completionOutcome(value), null);
});
