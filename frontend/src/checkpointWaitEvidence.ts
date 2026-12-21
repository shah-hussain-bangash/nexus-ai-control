export type CheckpointWaitEvidence = {
  delay_seconds: number;
  started_at_utc: string | null;
  resume_at_utc: string | null;
  completed_at_utc: string | null;
};

function microseconds(value: unknown): bigint | null {
  if (typeof value !== "string" ||
      !/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}Z$/.test(value)) return null;
  const milliseconds = Date.parse(value);
  if (!Number.isFinite(milliseconds) ||
      new Date(milliseconds).toISOString() !== value.slice(0, 23) + "Z") return null;
  return BigInt(milliseconds) * 1000n + BigInt(value.slice(23, 26));
}

export function validCheckpointWaitEvidence(value: unknown, status: string) {
  if (!["pending", "completed", "cancelled", "failed", "skipped"].includes(status) ||
      !value || typeof value !== "object" || Array.isArray(value)) return false;
  const wait = value as CheckpointWaitEvidence;
  if (Object.keys(wait).sort().join(",") !==
      "completed_at_utc,delay_seconds,resume_at_utc,started_at_utc" ||
      !Number.isSafeInteger(wait.delay_seconds) ||
      wait.delay_seconds < 1 || wait.delay_seconds > 3600) return false;
  if (wait.started_at_utc === null)
    return wait.resume_at_utc === null && wait.completed_at_utc === null && status !== "completed";
  const start = microseconds(wait.started_at_utc);
  const deadline = microseconds(wait.resume_at_utc);
  if (status === "skipped" || start === null || start < 0n || deadline === null ||
      deadline - start !== BigInt(wait.delay_seconds) * 1000000n) return false;
  if (status !== "completed") return wait.completed_at_utc === null;
  const completed = microseconds(wait.completed_at_utc);
  return completed !== null && completed >= deadline;
}
