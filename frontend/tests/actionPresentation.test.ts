import { test } from "node:test";
import assert from "node:assert/strict";
import { evidenceTone, matchesAction } from "../src/actionPresentation.ts";

test("failure, uncertainty and reconciliation never imply a verified effect", () => {
  for (const event of [
    "execution.failed",
    "execution.blocked",
    "approval.rejected",
    "policy.deny",
  ])
    assert.equal(evidenceTone(event), "blocked");
  for (const event of [
    "execution.outcome_unknown",
    "execution.lease_expired",
    "execution.late_result_ignored",
  ])
    assert.equal(evidenceTone(event), "uncertain");
  assert.equal(
    evidenceTone("execution.reconciled", { status: "outcome_unknown" }),
    "uncertain",
  );
  assert.equal(evidenceTone("execution.reconciled"), "uncertain");
  assert.equal(
    evidenceTone("execution.reconciled", { status: "verified" }),
    "verified",
  );
  assert.equal(evidenceTone("execution.verified"), "verified");
  for (const event of [
    "approval.approved",
    "execution.started",
    "future.event",
  ])
    assert.equal(evidenceTone(event), "recorded");
});

test("approval search keeps stable references, Arabic and business fields searchable", () => {
  const action = {
    id: "abc12345-long",
    envelope: {
      arguments: {
        supplier_id: "SUP-DEMO-104",
        purpose: "شراء أجهزة",
        amount: "12500.00",
      },
    },
  };
  const approval = { id: "review123-long", status: "pending", action };
  assert.equal(matchesAction(approval, " ACT-ABC12345  SUP-DEMO "), true);
  assert.equal(matchesAction(approval, "APR-review123 أجهزة"), true);
  assert.equal(
    matchesAction(approval, "Procurement 12500", "Procurement Atlas"),
    true,
  );
  assert.equal(matchesAction(approval, "verified"), false);
  assert.equal(matchesAction(action, ""), true);
});
