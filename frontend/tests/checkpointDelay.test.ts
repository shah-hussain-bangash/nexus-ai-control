import test from "node:test";
import assert from "node:assert/strict";
import { withCheckpointDelay, checkpointTiming } from "../src/checkpointDelay.ts";
import { procurementRun } from "../src/liveRequests.ts";
import { withSupplierCondition } from "../src/supplierCondition.ts";
import { scheduleRun } from "../src/runSchedule.ts";

const workflow = () => procurementRun("agent", "supplier", "purchase", "procurement", "SUP-DEMO-104", "12500.00", "Synthetic test");
test("disabled wait preserves exact legacy body", () => {
  const body = workflow();
  assert.equal(withCheckpointDelay(body, false, ""), body);
  assert.equal("delay_seconds" in body.steps[0], false);
});
test("wait accepts inclusive bounds without mutating or inserting steps", () => {
  for (const seconds of [1, 60, 3600]) {
    const body = workflow(), original = structuredClone(body);
    const delayed = withCheckpointDelay(body, true, String(seconds));
    assert.equal(delayed.steps[0].delay_seconds, seconds);
    assert.equal(delayed.steps.length, body.steps.length);
    assert.equal(delayed.steps[1], body.steps[1]);
    assert.deepEqual(body, original);
  }
});
test("wait rejects malformed, fractional and out of range values", () => {
  for (const value of ["", " ", "1.5", "1e2", "-1", "0", "3601", "NaN", "Infinity", " 60", "60 ", "9007199254740993"])
    assert.throws(() => withCheckpointDelay(workflow(), true, value), /whole-number/);
});
test("wait requires a first checkpoint", () => {
  const body = workflow();
  assert.throws(() => withCheckpointDelay({...body, steps: body.steps.slice(1)}, true, "60"), /begin/);
});
test("delay composes with supplier condition and scheduled start without changing approval steps", () => {
  const body = workflow();
  const conditioned = withSupplierCondition(body, "SUP-DEMO-104");
  const delayed = withCheckpointDelay(conditioned, true, "60");
  const scheduled = scheduleRun(delayed, "2026-12-22T13:00", new Date(2026, 11, 21, 13).getTime());
  assert.equal(scheduled.steps[2].condition.source_step, 1);
  assert.equal(scheduled.steps[3].kind, "approval");
  assert.deepEqual(scheduled.steps[4].request, body.steps[3].request);
  assert.equal(scheduled.steps[0].delay_seconds, 60);
  assert.ok(scheduled.start_at);
});
const waiting = () => ({status: "queued", cursor: 0, next_checkpoint_at: 2000, steps: [{kind: "checkpoint", status: "pending"}]});
test("pending checkpoint shows absolute deadline and rounded-up remaining time", () => {
  const timing = checkpointTiming(waiting(), 1999001)!;
  assert.equal(timing.deadline, "1970-01-01T00:33:20.000Z");
  assert.equal(timing.remaining, 1);
  assert.equal(timing.heading, "Waiting at timed checkpoint");
});
test("due time awaits worker confirmation and never becomes negative", () => {
  for (const now of [2000000, 3000000]) {
    const timing = checkpointTiming(waiting(), now)!;
    assert.equal(timing.remaining, 0);
    assert.equal(timing.heading, "Checkpoint time reached");
    assert.match(timing.notice, /worker must confirm/);
  }
});
test("paused checkpoint retains absolute deadline even after it is due", () => {
  const run = {...waiting(), status: "paused"};
  const before = structuredClone(run);
  const timing = checkpointTiming(run, 3000000)!;
  assert.equal(timing.heading, "Paused at timed checkpoint");
  assert.equal(timing.deadline, checkpointTiming(waiting(), 0)!.deadline);
  assert.deepEqual(run, before);
});
test("terminal runs and noncheckpoint or completed steps show no timer", () => {
  for (const status of ["cancelled", "completed", "failed", "waiting_review", "waiting_action"])
    assert.equal(checkpointTiming({...waiting(), status}, 0), null);
  for (const step of [{kind: "output", status: "pending"}, {kind: "checkpoint", status: "completed"}])
    assert.equal(checkpointTiming({...waiting(), steps: [step]}, 0), null);
});
test("malformed timestamps and cursors show no timer", () => {
  for (const next_checkpoint_at of [null, undefined, "2000", NaN, Infinity, -1, 0, 1e20])
    assert.equal(checkpointTiming({...waiting(), next_checkpoint_at}, 0), null);
  for (const cursor of [-1, 0.5, 1, NaN])
    assert.equal(checkpointTiming({...waiting(), cursor}, 0), null);
  assert.equal(checkpointTiming(waiting(), NaN), null);
});
