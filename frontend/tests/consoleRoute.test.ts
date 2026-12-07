import { test } from "node:test";
import assert from "node:assert/strict";
import { consoleRoute, UNKNOWN_OUTCOMES_ROUTE } from "../src/consoleRoute.ts";

test("attention shortcut opens the unknown-outcome ledger", () => {
  assert.deepEqual(consoleRoute("#" + UNKNOWN_OUTCOMES_ROUTE), { page: "executions", actionStatus: "outcome_unknown" });
  assert.deepEqual(consoleRoute("#executions?status=outcome%5Funknown"), { page: "executions", actionStatus: "outcome_unknown" });
});
test("ordinary navigation keeps all outcomes and the default overview", () => {
  assert.deepEqual(consoleRoute(""), { page: "overview", actionStatus: "all" });
  assert.deepEqual(consoleRoute("#executions"), { page: "executions", actionStatus: "all" });
  assert.deepEqual(consoleRoute("#approvals?status=outcome_unknown"), { page: "approvals", actionStatus: "all" });
});
test("unrecognized and duplicate shortcut statuses are not sent to history", () => {
  for (const query of ["status=failed", "status=", "status=outcome_unknown&status=all", "status=all&status=outcome_unknown", "status=%27%20OR%201=1"]) {
    assert.deepEqual(consoleRoute("#executions?" + query), { page: "executions", actionStatus: "all" });
  }
});
