import { useState } from "react";
import { api } from "./api";
import { sessionContext, type ContextSnapshot } from "./sessionContext";
import {
  collectorStatus,
  collectorStateLabel,
  type CollectorStatus,
} from "./collectorStatus";
export function CollectorAccessStatus() {
  const [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  const [result, setResult] = useState<{
    value: CollectorStatus;
    snapshot: ContextSnapshot;
    checkedAt: number;
  } | null>(null);
  async function check() {
    const snapshot = sessionContext.capture();
    setBusy(true);
    setError("");
    setResult(null);
    try {
      const value = collectorStatus(
        await api("/v1/operational-metrics/collector-status"),
      );
      if (sessionContext.current(snapshot))
        setResult({ value, snapshot, checkedAt: Date.now() });
    } catch (e) {
      if (sessionContext.current(snapshot)) setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  const visible = result && sessionContext.current(result.snapshot);
  return (
    <div>
      <h3>Separate collector access</h3>
      <p>
        An operator can bind a dedicated collector credential to one workspace,
        environment and active owner. It does not use your browser session. This
        view cannot create or display a credential.
      </p>
      <button className="btn btn-outline" disabled={busy} onClick={check}>
        {busy ? "Checking binding…" : "Check collector binding"}
      </button>
      {error && (
        <p role="alert" className="ops-alert error">
          {error}
        </p>
      )}
      {visible && (
        <div>
          <p role="status">{collectorStateLabel[result.value.state]}</p>
          <p>
            Checked at {new Date(result.checkedAt).toISOString()}. Check again
            for the latest binding status.
          </p>
          {result.value.state === "authorized" && (
            <p>
              Credential source:{" "}
              {result.value.credential_source === "file"
                ? "Mounted file"
                : result.value.credential_source === "environment"
                  ? "Server environment"
                  : "Supplied at startup"}
              . Rotation requires an application restart.
            </p>
          )}
          <p>
            Collector endpoint: <code>{result.value.endpoint}</code>. Dedicated
            header: <code>{result.value.header}</code>. Collector requests must
            have no cookies, query selectors or browser context headers.
          </p>
          <p>{result.value.boundary}</p>
        </div>
      )}
    </div>
  );
}
