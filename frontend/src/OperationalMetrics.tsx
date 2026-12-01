import { useState } from "react";
import { api } from "./api";
import { sessionContext, type ContextSnapshot } from "./sessionContext";
import { verifyMetricsExport, type MetricsExport } from "./metricsExport";
import { CollectorAccessStatus } from "./CollectorAccessStatus";
export function OperationalMetrics() {
  const [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  const [sample, setSample] = useState<{
    value: MetricsExport;
    snapshot: ContextSnapshot;
  } | null>(null);
  async function preview() {
    const snapshot = sessionContext.capture();
    setBusy(true);
    setError("");
    setSample(null);
    try {
      if (!snapshot.context)
        throw Error("Refresh your workspace session before exporting metrics.");
      const value = await verifyMetricsExport(
        await api("/v1/operational-metrics/preview"),
        snapshot.context,
      );
      if (sessionContext.current(snapshot)) setSample({ value, snapshot });
    } catch (e) {
      if (sessionContext.current(snapshot)) setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  function download() {
    if (!sample || !sessionContext.current(sample.snapshot)) return;
    const value = sample.value;
    const url = URL.createObjectURL(
      new Blob([value.content], { type: value.content_type }),
    );
    const link = document.createElement("a");
    link.href = url;
    link.download = `nexus-operational-${value.scope.environment}-${Math.floor(value.sampled_at)}.prom`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  const visible = sample && sessionContext.current(sample.snapshot);
  return (
    <details className="ops-card">
      <summary>Operational metrics export</summary>
      <CollectorAccessStatus />
      <p>
        Export eight fixed Prometheus gauges for this workspace and environment.
        Counts describe recorded operating conditions; they do not prove process
        uptime or production readiness. No record text or credentials are
        included.
      </p>
      <p>
        Owner session access is required for{" "}
        <code>/v1/operational-metrics</code>. Dedicated collector access uses
        the separate binding shown above. This control does not start a
        collector, configure machine credentials or send metrics anywhere.
      </p>
      <button className="btn btn-outline" disabled={busy} onClick={preview}>
        {busy ? "Reading metrics…" : "Preview current metrics"}
      </button>
      {error && (
        <p className="ops-alert error" role="alert">
          {error}
        </p>
      )}
      {visible && (
        <div>
          <p>
            Environment: {sample.value.scope.environment} · Sampled:{" "}
            {new Date(sample.value.sampled_at * 1000).toISOString()} · Eight
            gauge families.
          </p>
          <pre className="live-document">{sample.value.content}</pre>
          <p>
            {sample.value.boundary} The checksum checks this file's contents; it
            is not a signature.
          </p>
          <button
            className="btn btn-primary"
            disabled={busy}
            onClick={download}
          >
            Download this snapshot
          </button>
        </div>
      )}
    </details>
  );
}
