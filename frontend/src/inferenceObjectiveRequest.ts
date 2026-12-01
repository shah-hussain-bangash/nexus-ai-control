export function objectivePercentToBps(value: string) {
  if (!/^\d{1,3}(?:\.\d{1,2})?$/.test(value))
    throw Error("Use a percentage with at most two decimal places.");
  const [whole, fractional = ""] = value.split(".");
  const bps = Number(whole) * 100 + Number(fractional.padEnd(2, "0"));
  if (bps < 1 || bps > 10000)
    throw Error("Choose a target from 0.01% to 100%.");
  return bps;
}
export function inferenceObjectiveRequest(
  version: number,
  enabled: boolean,
  windowDays: number,
  minimumCalls: number,
  completionBps: number,
  timelyBps: number,
  durationMs: number,
  note: string,
) {
  for (const [value, minimum, maximum] of [
    [version, 0, Number.MAX_SAFE_INTEGER],
    [windowDays, 1, 30],
    [minimumCalls, 1, 1000000],
    [completionBps, 1, 10000],
    [timelyBps, 1, 10000],
    [durationMs, 1, 300000],
  ])
    if (!Number.isSafeInteger(value) || value < minimum || value > maximum)
      throw Error(
        "Use whole-number policy values within the displayed limits.",
      );
  if (typeof enabled !== "boolean")
    throw Error("Review whether the objectives should be enabled.");
  if (
    note.trim().length < 10 ||
    note.length > 500 ||
    /[\u0000-\u001f\u007f]/.test(note)
  )
    throw Error("Use a visible 10–500 character reason.");
  return {
    expected_version: version,
    enabled,
    window_days: windowDays,
    minimum_calls: minimumCalls,
    completion_target_bps: completionBps,
    timely_target_bps: timelyBps,
    duration_threshold_ms: durationMs,
    note: note.trim(),
  };
}
