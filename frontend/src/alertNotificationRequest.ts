function reason(note: string) {
  if (
    note.trim().length < 10 ||
    note.length > 500 ||
    /[\u0000-\u001f\u007f]/.test(note)
  )
    throw Error("Use a visible 10–500 character review reason.");
  return note.trim();
}
export function alertNotificationPolicyRequest(
  version: number,
  enabled: boolean,
  binding: string,
  note: string,
) {
  if (
    !Number.isSafeInteger(version) ||
    version < 0 ||
    typeof enabled !== "boolean"
  )
    throw Error("Reload the current delivery configuration.");
  if (enabled && !/^[a-f0-9]{64}$/.test(binding))
    throw Error("An operator must provision the exact scoped receiver first.");
  return {
    expected_version: version,
    enabled,
    expected_destination_binding: enabled ? binding : "",
    note: reason(note),
  };
}
export function alertNotificationSendRequest(
  version: number,
  sample: { id: string; status: string; stale_policy: boolean },
  note: string,
) {
  if (
    !Number.isSafeInteger(version) ||
    version < 1 ||
    !sample.id ||
    sample.status !== "firing" ||
    sample.stale_policy
  )
    throw Error("Choose a saved firing check from the current alert policy.");
  return {
    expected_version: version,
    sample_id: sample.id,
    note: reason(note),
  };
}
