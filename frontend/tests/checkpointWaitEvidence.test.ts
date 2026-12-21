import test from "node:test";
import assert from "node:assert/strict";
import { validCheckpointWaitEvidence } from "../src/checkpointWaitEvidence.ts";

const wait = () => ({
  delay_seconds: 60,
  started_at_utc: "2026-12-21T06:00:00.123456Z",
  resume_at_utc: "2026-12-21T06:01:00.123456Z",
  completed_at_utc: null as string | null,
});
test("recorded wait accepts pending, paused-run and cancelled checkpoint snapshots", () => {
  for (const status of ["pending", "failed", "cancelled"])
    assert.equal(validCheckpointWaitEvidence(wait(), status), true);
});
test("unstarted and skipped waits have no timestamps", () => {
  const unstarted = {...wait(), started_at_utc: null, resume_at_utc: null};
  for (const status of ["pending", "cancelled", "skipped"])
    assert.equal(validCheckpointWaitEvidence(unstarted, status), true);
  assert.equal(validCheckpointWaitEvidence(unstarted, "completed"), false);
  assert.equal(validCheckpointWaitEvidence(wait(), "skipped"), false);
});
test("completion must be at or after the deadline at microsecond precision", () => {
  const completed = {...wait(), completed_at_utc: "2026-12-21T06:01:00.123456Z"};
  assert.equal(validCheckpointWaitEvidence(completed, "completed"), true);
  completed.completed_at_utc = "2026-12-21T06:01:00.123455Z";
  assert.equal(validCheckpointWaitEvidence(completed, "completed"), false);
  assert.equal(validCheckpointWaitEvidence(wait(), "completed"), false);
});
test("partial, extended or contradictory timing data is rejected", () => {
  for (const value of [null, [], {}, {...wait(), raw: "private"}, {...wait(), resume_at_utc: null},
      {...wait(), started_at_utc: null}, {...wait(), completed_at_utc: wait().resume_at_utc}])
    assert.equal(validCheckpointWaitEvidence(value, "pending"), false);
});
test("bounds and strict whole-second delay are required", () => {
  for (const delay_seconds of [0, 3601, -1, true, "60", 1.5, Infinity])
    assert.equal(validCheckpointWaitEvidence({...wait(), delay_seconds}, "pending"), false);
});
test("UTC timestamps retain six fractional digits and exact delay consistency", () => {
  for (const resume_at_utc of ["2026-12-21T06:01:00.123457Z", "2026-12-21T06:01:00.123Z",
      "2026-02-30T06:01:00.123456Z", "2026-12-21T06:01:00.123456+00:00", "bad"])
    assert.equal(validCheckpointWaitEvidence({...wait(), resume_at_utc}, "pending"), false);
});
