import type { procurementRun } from "./liveRequests";

export function withCheckpointDelay(
  body: ReturnType<typeof procurementRun>,
  enabled: boolean,
  value: string,
) {
  if (!enabled) return body;
  if (!/^\d+$/.test(value)) throw Error("Enter a whole-number checkpoint wait from 1 to 3600 seconds.");
  const seconds = Number(value);
  if (!Number.isSafeInteger(seconds) || seconds < 1 || seconds > 3600)
    throw Error("Enter a whole-number checkpoint wait from 1 to 3600 seconds.");
  if (body.steps.length < 2 || body.steps[0]?.kind !== "checkpoint")
    throw Error("A timed run must begin with a checkpoint.");
  return {
    ...body,
    steps: [{ ...body.steps[0], delay_seconds: seconds }, ...body.steps.slice(1)],
  };
}

export type TimedRun = {
  status?: string;
  cursor?: number;
  next_checkpoint_at?: unknown;
  steps?: { kind?: string; status?: string }[];
};

export function checkpointTiming(run: TimedRun, nowMs = Date.now()) {
  if (!["queued", "processing", "paused"].includes(run.status || "") ||
      !Number.isSafeInteger(run.cursor) || (run.cursor ?? -1) < 0 ||
      !Number.isFinite(nowMs)) return null;
  const step = run.steps?.[run.cursor!];
  const deadline = run.next_checkpoint_at;
  if (step?.kind !== "checkpoint" || step.status !== "pending" ||
      typeof deadline !== "number" || !Number.isFinite(deadline) || deadline <= 0)
    return null;
  const date = new Date(deadline * 1000);
  if (!Number.isFinite(date.getTime())) return null;
  const remaining = Math.max(0, Math.ceil((date.getTime() - nowMs) / 1000));
  const paused = run.status === "paused";
  return {
    deadline: date.toISOString(),
    remaining,
    heading: paused ? "Paused at timed checkpoint" :
      remaining > 0 ? "Waiting at timed checkpoint" : "Checkpoint time reached",
    notice: paused
      ? "The deadline stays the same while paused. Resume checks current permissions."
      : remaining > 0
        ? "The run will wait here before continuing."
        : "The worker must confirm this checkpoint before the run continues.",
  };
}
