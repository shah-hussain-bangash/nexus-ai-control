export function operationalMonitorRequest(
  version: number,
  alertVersion: number,
  enabled: boolean,
  interval: number,
  note: string,
) {
  if (
    !Number.isSafeInteger(version) ||
    version < 0 ||
    !Number.isSafeInteger(alertVersion) ||
    alertVersion < 0
  )
    throw Error(
      "Reload the monitor and current alert thresholds before saving.",
    );
  if (
    typeof enabled !== "boolean" ||
    !Number.isInteger(interval) ||
    interval < 60 ||
    interval > 3600
  )
    throw Error("Choose an interval from 60 to 3600 whole seconds.");
  if (note.trim().length < 10 || note.length > 1000 || note.includes("\0"))
    throw Error("Include a review reason of 10–1000 characters.");
  return {
    expected_version: version,
    expected_alert_policy_version: alertVersion,
    enabled,
    interval_seconds: interval,
    note: note.trim(),
  };
}
