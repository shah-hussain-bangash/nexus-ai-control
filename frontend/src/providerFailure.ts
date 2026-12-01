const labels = {
  timeout: "Transport timeout",
  transport_error: "Transport or protocol error",
  access_rejected: "Upstream rejected access",
  rate_limited: "Upstream rate limit",
  upstream_server_error: "Upstream server error",
  redirect_rejected: "Redirect rejected",
  http_non_success: "Unexpected HTTP status",
  response_invalid: "Invalid response or usage data",
  response_limit: "Response exceeded its size limit",
  deadline_exceeded: "Response exceeded its deadline",
  response_boundary: "Response size, shape or deadline check failed",
  local_model_rejected: "Local weight metadata rejected",
  unclassified: "Failure category unavailable",
} as const;
const stages = {
  completion: "Completion response",
  local_metadata: "Local model metadata",
  adapter: "Adapter stage not isolated",
} as const;
export function providerFailure(value: unknown) {
  if (!value || typeof value !== "object") return null;
  const row = value as Record<string, unknown>;
  if (
    typeof row.category !== "string" ||
    !Object.hasOwn(labels, row.category) ||
    typeof row.stage !== "string" ||
    !Object.hasOwn(stages, row.stage) ||
    !(
      row.http_status === null ||
      (typeof row.http_status === "number" &&
        Number.isInteger(row.http_status) &&
        row.http_status >= 100 &&
        row.http_status <= 599)
    )
  )
    return null;
  return {
    label: labels[row.category as keyof typeof labels],
    stage: stages[row.stage as keyof typeof stages],
    status: row.http_status as number | null,
  };
}
