import { test } from "node:test";
import assert from "node:assert/strict";
import { consoleRoute, UNKNOWN_OUTCOMES_ROUTE, PENDING_REVIEWS_ROUTE } from "../src/consoleRoute.ts";

test("attention shortcut opens the unknown-outcome ledger", () => {
  assert.deepEqual(consoleRoute("#" + UNKNOWN_OUTCOMES_ROUTE), { page: "executions", actionStatus: "outcome_unknown", approvalStatus: "all" });
  assert.deepEqual(consoleRoute("#executions?status=outcome%5Funknown"), { page: "executions", actionStatus: "outcome_unknown", approvalStatus: "all" });
});
test("ordinary navigation keeps all outcomes and the default overview", () => {
  assert.deepEqual(consoleRoute(""), { page: "overview", actionStatus: "all", approvalStatus: "all" });
  assert.deepEqual(consoleRoute("#executions"), { page: "executions", actionStatus: "all", approvalStatus: "all" });
  assert.deepEqual(consoleRoute("#approvals?status=outcome_unknown"), { page: "approvals", actionStatus: "all", approvalStatus: "all" });
});
test("unrecognized and duplicate shortcut statuses are not sent to history", () => {
  for (const query of ["status=failed", "status=", "status=outcome_unknown&status=all", "status=all&status=outcome_unknown", "status=%27%20OR%201=1"]) {
    assert.deepEqual(consoleRoute("#executions?" + query), { page: "executions", actionStatus: "all", approvalStatus: "all" });
  }
});

test("review shortcut seeds pending only on the approvals page", () => {
  assert.deepEqual(consoleRoute("#" + PENDING_REVIEWS_ROUTE), { page: "approvals", actionStatus: "all", approvalStatus: "pending" });
  assert.deepEqual(consoleRoute("#approvals?status=%70ending"), { page: "approvals", actionStatus: "all", approvalStatus: "pending" });
  assert.deepEqual(consoleRoute("#executions?status=pending"), { page: "executions", actionStatus: "all", approvalStatus: "all" });
});
test("duplicate or unsupported review shortcuts keep the full review history", () => {
  for (const query of ["status=pending&status=all", "status=all&status=pending", "status=approved", "status="]) {
    assert.deepEqual(consoleRoute("#approvals?" + query), { page: "approvals", actionStatus: "all", approvalStatus: "all" });
  }
});
