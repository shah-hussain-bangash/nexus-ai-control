export type MetricsExport = {
  format: "prometheus-text-0.0.4";
  content_type: string;
  scope: { workspace_id: string; environment: string };
  sampled_at: number;
  content: string;
  sha256: string;
  metric_families: number;
  boundary: string;
};
export const metricNames = [
  "nexus_oldest_queued_action_age_seconds",
  "nexus_unknown_action_count",
  "nexus_unknown_inference_count",
  "nexus_overdue_pending_inference_count",
  "nexus_expired_ingestion_lease_count",
  "nexus_expired_index_build_lease_count",
  "nexus_expired_agent_run_lease_count",
  "nexus_due_queued_agent_run_count",
  "nexus_operational_sample_timestamp_seconds",
] as const;
export async function verifyMetricsExport(
  value: unknown,
  expected: { workspace_id: string; environment: string },
): Promise<MetricsExport> {
  const row = value as MetricsExport;
  if (
    !row ||
    row.format !== "prometheus-text-0.0.4" ||
    row.content_type !== "text/plain; version=0.0.4; charset=utf-8" ||
    row.scope?.workspace_id !== expected.workspace_id ||
    row.scope?.environment !== expected.environment ||
    !/^[a-z][a-z0-9-]{1,31}$/.test(expected.environment) ||
    typeof row.sampled_at !== "number" ||
    !Number.isFinite(row.sampled_at) ||
    row.sampled_at < 0 ||
    row.sampled_at > 253402300799 ||
    typeof row.content !== "string" ||
    !row.content.startsWith("# HELP nexus_") ||
    !row.content.endsWith("\n") ||
    row.content.includes("\r") ||
    new TextEncoder().encode(row.content).length > 16384 ||
    typeof row.sha256 !== "string" ||
    !/^[a-f0-9]{64}$/.test(row.sha256) ||
    row.metric_families !== metricNames.length ||
    typeof row.boundary !== "string" ||
    row.boundary.length > 1000
  )
    throw Error(
      "The metrics export is invalid or belongs to another workspace context.",
    );
  const hash = await crypto.subtle.digest(
    "SHA-256",
    new TextEncoder().encode(row.content),
  );
  const actual = Array.from(new Uint8Array(hash), (b) =>
    b.toString(16).padStart(2, "0"),
  ).join("");
  if (actual !== row.sha256)
    throw Error("Metrics content checksum did not match. Refresh the preview.");
  const lines = row.content.slice(0, -1).split("\n");
  if (lines.length !== metricNames.length * 3)
    throw Error("Unexpected metric series in the export.");
  metricNames.forEach((name, i) => {
    const prefix = `${name}{environment="${expected.environment}"} `;
    if (
      !lines[i * 3].startsWith(`# HELP ${name} `) ||
      lines[i * 3 + 1] !== `# TYPE ${name} gauge` ||
      !lines[i * 3 + 2].startsWith(prefix)
    )
      throw Error(
        "The metrics series or environment label did not match the preview.",
      );
    const value = lines[i * 3 + 2].slice(prefix.length);
    if (i === metricNames.length - 1) {
      if (
        !/^[0-9]+\.[0-9]{3}$/.test(value) ||
        Math.abs(Number(value) - row.sampled_at) > 0.001
      )
        throw Error("The metric timestamp did not match the preview.");
    } else if (!/^[0-9]+$/.test(value) || BigInt(value) > 9223372036854775807n)
      throw Error("Invalid operational gauge count.");
  });
  return row;
}
