import { useState } from "react";
import { api } from "./api";
import { sessionContext, type ContextSnapshot } from "./sessionContext";
import { sendLiveIntent, liveIntentScope } from "./liveIntent";
import { readRecovery, acknowledgeRecovery } from "./inferenceRecovery";
import { proposalNeedsFreshReview } from "./proposalReviewLifecycle";

type Row = Record<string, any>;
export function PlanProposalPanel({
  me,
  agents,
  tools,
  onQueued,
}: {
  me: Row;
  agents: Row[];
  tools: Row[];
  onQueued: (run: Row) => void;
}) {
  const scope = liveIntentScope(
    "plan-proposal",
    me.user.org_id,
    me.user.id,
    me.environment,
  );
  const [call, setCall] = useState(""),
    [agent, setAgent] = useState(""),
    [confirmation, setConfirmation] = useState(""),
    [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  const [preview, setPreview] = useState<{
    value: Row;
    snapshot: ContextSnapshot;
  } | null>(null);
  const [passage, setPassage] = useState<{ text: string; snapshot: ContextSnapshot } | null>(null);
  const [pending, setPending] = useState(() =>
    readRecovery(sessionStorage, scope),
  );
  async function inspect() {
    const snapshot = sessionContext.capture();
    setBusy(true);
    setError("");
    setPreview(null);
    setPassage(null);
    setConfirmation("");
    try {
      const value = await api("/v1/agent-plan-proposals/preview", "POST", {
        call_id: call.trim(),
        agent_id: agent,
      });
      if (sessionContext.current(snapshot)) setPreview({ value, snapshot });
    } catch (e) {
      if (sessionContext.current(snapshot)) setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function readPassage(source: Row) {
    if (!preview || busy || !sessionContext.current(preview.snapshot)) return;
    const snapshot = preview.snapshot;
    setBusy(true); setError(""); setPassage(null);
    try {
      const value = await api("/v1/documents/" + encodeURIComponent(source.document_id) +
        "/citations/" + source.document_version + "/" + source.chunk);
      if (value.sha256 !== source.sha256 || value.content_hash !== source.document_sha256)
        throw new Error("Source evidence changed. Preview a new proposal.");
      if (sessionContext.current(snapshot)) setPassage({text: value.excerpt, snapshot});
    } catch (e) {
      if (sessionContext.current(snapshot)) setError((e as Error).message);
    } finally {setBusy(false);}
  }
  async function queue() {
    if (!preview || !sessionContext.current(preview.snapshot)) return;
    const snapshot = preview.snapshot;
    setBusy(true);
    setError("");
    const body = {
      call_id: preview.value.call_id,
      agent_id: preview.value.workflow.agent_id,
      preview_digest: preview.value.preview_digest,
      confirmation,
    };
    try {
      const run = await sendLiveIntent<Row & { id: string; status: string }>(
        sessionStorage,
        scope,
        body,
        (key) => api("/v1/agent-plan-proposals/queue", "POST", body, key),
      );
      if (sessionContext.current(snapshot)) {
        setPreview(null);
        setConfirmation("");
        onQueued(run);
      }
    } catch (e) {
      if (sessionContext.current(snapshot)) {
        if (proposalNeedsFreshReview(e)) {
          setPreview(null);
          setConfirmation("");
        }
        setError((e as Error).message);
      }
    } finally {
      setPending(readRecovery(sessionStorage, scope));
      setBusy(false);
    }
  }
  async function recover() {
    if (!pending) return;
    const snapshot = sessionContext.capture();
    setBusy(true);
    setError("");
    try {
      const run = await api("/v1/agent-runs/recover", "POST", {
        key: pending.key,
      });
      if (sessionContext.current(snapshot)) {
        acknowledgeRecovery(sessionStorage, scope, pending, run);
        setPending(null);
        setPreview(null);
        onQueued(run);
      }
    } catch (e) {
      if (sessionContext.current(snapshot)) setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  const visible = preview && sessionContext.current(preview.snapshot);
  const lookup = tools.find(
    (t) => t.kind === "supplier" && t.status === "validated",
  );
  return (
    <details className="ops-card">
      <summary>Review a saved model workflow proposal</summary>
      <p>
        Use one of your saved completed inference call IDs. Its answer must
        contain only a workflow JSON object with name and 2–12 steps. Preview
        sends no model or business request.
      </p>
      <p>
        Each purchase must have an approval step immediately before it. Review
        every tool, supplier, amount and purpose. Scheduling, fault injection
        and arbitrary tools are unavailable here.
      </p>
      {lookup && (
        <details>
          <summary>Example answer format for a supplier lookup</summary>
          <p>
            Ask your configured model to return this JSON shape with your
            intended supplier ID. Use its saved call ID below. The selected
            agent must have access to the chosen tool.
          </p>
          <pre style={{ whiteSpace: "pre-wrap", overflowWrap: "anywhere" }}>
            {JSON.stringify(
              {
                name: "Reviewed supplier lookup",
                steps: [
                  { kind: "checkpoint", label: "Start reviewed lookup" },
                  {
                    kind: "governed_action",
                    label: "Look up supplier",
                    tool_id: lookup.id,
                    request: {
                      tool_version: lookup.version,
                      schema_version: "1",
                      action: "supplier:read",
                      resource: "suppliers",
                      arguments: { supplier_id: "YOUR-SUPPLIER-ID" },
                    },
                  },
                  { kind: "output", label: "Collect verified outcome" },
                ],
              },
              null,
              2,
            )}
          </pre>
        </details>
      )}
      <label>
        Saved inference call ID
        <input
          value={call}
          disabled={busy || !!pending}
          onChange={(e) => {
            setCall(e.target.value);
            setPreview(null);
            setConfirmation("");
          }}
          maxLength={64}
        />
      </label>
      <label>
        Agent
        <select
          aria-label="Proposal agent"
          value={agent}
          disabled={busy || !!pending}
          onChange={(e) => {
            setAgent(e.target.value);
            setPreview(null);
            setConfirmation("");
          }}
        >
          <option value="">Choose an active agent</option>
          {agents.map((a) => (
            <option key={a.id} value={a.id}>
              {a.name}
            </option>
          ))}
        </select>
      </label>
      <button
        className="btn btn-outline"
        disabled={busy || !!pending || !call.trim() || !agent}
        onClick={inspect}
      >
        Preview proposal
      </button>
      {error && (
        <p role="alert" className="ops-alert error">
          {error}
        </p>
      )}
      {pending && (
        <p role="status">
          An unacknowledged queue request is saved in this tab.{" "}
          <button disabled={busy} onClick={recover}>
            Recover original run
          </button>
        </p>
      )}
      {visible && (
        <div>
          <h3>Review proposed workflow</h3>
          <button
            className="btn btn-outline"
            disabled={busy || !!pending}
            onClick={() => {
              if (busy || pending) return;
              setPreview(null);
              setConfirmation("");
              setError("");
            }}
          >
            Discard preview
          </button>
          <pre style={{ whiteSpace: "pre-wrap", overflowWrap: "anywhere" }}>
            {JSON.stringify(preview.value.workflow, null, 2)}
          </pre>
          <p>
            {preview.value.proposal_evidence?.sources?.length
              ? "Document-library evidence is pinned to this review. Current requester and reviewer access, document versions and passage hashes are checked again before new actions."
              : "No document-library evidence is pinned to this proposal. Review its facts independently; this workflow has no document-grounding claim."}
          </p>
          {preview.value.proposal_evidence?.sources?.length > 0 && <ul aria-label="Pinned proposal evidence">
            {preview.value.proposal_evidence.sources.map((source: Row) => (
              <li key={source.document_id + ":" + source.chunk}>
                Source {source.document_id} · version {source.document_version} · passage {source.chunk}
                <button className="btn btn-outline" disabled={busy} onClick={() => void readPassage(source)}>Read pinned passage {source.chunk}</button>
              </li>
            ))}
          </ul>}
          {passage && sessionContext.current(passage.snapshot) && <blockquote aria-label="Pinned source passage">{passage.text}</blockquote>}
          <p>{preview.value.boundary}</p>
          <label>
            Type QUEUE REVIEWED PROPOSAL
            <input
              value={confirmation}
              disabled={busy || !!pending}
              onChange={(e) => setConfirmation(e.target.value)}
            />
          </label>
          <button
            className="btn btn-primary"
            disabled={
              busy || !!pending || confirmation !== "QUEUE REVIEWED PROPOSAL"
            }
            onClick={queue}
          >
            Queue reviewed workflow
          </button>
        </div>
      )}
    </details>
  );
}
