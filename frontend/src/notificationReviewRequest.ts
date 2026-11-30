export function notificationReviewRequest(
  notificationId: string,
  snapshot: string,
  version: number,
  outcome: string,
  reference: string,
  note: string,
) {
  if (
    !notificationId ||
    notificationId.length > 64 ||
    !/^[a-f0-9]{64}$/.test(snapshot) ||
    !Number.isSafeInteger(version) ||
    version < 0
  )
    throw Error(
      "Reload the transport receipt and current review before submitting.",
    );
  if (
    !["reported_received", "reported_not_received", "undetermined"].includes(
      outcome,
    )
  )
    throw Error("Select an owner-reported investigation outcome.");
  if (
    reference.trim().length < 3 ||
    reference.length > 200 ||
    /[\u0000-\u001f\u007f]/.test(reference)
  )
    throw Error("Use a visible reference label of 3–200 characters.");
  if (
    note.trim().length < 20 ||
    note.length > 1000 ||
    /[\u0000-\u001f\u007f]/.test(note)
  )
    throw Error("Use a visible investigation reason of 20–1000 characters.");
  return {
    notification_id: notificationId,
    expected_snapshot: snapshot,
    expected_review_version: version,
    outcome,
    reference: reference.trim(),
    note: note.trim(),
  };
}
