import { test } from "node:test";
import assert from "node:assert/strict";
import { readWorkspace, workspaceResources } from "../src/workspaceRefresh.ts";

const valid = (path: string) => path.endsWith("overview") ? { actions: 3, pending: 1 } :
  path.endsWith("settings") ? { policy_engine: "reference" } :
  path.endsWith("operations") ? { checks: [], expired_sessions: 0, expired_exports: 0 } : [];

test("one failed source keeps healthy responses without exposing its error payload", async () => {
  const result = await readWorkspace(async path => {
    if (path.endsWith("operations")) throw new Error("private diagnostic text");
    return valid(path);
  });
  assert.deepEqual(result.failed, ["operations"]);
  assert.deepEqual(result.values.overview, { actions: 3, pending: 1 });
  assert.deepEqual(result.values.agents, []);
  assert.equal(Object.hasOwn(result.values, "operations"), false);
  assert.equal(JSON.stringify(result).includes("private diagnostic"), false);
});

test("a stalled read is aborted and cannot withhold healthy values or prevent a retry", async () => {
  let stalledSignal: AbortSignal | undefined;
  let finishLate!: (value: unknown) => void;
  const result = await readWorkspace((path, signal) => {
    if (path.endsWith("agents")) {
      stalledSignal = signal;
      return new Promise(resolve => { finishLate = resolve; });
    }
    return Promise.resolve(valid(path));
  }, 15);
  assert.equal(stalledSignal?.aborted, true);
  assert.deepEqual(result.failed, ["agents"]);
  assert.deepEqual(result.values.overview, { actions: 3, pending: 1 });
  finishLate([{ name: "late stale value" }]);
  await Promise.resolve();
  assert.equal(Object.hasOwn(result.values, "agents"), false);
  const recovered = await readWorkspace(async path => valid(path), 15);
  assert.deepEqual(recovered.failed, []);
  assert.deepEqual(recovered.values.agents, []);
});

test("fast reads release their deadline without later aborting their signals", async () => {
  const signals: AbortSignal[] = [];
  const result = await readWorkspace(async (path, signal) => {
    signals.push(signal);
    return valid(path);
  }, 15);
  await new Promise(resolve => setTimeout(resolve, 30));
  assert.equal(signals.length, workspaceResources.length);
  assert.equal(signals.some(signal => signal.aborted), false);
  assert.deepEqual(result.failed, []);
});
test("malformed collections and unusable overview counts are failures, not empty data", async () => {
  const result = await readWorkspace(async path => path.endsWith("agents") ? {} : path.endsWith("overview") ? {} : valid(path));
  assert.deepEqual(result.failed, ["overview", "agents"]);
  assert.equal(Object.hasOwn(result.values, "overview"), false);
  assert.equal(Object.hasOwn(result.values, "agents"), false);
  assert.deepEqual(result.values.tools, []);
});
test("all reads settle independently, including a synchronous reader error", async () => {
  const calls: string[] = [];
  const result = await readWorkspace(path => {
    calls.push(path);
    if (path.endsWith("policies")) throw new Error("synthetic synchronous failure");
    return Promise.resolve(valid(path));
  });
  assert.equal(calls.length, workspaceResources.length);
  assert.deepEqual(result.failed, ["policies"]);
  assert.equal(Object.keys(result.values).length, workspaceResources.length - 1);
});
