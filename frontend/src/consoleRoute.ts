// Links seed an initial history status. Manual filters remain local to the view.
export const PENDING_REVIEWS_ROUTE = "approvals?status=pending";
export const UNKNOWN_OUTCOMES_ROUTE = "executions?status=outcome_unknown";

export function consoleRoute(hash: string) {
  const fragment = hash.replace(/^#/, "");
  const separator = fragment.indexOf("?");
  const page = (separator < 0 ? fragment : fragment.slice(0, separator)) || "overview";
  const params = new URLSearchParams(separator < 0 ? "" : fragment.slice(separator + 1));
  // Only the explicit attention shortcuts is supported. Duplicate/unknown
  // values never become API predicates or override another page's controls.
  const status = params.getAll("status");
  return {
    page,
    actionStatus: page === "executions" && status.length === 1 && status[0] === "outcome_unknown"
      ? "outcome_unknown" : "all",
    approvalStatus: page === "approvals" && status.length === 1 && status[0] === "pending"
      ? "pending" : "all",
  };
}
