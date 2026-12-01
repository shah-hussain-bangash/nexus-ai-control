export function completionOutcome(value: unknown) {
  if (!value || typeof value !== "object") return null;
  const result = value as Record<string, unknown>;
  if (result.withheld || result.answer_removed) return null;
  if (result.response_state === "truncated")
    return {
      label: "Provider reported an output limit",
      detail:
        "This answer may be incomplete. No automatic continuation or retry was sent.",
    };
  if (result.response_state === "refused")
    return {
      label: "Provider supplied a structured refusal",
      detail:
        result.finish_reason === "length"
          ? "The provider also reported an output limit; refusal text may be incomplete. No automatic continuation was sent."
          : "This is a reported provider response, not an independent assessment of refusal quality.",
    };
  if (result.response_state === "filtered")
    return {
      label: "Provider reported content filtering",
      detail:
        "Response text was withheld. Recorded usage may still be charged. No automatic retry was sent.",
    };
  return null;
}
