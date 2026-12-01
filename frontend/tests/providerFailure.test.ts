import { test } from "node:test";
import assert from "node:assert/strict";
import { providerFailure } from "../src/providerFailure.ts";
test("provider diagnostics display only fixed categories and bounded status values", () => {
  assert.deepEqual(
    providerFailure({
      category: "rate_limited",
      stage: "completion",
      http_status: 429,
    }),
    { label: "Upstream rate limit", stage: "Completion response", status: 429 },
  );
  assert.equal(
    providerFailure({
      category: "timeout",
      stage: "adapter",
      http_status: null,
    })?.status,
    null,
  );
});
test("legacy or malformed diagnostics cannot display raw upstream data", () => {
  for (const value of [
    undefined,
    null,
    "PRIVATE",
    { category: "PRIVATE", stage: "adapter", http_status: null },
    { category: "timeout", stage: "PRIVATE", http_status: null },
    { category: "timeout", stage: "adapter", http_status: "PRIVATE" },
    { category: "timeout", stage: "adapter", http_status: 999 },
    { category: "timeout", stage: "adapter", http_status: true },
  ])
    assert.equal(providerFailure(value), null);
});
