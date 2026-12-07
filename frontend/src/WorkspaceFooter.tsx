import { ShieldCheck } from "lucide-react";
import { version } from "../package.json";
import "./workspaceFooter.css";

export function WorkspaceFooter({ overviewUpdated, overviewRefreshFailed = false }: { overviewUpdated: unknown; overviewRefreshFailed?: boolean }) {
  const snapshot = typeof overviewUpdated === "number" &&
    Number.isFinite(overviewUpdated) && overviewUpdated > 0
      ? new Date(overviewUpdated * 1000) : null;
  const valid = snapshot && Number.isFinite(snapshot.getTime());
  return (
    <footer className="content-footer">
      <span>
        <ShieldCheck size={14} />
        NEXUS AI Control · Governed actions. Verifiable outcomes.
      </span>
      <span className="workspace-footer-meta">
        <span>
          {valid ? <>Overview snapshot <time dateTime={snapshot.toISOString()}>{snapshot.toLocaleString()}</time>{overviewRefreshFailed && " (refresh failed)"}</>
            : "Overview snapshot unavailable"}
        </span>
        <span>Console v{version}</span>
      </span>
    </footer>
  );
}
