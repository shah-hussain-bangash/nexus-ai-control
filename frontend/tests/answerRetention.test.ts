import { test } from "node:test";
import assert from "node:assert/strict";
import {
  answerRetentionApplyRequest,
  answerRetentionConfirmation,
} from "../src/answerRetentionRequest.ts";
import { retentionConfirmation } from "../src/auditRetentionRequest.ts";
import { liveIntentScope } from "../src/liveIntent.ts";

test("answer removal requires its own explicit confirmation and current policy", () => {
  const plan = { id: "preview-1", status: "previewed", policy_version: 3 };
  assert.equal(
    answerRetentionApplyRequest(
      plan,
      3,
      answerRetentionConfirmation,
      "Reviewed old stored answers.",
    ).expected_version,
    3,
  );
  assert.throws(() =>
    answerRetentionApplyRequest(
      plan,
      4,
      answerRetentionConfirmation,
      "Reviewed old stored answers.",
    ),
  );
  assert.throws(() =>
    answerRetentionApplyRequest(
      plan,
      3,
      retentionConfirmation,
      "Reviewed old stored answers.",
    ),
  );
  assert.throws(() =>
    answerRetentionApplyRequest(plan, 3, "", "Reviewed old stored answers."),
  );
});
test("answer removal rejects missing previews and unreviewed reasons", () => {
  const plan = { id: "preview-1", status: "previewed", policy_version: 1 };
  assert.throws(() =>
    answerRetentionApplyRequest(
      { ...plan, id: "" },
      1,
      answerRetentionConfirmation,
      "Reviewed old stored answers.",
    ),
  );
  assert.throws(() =>
    answerRetentionApplyRequest(plan, 1, answerRetentionConfirmation, "short"),
  );
  assert.throws(() =>
    answerRetentionApplyRequest(
      plan,
      1,
      answerRetentionConfirmation,
      "Private\nreview reason",
    ),
  );
});
test("answer and signed-audit retention recoveries remain separately scoped", () => {
  const kinds = [
    "answer-retention-policy",
    "answer-retention-plan",
    "audit-retention-policy",
    "audit-retention-plan",
  ] as const;
  assert.equal(
    new Set(
      kinds.map((kind) => liveIntentScope(kind, "org", "owner", "staging")),
    ).size,
    4,
  );
  assert.notEqual(
    liveIntentScope(kinds[0], "org", "owner", "staging"),
    liveIntentScope(kinds[0], "other", "owner", "staging"),
  );
  assert.notEqual(
    liveIntentScope(kinds[1], "org", "owner", "staging"),
    liveIntentScope(kinds[1], "org", "owner", "development"),
  );
});
