type RecordRow = Record<string, any>;

// Search the visible business fields and stable references, not private audit payloads.
export function matchesAction(row: RecordRow, query: string, agentName = "") {
  const action = row.action || row;
  const args = action.envelope?.arguments || {};
  const text = [
    row.id,
    `APR-${row.id}`,
    action.id,
    `ACT-${action.id}`,
    action.external_ref,
    action.status,
    row.status,
    action.decision,
    action.envelope?.action,
    args.supplier_id,
    args.amount,
    args.currency,
    args.purpose,
    agentName,
  ]
    .filter(Boolean)
    .join(" ")
    .toLocaleLowerCase();
  return query
    .trim()
    .toLocaleLowerCase()
    .split(/\s+/)
    .every((word) => text.includes(word));
}

export function evidenceTone(event: string, detail: RecordRow = {}) {
  if (event === "execution.reconciled")
    return detail.status === "verified" ? "verified" : "uncertain";
  if (event === "execution.verified") return "verified";
  if (
    [
      "policy.deny",
      "approval.rejected",
      "execution.failed",
      "execution.blocked",
    ].includes(event)
  )
    return "blocked";
  if (
    [
      "execution.outcome_unknown",
      "execution.lease_expired",
      "execution.late_result_ignored",
    ].includes(event)
  )
    return "uncertain";
  if (
    [
      "policy.require_approval",
      "approval.required",
      "approval.expired",
    ].includes(event)
  )
    return "pending";
  // Approval and dispatch are recorded steps, not proof of a business effect.
  return "recorded";
}
