import {
  clearRecovery,
  acknowledgeRecovery,
  requestFingerprint,
  prepareRecovery,
} from "./inferenceRecovery.ts";
import { recoveryContextParts } from "./recoveryContext.ts";
type Store = Pick<Storage, "getItem" | "setItem" | "removeItem">;
export function liveIntentScope(
  kind:
    | "run"
    | "reference-handoff"
    | "reference-publication"
    | "reference-withdrawal"
    | "plan-proposal"
    | "answer-review"
    | "policy-promotion"
    | "document"
    | "document-update"
    | "retrieval-check"
    | "intake"
    | "hybrid-search"
    | "neural-index-build"
    | "index-build-job"
    | "index-collection"
    | "indexed-search"
    | "local-rerank"
    | "indexed-review"
    | "billing-review"
    | "model-spend-policy"
    | "model-uncertainty-policy"
    | "model-cost-groups"
    | "answer-retention-policy"
    | "answer-retention-plan"
    | "audit-retention-policy"
    | "audit-retention-plan"
    | "signed-audit"
    | "inference-objective-policy"
    | "inference-objective-sample"
    | "notification-outcome-review"
    | "automatic-alert-route"
    | "alert-notification-policy"
    | "alert-notification"
    | "ops-monitor-policy"
    | "ops-alert-policy"
    | "ops-alert-sample"
    | "member-identity"
    | "member"
    | "asset-copy"
    | "connector-check",
  org: string,
  user: string,
  environment: string,
) {
  const parts = recoveryContextParts(org, user, environment);
  // Provisioning is a workspace-wide operation, rather than a runtime action.
  return kind === "member-identity"
    ? "nexus.live.member-identity.v1:" + parts.slice(0, 2).join(":")
    : kind === "member"
      ? "nexus.live.member.v1:" + parts.slice(0, 2).join(":")
      : "nexus.live." + kind + ".v2:" + parts.join(":");
}
export async function sendLiveIntent<T extends { id: string; status: string }>(
  storage: Store,
  scope: string,
  body: unknown,
  send: (key: string) => Promise<T>,
  makeKey = () => crypto.randomUUID() as string,
) {
  const fingerprint = await requestFingerprint(body);
  const record = prepareRecovery(storage, scope, fingerprint, null, makeKey);
  let result: T;
  try {
    result = await send(record.key);
  } catch (e) {
    const status = Number((e as { status?: number }).status);
    if (
      (status >= 400 && status < 500 && status !== 409) ||
      (status === 409 &&
        [
          "STALE_VERSION",
          "POLICY_PROMOTION_CHANGED",
          "POLICY_PROMOTION_TARGET_BUSY",
          "POLICY_PROMOTION_POLICY_UNAVAILABLE",
          "POLICY_PROMOTION_INVALID_LIMITS",
          "POLICY_PROMOTION_CHECK_FAILED",
          "POLICY_PROMOTION_CONFIRMATION",
          "POLICY_PROMOTION_CANCELLED",
          "ANSWER_REVIEW_SOURCE_UNAVAILABLE",
          "ANSWER_REVIEW_SOURCE_CHANGED",
          "ANSWER_REVIEW_INTENT_CANCELLED",
          "PROPOSAL_CHANGED",
          "REFERENCE_EVIDENCE_CHANGED",
          "REFERENCE_TOOL_UNAVAILABLE",
          "REFERENCE_INTENT_CANCELLED",
    "PROPOSAL_EVIDENCE_CHANGED",
          "PROPOSAL_CONFIRMATION",
          "PROPOSAL_SOURCE_UNAVAILABLE",
          "PROPOSAL_AGENT_INACTIVE",
          "PROPOSAL_TOOL_UNAVAILABLE",
          "SPEND_MODEL_CHANGED",
          "UNCERTAINTY_MODEL_CHANGED",
          "COST_GROUP_MODEL_CHANGED",
          "MONITOR_ALERT_POLICY_CHANGED",
          "NOTIFICATION_REVIEW_SOURCE_CHANGED",
          "NOTIFICATION_REVIEW_UNAVAILABLE",
          "ALERT_ROUTE_DEPENDENCY_CHANGED",
          "NOTIFICATION_DESTINATION_CHANGED",
          "NOTIFICATION_SAMPLE_STALE",
          "NOTIFICATION_SAMPLE_ALREADY_SENT",
          "NOTIFICATION_DISABLED",
          "IDENTITY_ISSUER_CHANGED",
          "AUDIT_SIGNING_KEY_CHANGED",
          "SOURCE_CHANGED",
          "RERANK_QUERY_DIFFERENT",
          "RERANK_QUERY_UNAVAILABLE",
          "RERANK_SEARCH_UNSUPPORTED",
          "RERANK_SEARCH_STALE",
          "INDEX_INVALIDATED",
          "INDEX_BUILD_ACTIVE",
          "INDEX_REVIEW_SEARCH_UNSUPPORTED",
          "INDEX_REVIEW_SEARCH_STALE",
          "INDEX_SOURCE_CHANGED",
          "INDEX_MODEL_CHANGED",
          "INDEX_DIMENSIONS_DIFFERENT",
          "INDEX_INTEGRITY_FAILED",
          "ACCOUNT_UNAVAILABLE",
          "OWNER_PROTECTED",
        ].includes((e as { code?: string }).code || ""))
    )
      clearRecovery(storage, scope, record);
    throw e;
  }
  acknowledgeRecovery(storage, scope, record, result);
  return result;
}
