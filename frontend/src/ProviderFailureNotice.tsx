import { providerFailure } from "./providerFailure";
export function ProviderFailureNotice({
  value,
  status,
}: {
  value: unknown;
  status: string;
}) {
  const diagnostic = providerFailure(value);
  if (!diagnostic || !["unknown", "reconciled"].includes(status)) return null;
  return (
    <div className="ops-alert" role="note">
      <strong>
        {diagnostic.label}
        {diagnostic.status !== null ? ` (HTTP ${diagnostic.status})` : ""}
      </strong>
      <p>
        {diagnostic.stage}. This category does not establish provider usage or
        authorize a retry.
      </p>
      <p>
        {status === "reconciled"
          ? "Original failure retained after operator usage reconciliation. No provider request was replayed."
          : "Outcome remains uncertain. Keep the original intent; an owner must review usage before reconciliation. No automatic retry or fallback is performed."}
      </p>
    </div>
  );
}
