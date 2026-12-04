import { ArrowUpRight, ShieldCheck } from "lucide-react";
import "./productionStatus.css";

const available = [
  ["Local AI inference", "Run the configured local Ollama model through the governed model gateway.", "models"],
  ["Document library", "Upload, index and search authorized documents with versioned source records.", "documents"],
  ["Document-backed answers", "Include authorized excerpts in model requests and inspect source citations.", "models"],
  ["Access controls", "Manage local members, roles, sessions and environment access.", "settings"],
  ["Governed execution", "Use policy checks, human approvals and durable execution records.", "agentRuns"],
  ["Audit and usage records", "Inspect recorded activity and usage. Immutable archives and invoice reconciliation remain open.", "audit"],
  ["Synthetic recovery exercises", "Inspect readiness and recovery evidence from disposable synthetic tests.", "operations"],
];

const remaining: { title: string; description: string; category: "Development" | "Operational setup" | "Acceptance testing"; status?: string }[] = [
  { title: "Existing-workspace upgrade review", category: "Operational setup", status: "Per workspace", description: "Check an existing workspace's source and schema before applying an update. Preserve accounts and records, test a separate restored copy, and record the upgrade outcome in that workspace's acceptance evidence." },
  { title: "Customer integrations", category: "Development", description: "Map an approved real business system and validate purchasing, duplicate prevention, tenant isolation and recovery. Current execution uses synthetic systems." },
  { title: "Autonomous agents", category: "Development", description: "If required for the selected pilot, add autonomous model planning and evaluate generated plans and real customer workflows. Bounded governed workflows already exist." },
  { title: "Document ingestion & OCR", category: "Development", description: "Extend file-format support where required and assess representative OCR quality. Validate the selected intake scope in its target environment." },
  { title: "Advanced retrieval & document permissions", category: "Development", description: "Adopt the approved source's optional neural indexing and reranking controls, then assess larger corpora and bilingual relevance. Source permission federation remains open." },
  { title: "Answer quality", category: "Acceptance testing", description: "Evaluate representative English and Arabic accuracy, grounding, citations, unsupported-question refusals, malicious-document handling and reviewer agreement." },
  { title: "Provider resilience", category: "Acceptance testing", description: "Accept live model-provider behavior and model-specific failures. Add streaming or fallback only where the selected workflow requires them." },
  { title: "Cost governance", category: "Development", description: "Complete provider-verified invoice reconciliation, broader provider-account aggregation and retention policies. Recorded usage controls do not verify provider billing." },
  { title: "Identity lifecycle", category: "Development", description: "Complete automated identity-provider provisioning and offboarding, workload federation and live MFA acceptance." },
  { title: "Workspace lifecycle", category: "Development", description: "Extend reviewed configuration promotion and validate pilot environment and membership lifecycle operations." },
  { title: "Secrets & network security", category: "Operational setup", description: "Establish managed-secret custody and rotation, reviewed HTTPS/private networking and enforced outbound restrictions in the selected deployment." },
  { title: "Monitoring & alerts", category: "Operational setup", description: "Connect external metrics, logs and traces; supervise background services; verify real alert delivery, response ownership and representative service objectives." },
  { title: "Audit protection", category: "Operational setup", description: "Accept signing-key trust and custody, immutable off-host archives and broader retention rules. Optional signing controls in the approved source still require operational acceptance." },
  { title: "Backup operations", category: "Operational setup", description: "Scheduled actual-record backups, protected off-host keys, retention and deployment restore/cutover remain open. Measure recovery-time and recovery-point objectives. Current authorized recovery scope remains synthetic tests only." },
  { title: "Image security findings", category: "Acceptance testing", description: "The approved source's 1 December 2026 image scan recorded zero Critical and 82 High OS-package matches. Review applicability and vendor fixes and record deployment disposition. This is not a scan of this running workspace." },
  { title: "Deployment & rollback", category: "Operational setup", description: "Validate TLS, staged rollout, compatible rollback and deployment-specific recovery. Cloud deployment remains deferred." },
  { title: "Independent validation", category: "Acceptance testing", description: "Complete independent security assessment, penetration testing, representative load/soak tests, keyboard/screen-reader checks and device accessibility assessment." },
  { title: "Release operations", category: "Operational setup", description: "Agree operating procedures, support/on-call responsibilities, data ownership, privacy and retention decisions, representative workflow acceptance and explicit risk approval. No organizational owners or approvals are assumed." },
];

const workCategories = ["Development", "Operational setup", "Acceptance testing"] as const;

export function ProductionStatus({ onNavigate }: { onNavigate: (view: string) => void }) {
  return (
    <section className="production-status" aria-labelledby="production-status-heading">
      <div className="production-status-heading">
        <div>
          <span className="production-status-label"><ShieldCheck size={16} aria-hidden="true" /> CURRENT PROJECT STATUS</span>
          <h2 id="production-status-heading">Capabilities &amp; production readiness</h2>
          <p>Local pilot · Production validation pending</p>
        </div>
        <button className="btn btn-outline" onClick={() => onNavigate("operations")}>
          View release readiness <ArrowUpRight size={16} aria-hidden="true" />
        </button>
      </div>
      <p className="production-status-baseline">
        Working locally: AI inference, document citations, access controls and synthetic recovery exercises.
        These checks demonstrate tested capabilities; they do not establish production readiness.
      </p>
      <h3>Working local capabilities</h3>
      <ul className="production-status-available">
        {available.map(([title, description, view]) => (
          <li key={title}>
            <strong>{title}</strong>
            <span className="production-status-pending production-status-working">Working locally</span>
            <p>{description}</p>
            <button className="btn btn-outline" aria-label={`Open ${title}`} onClick={() => onNavigate(view)}>
              Open workspace <ArrowUpRight size={14} aria-hidden="true" />
            </button>
          </li>
        ))}
      </ul>
      <h3>Remaining work · {remaining.length} areas</h3>
      <p>Review snapshot: 4 December 2026. Some capabilities are partially implemented; each item below identifies the next development, setup or acceptance step.</p>
      <div className="production-status-summary" aria-label="Remaining work by category">
        {workCategories.map(category => (
          <span key={category}><strong>{remaining.filter(item => item.category === category).length}</strong> {category}</span>
        ))}
      </div>
      <div className="production-status-upgrade">
        <strong>Approved integration · Workspace upgrade checkpoint</strong>
        <p>The linked source passed its integration checks. Verify the source and schema used by your account workspace and record a controlled upgrade before treating that workspace as updated. This is a dated project review.</p>
        <a href="https://github.com/shah-hussain-bangash/nexus-ai-control/pull/111" target="_blank" rel="noreferrer">December 1 integration</a>
        {" · "}
        <a href="https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/46647354480" target="_blank" rel="noreferrer">December 1 integration checks</a>
      </div>
      <ol className="production-status-work">
        {remaining.map(({ title, description, category, status }) => (
          <li key={title}><strong>{title}</strong><span className="production-status-pending">{category} · {status ?? "Open"}</span><p>{description}</p></li>
        ))}
      </ol>
      <div className="production-status-followup">
        <h3>Windows shutdown verification</h3>
        <p>The Windows Ctrl+C fix is integrated and passed native API and worker shutdown tests. Terminal closure, power loss and interrupted external writes still require separate acceptance.</p>
        <h3>Integrated updates</h3>
        <ul>
          <li>Required-document matching — <a href="https://github.com/shah-hussain-bangash/nexus-ai-control/pull/70" target="_blank" rel="noreferrer">Merged PR #70</a></li>
          <li>Local-pilot checks, citation improvements and Windows Ctrl+C fix — <a href="https://github.com/shah-hussain-bangash/nexus-ai-control/pull/71" target="_blank" rel="noreferrer">Merged PR #71</a></li>
        </ul>
        <p>These updates are included in the current source. Passing their checks does not grant production acceptance.</p>
      </div>
      <p className="production-status-note">Project-level summary. Use the release readiness board for environment-specific evidence and recorded acceptance.</p>
    </section>
  );
}
