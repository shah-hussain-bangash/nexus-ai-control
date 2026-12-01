export type CollectorStatus = {
  state: "disabled" | "not_bound_here" | "authorized" | "blocked";
  credential_source:
    "not_disclosed" | "environment" | "file" | "supplied_at_startup";
  endpoint: "/metrics/operational";
  header: "X-Nexus-Operational-Metrics-Token";
  boundary: string;
};
export function collectorStatus(value: unknown): CollectorStatus {
  const row = value as CollectorStatus;
  if (
    !row ||
    typeof row !== "object" ||
    Object.keys(row).some(
      (key) =>
        ![
          "state",
          "credential_source",
          "endpoint",
          "header",
          "boundary",
        ].includes(key),
    ) ||
    !["disabled", "not_bound_here", "authorized", "blocked"].includes(
      row.state,
    ) ||
    !["not_disclosed", "environment", "file", "supplied_at_startup"].includes(
      row.credential_source,
    ) ||
    row.endpoint !== "/metrics/operational" ||
    row.header !== "X-Nexus-Operational-Metrics-Token" ||
    typeof row.boundary !== "string" ||
    row.boundary.length > 1000
  )
    throw Error(
      "Collector status is unavailable or contains unexpected configuration details.",
    );
  return row;
}
export const collectorStateLabel = {
  disabled: "Disabled: no scoped collector credential configured",
  not_bound_here:
    "No collector binding for this selected workspace and environment",
  authorized:
    "Configured and authorized when checked; collector connection not tested",
  blocked: "Blocked: the configured owner's current access is unavailable",
};
