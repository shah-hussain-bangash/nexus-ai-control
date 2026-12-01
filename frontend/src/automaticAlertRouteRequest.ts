export function automaticAlertRouteRequest(
  version: number,
  monitor: { version: number; enabled: boolean },
  delivery: { version: number; enabled: boolean },
  enabled: boolean,
  note: string,
) {
  if (
    ![version, monitor.version, delivery.version].every(
      (v) => Number.isSafeInteger(v) && v >= 0,
    ) ||
    typeof enabled !== "boolean"
  )
    throw Error("Reload the current route, monitor and delivery policies.");
  if (
    enabled &&
    (!monitor.enabled ||
      !delivery.enabled ||
      !monitor.version ||
      !delivery.version)
  )
    throw Error(
      "Enable and review both the monitor and delivery policies first.",
    );
  if (
    note.trim().length < 10 ||
    note.length > 500 ||
    /[\u0000-\u001f\u007f]/.test(note)
  )
    throw Error("Use a visible 10–500 character review reason.");
  return {
    expected_version: version,
    expected_monitor_version: monitor.version,
    expected_delivery_version: delivery.version,
    enabled,
    note: note.trim(),
  };
}
