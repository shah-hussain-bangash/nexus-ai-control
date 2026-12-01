import { test } from "node:test";
import assert from "node:assert/strict";
import { verifyMetricsExport, metricNames } from "../src/metricsExport.ts";
const scope = { workspace_id: "org", environment: "staging" };
async function sample(override?: string) {
  const content =
    override ??
    metricNames
      .map(
        (name, i) =>
          `# HELP ${name} Test gauge.\n# TYPE ${name} gauge\n${name}{environment="staging"} ${i === 7 ? "1800000000.000" : "1"}\n`,
      )
      .join("");
  const hash = await crypto.subtle.digest(
    "SHA-256",
    new TextEncoder().encode(content),
  );
  const sha256 = Array.from(new Uint8Array(hash), (b) =>
    b.toString(16).padStart(2, "0"),
  ).join("");
  return {
    format: "prometheus-text-0.0.4",
    content_type: "text/plain; version=0.0.4; charset=utf-8",
    scope,
    sampled_at: 1800000000,
    content,
    sha256,
    metric_families: 8,
    boundary: "Unsigned sample only.",
  };
}
test("metrics preview checksum binds downloaded bytes to the selected context", async () => {
  const value = await sample();
  assert.equal(
    (await verifyMetricsExport(value, scope)).content,
    value.content,
  );
  await assert.rejects(
    verifyMetricsExport(
      { ...value, content: value.content + "tampered\n" },
      scope,
    ),
    /checksum/,
  );
  await assert.rejects(
    verifyMetricsExport(value, { ...scope, workspace_id: "other" }),
    /context/,
  );
  await assert.rejects(
    verifyMetricsExport(value, { ...scope, environment: "development" }),
    /context/,
  );
});
test("metrics download rejects invalid format, size and timestamps", async () => {
  const value = await sample();
  for (const patch of [
    { sampled_at: NaN },
    { sampled_at: Infinity },
    { sampled_at: 253402300800 },
    { format: "html" },
    { content: value.content.replaceAll("\n", "\r\n") },
    { content: "x".repeat(20000) },
    { metric_families: 9 },
    { sha256: "invalid" },
  ])
    await assert.rejects(verifyMetricsExport({ ...value, ...patch }, scope));
});

test("a recomputed checksum cannot hide wrong environment labels or unexpected series", async () => {
  const value = await sample();
  await assert.rejects(
    verifyMetricsExport(
      await sample(
        value.content.replaceAll(
          'environment="staging"',
          'environment="development"',
        ),
      ),
      scope,
    ),
    /label/,
  );
  await assert.rejects(
    verifyMetricsExport(
      await sample(value.content + "private_record_id 123\n"),
      scope,
    ),
    /series/,
  );
  await assert.rejects(
    verifyMetricsExport(
      await sample(value.content.replace(" gauge\n", " counter\n")),
      scope,
    ),
  );
});
