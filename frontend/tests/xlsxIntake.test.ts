import { test } from "node:test";
import assert from "node:assert/strict";
import { queuedFileMetadata, intakeMetadata } from "../src/liveRequests.ts";

test("XLSX is admitted only through bounded queued extraction", () => {
  for (const name of ["sensors.xlsx", "حساس.XLSX"]) {
    assert.deepEqual(queuedFileMetadata({ name, size: 1048576 }), {
      filename: name,
      bytes: 1048576,
    });
    assert.throws(() => intakeMetadata({ name, size: 100 }));
  }
});
test("XLSX selection rejects paths, macro formats and oversized source bytes", () => {
  for (const file of [
    { name: "../sensors.xlsx", size: 100 },
    { name: "C:\\sensors.xlsx", size: 100 },
    { name: "sensors.xlsm", size: 100 },
    { name: "sensors.xls", size: 100 },
    { name: "sensors.xlsx", size: 1048577 },
    { name: "sensors.xlsx", size: 0 },
  ])
    assert.throws(() => queuedFileMetadata(file));
});
