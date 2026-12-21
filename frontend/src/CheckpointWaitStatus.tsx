import { useEffect, useState } from "react";
import { checkpointTiming } from "./checkpointDelay";
import type { TimedRun } from "./checkpointDelay";

export function CheckpointWaitStatus({ run }: { run: TimedRun }) {
  const [now, setNow] = useState(() => Date.now());
  const timing = checkpointTiming(run, now);
  useEffect(() => {
    if (!checkpointTiming(run)) return;
    setNow(Date.now());
    const timer = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(timer);
  }, [run.status, run.cursor, run.next_checkpoint_at]);
  if (!timing) return null;
  const minutes = Math.floor(timing.remaining / 60);
  const seconds = timing.remaining % 60;
  return (
    <section className="checkpoint-wait" aria-label="Timed checkpoint">
      <h4>{timing.heading}</h4>
      <p role="status" aria-live="polite">{timing.notice}</p>
      <p>
        Due locally: <time dateTime={timing.deadline}>
          {new Date(timing.deadline).toLocaleString()}
        </time>
      </p>
      <strong className="checkpoint-remaining" aria-hidden="true">
        {timing.remaining > 0 ? (minutes ? minutes + "m " : "") + seconds + "s remaining" : "Awaiting worker confirmation"}
      </strong>
      <small>Local time estimate. The worker confirms progress and current permissions.</small>
    </section>
  );
}
