const reviewChanged = new Set([
  "PROPOSAL_CHANGED",
    "PROPOSAL_EVIDENCE_CHANGED",
  "PROPOSAL_SOURCE_UNAVAILABLE",
  "PROPOSAL_AGENT_INACTIVE",
  "PROPOSAL_TOOL_UNAVAILABLE",
]);

export function proposalNeedsFreshReview(error: unknown): boolean {
  if (!error || typeof error !== "object") return false;
  const value = error as { status?: unknown; code?: unknown };
  return (
    value.status === 409 &&
    typeof value.code === "string" &&
    reviewChanged.has(value.code)
  );
}
