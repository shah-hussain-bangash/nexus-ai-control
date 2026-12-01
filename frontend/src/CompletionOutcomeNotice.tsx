import { completionOutcome } from "./completionOutcome";
export function CompletionOutcomeNotice({
  result,
  status,
}: {
  result: unknown;
  status: string;
}) {
  const notice = status === "completed" ? completionOutcome(result) : null;
  if (!notice) return null;
  return (
    <div className="ops-alert" role="note">
      <strong>{notice.label}</strong>
      <p>{notice.detail}</p>
    </div>
  );
}
