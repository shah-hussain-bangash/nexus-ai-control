export const answerRetentionConfirmation = "REMOVE REVIEWED INFERENCE ANSWERS";
export function answerRetentionApplyRequest(
  plan: { id: string; status: string; policy_version: number },
  version: number,
  confirmation: string,
  note: string,
) {
  if (!plan.id || !["previewed", "applied"].includes(plan.status))
    throw Error("Choose a saved answer-removal preview.");
  if (
    !Number.isSafeInteger(version) ||
    version < 1 ||
    (plan.status !== "applied" && plan.policy_version !== version)
  )
    throw Error("The policy changed. Create a fresh preview.");
  if (confirmation !== answerRetentionConfirmation)
    throw Error("Type the exact displayed confirmation.");
  if (
    note.trim().length < 10 ||
    note.length > 500 ||
    /[\u0000-\u001f\u007f]/.test(note)
  )
    throw Error("Use a visible 10–500 character review reason.");
  return { expected_version: version, confirmation, note: note.trim() };
}
