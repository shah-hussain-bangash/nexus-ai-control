import type {PublishedReference} from "./referenceWithdrawal";
import { ReferenceWithdrawals } from "./ReferenceWithdrawals";
import { ReferencePublisher } from "./ReferencePublisher";
import { useEffect, useRef, useState, lazy, Suspense } from "react";
import {
  ArrowRight,
  BookOpen,
  CheckCircle2,
  FileText,
  Play,
  RefreshCw,
  Search,
  ShieldCheck,
  Upload,
} from "lucide-react";
import { api, ApiError } from "./api";
import { sessionContext } from "./sessionContext";
import { ReferenceEvidencePicker } from "./ReferenceEvidencePicker";
import { usableReference, referenceRequest, checkedReferencePreview, referenceQueueBody, referenceNeedsFreshReview, checkedReferenceRun, checkedReferenceCancellation, type ReferenceEvidence, type ReferencePreview } from "./referenceEvidence";
import { sendLiveIntent, liveIntentScope } from "./liveIntent";
import { readRecovery, acknowledgeRecovery } from "./inferenceRecovery";
import { procurementRun, intakeMetadata, runControls } from "./liveRequests";
import { registerNavigationGuard } from "./navigationGuard";
import "./live.css";
import { Modal } from "./RuntimeDialog";
import { RunEvidencePanel } from "./RunEvidencePanel";
import { PlanProposalPanel } from "./PlanProposalPanel";
import { RunListRequests } from "./runListRequests";
import { scheduleRun } from "./runSchedule";
import { withCheckpointDelay } from "./checkpointDelay";
import { CheckpointWaitStatus } from "./CheckpointWaitStatus";
import { withSupplierCondition } from "./supplierCondition";
import { DocumentCopyReview } from "./DocumentCopyReview";
import { QuotationReview } from "./QuotationReview.tsx";
import { QuotationComparison } from "./QuotationComparisonPanel";
const RetrievalQuality = lazy(() =>
  import("./RetrievalQuality").then((m) => ({ default: m.RetrievalQuality })),
);
const IntakeQueue = lazy(() =>
  import("./IntakeQueue").then((m) => ({ default: m.IntakeQueue })),
);
type Row = Record<string, any>;
function pendingIntent(scope: string) {
  try {
    return readRecovery(sessionStorage, scope);
  } catch {
    return null;
  }
}
function State({ value }: { value: string }) {
  return (
    <span className={"live-state " + value}>{value.replaceAll("_", " ")}</span>
  );
}
function Alerts({ error, notice }: { error: string; notice: string }) {
  return (
    <>
      {error && (
        <div className="ops-alert error" role="alert">
          {error}
        </div>
      )}
      {notice && (
        <div className="ops-alert success" role="status">
          {notice}
        </div>
      )}
    </>
  );
}
export function DurableExecution({
  me,
  data,
  onNavigate,
}: {
  me: Row;
  data: Row;
  onNavigate: (page: string) => void;
}) {
  const [rows, setRows] = useState<Row[]>([]),
    [loading, setLoading] = useState(true),
    [error, setError] = useState(""),
    [notice, setNotice] = useState(""),
    [busy, setBusy] = useState(false),
    [selected, setSelected] = useState(""),
    [offset, setOffset] = useState(0),
    [attentionOnly, setAttentionOnly] = useState(false),
    [next, setNext] = useState<number | null>(null),
    [creating, setCreating] = useState(false),
    [startAt, setStartAt] = useState(""),
    [delayEnabled, setDelayEnabled] = useState(false),
    [checkpointDelay, setCheckpointDelay] = useState("60"),
    [conditional, setConditional] = useState(false),
    [allowedSuppliers, setAllowedSuppliers] = useState(""),
    [command, setCommand] = useState(""),
    [note, setNote] = useState(""),
    [agent, setAgent] = useState(""),
    [mode, setMode] = useState("lookup"),
    [supplier, setSupplier] = useState(me.synthetic ? "SUP-DEMO-104" : ""),
    [amount, setAmount] = useState(me.synthetic ? "12500.00" : ""),
    [purpose, setPurpose] = useState(
      me.synthetic ? "Synthetic replacement equipment" : "",
    );
  const scope = liveIntentScope("run", me.user.org_id, me.user.id, me.environment);
  const referenceScope = liveIntentScope("reference-handoff", me.user.org_id, me.user.id, me.environment);
  const [pendingReference, setPendingReference] = useState(() => pendingIntent(referenceScope));
  const [referenceEvidence, setReferenceEvidence] = useState<ReferenceEvidence | null>(null);
  const [referencePreview, setReferencePreview] = useState<ReferencePreview | null>(null);
  const [referenceNote, setReferenceNote] = useState(""), [referenceReviewed, setReferenceReviewed] = useState(false);
  const [referenceNow, setReferenceNow] = useState(Date.now());
  const referenceUsable = usableReference(referenceEvidence, referenceNow / 1000);
  function clearReferenceReview() {setReferencePreview(null); setReferenceNote(""); setReferenceReviewed(false);}
  useEffect(() => {clearReferenceReview();}, [agent, mode, supplier, amount, purpose,
    referenceEvidence?.evidence_id, referenceEvidence?.revision, referenceEvidence?.event_sha256]);
  useEffect(() => {if (!referenceUsable) clearReferenceReview();}, [referenceUsable]);
  useEffect(() => {
    if (!creating || mode !== "reference") return;
    setReferenceNow(Date.now());
    const timer = setInterval(() => setReferenceNow(Date.now()), 1000);
    return () => clearInterval(timer);
  }, [creating, mode]);
  useEffect(() => sessionContext.subscribe(() => {
    setReferenceEvidence(null); clearReferenceReview(); setCreating(false); setBusy(false);
    setPendingReference(pendingIntent(referenceScope));
  }), [referenceScope]);
  const [pendingRun, setPendingRun] = useState(() => pendingIntent(scope));
  const listRequests = useRef(new RunListRequests());
  const canEdit = me.permissions?.includes("operate"),
    canReview = me.permissions?.includes("approve"),
    run = rows.find((r) => r.id === selected) || rows[0],
    agents = (data.agents || []).filter((a: Row) => a.status === "active");
  useEffect(() => {
    if (!agent && agents.length) setAgent(agents[0].id);
  }, [data.agents, agent]);
  async function load(force = true) {
    const epoch = listRequests.current.start(force);
    if (epoch === null) return;
    try {
      const r = await api(
        "/v1/agent-runs?offset=" +
          offset +
          "&limit=20&attention_only=" +
          attentionOnly,
      );
      const items = r.items;
      if (
        !attentionOnly &&
        selected &&
        !items.some((x: Row) => x.id === selected)
      ) {
        try {
          items.unshift(await api("/v1/agent-runs/" + selected));
        } catch {}
      }
      if (!listRequests.current.accepts(epoch)) return;
      setRows(items);
      setNext(r.next_offset);
    } catch (e) {
      if (listRequests.current.accepts(epoch)) setError((e as Error).message);
    } finally {
      if (listRequests.current.finish(epoch)) setLoading(false);
    }
  }
  useEffect(() => {
    load();
    const id = setInterval(() => load(false), 3000);
    return () => {
      clearInterval(id);
      listRequests.current.invalidate();
    };
  }, [offset, selected, attentionOnly, scope]);
  async function create(e: React.FormEvent) {
    e.preventDefault();
    if (busy || pendingRun || pendingReference) return;
    if (mode === "reference") {await submitReference(); return;}
    setBusy(true);
    setError("");
    try {
      const lookup = data.tools.find(
          (t: Row) => t.kind === "supplier" && t.status === "validated",
        ),
        purchase = data.tools.find(
          (t: Row) => t.kind === "purchase" && t.status === "validated",
        );
      const workflow = procurementRun(
        agent,
        lookup?.id,
        purchase?.id,
        mode,
        supplier,
        amount,
        purpose,
      );
      const conditioned = mode === "procurement" && conditional
        ? withSupplierCondition(workflow, allowedSuppliers) : workflow;
      const body = scheduleRun(
        withCheckpointDelay(conditioned, delayEnabled, checkpointDelay), startAt,
      );
      const result = await sendLiveIntent<Row & { id: string; status: string }>(
        sessionStorage,
        scope,
        body,
        (key) => api("/v1/agent-runs", "POST", body, key),
      );
      setPendingRun(null);
      setSelected(result.id);
      setAttentionOnly(false);
      setCreating(false);
      setStartAt("");
      setDelayEnabled(false);
      setCheckpointDelay("60");
      setOffset(0);
      setNotice(
        result.scheduled_start_at
          ? "Run saved with its scheduled start. The worker will check current permissions when it becomes due."
          : "Run saved and queued. The worker will advance each persisted checkpoint.",
      );
      if (body.steps[0]?.delay_seconds)
        setNotice((message) => message + " The first checkpoint will wait " + body.steps[0].delay_seconds + " seconds after it is reached.");
      await load();
    } catch (e) {
      setPendingRun(pendingIntent(scope));
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  function acceptedReference(result: Row, message: string) {
    setPendingReference(null); setSelected(result.id); setAttentionOnly(false); setOffset(0);
    setCreating(false); clearReferenceReview(); setNotice(message); void load();
  }
  async function submitReference() {
    if (busy || pendingReference || pendingRun) return;
    const snapshot = sessionContext.capture();
    setBusy(true); setError("");
    try {
      if (me.mode !== "local" || !me.synthetic || !usableReference(referenceEvidence))
        throw Error("Choose current, readable reference evidence before proceeding.");
      const tool = data.tools.find((item: Row) => item.kind === "purchase" && item.status === "validated");
      const body = referenceRequest(agent, tool?.id || "", supplier, amount, purpose);
      const path = "/v1/reference-evidence/" + encodeURIComponent(referenceEvidence!.evidence_id) + "/proposal";
      if (!referencePreview) {
        const result = checkedReferencePreview(await api(path + "/preview", "POST", body), referenceEvidence!, body);
        if (sessionContext.current(snapshot)) {setReferencePreview(result); setReferenceReviewed(false);}
      } else {
        const preview = checkedReferencePreview(referencePreview, referenceEvidence!, body);
        const request = referenceQueueBody(preview, body, referenceReviewed, referenceNote);
        const result = await sendLiveIntent(sessionStorage, referenceScope, request, async key => {
          if (!sessionContext.current(snapshot)) throw new ApiError("Workspace context changed. Review again.", 409, "STALE_CONTEXT_RESPONSE", "");
          return checkedReferenceRun(await api(path + "/queue", "POST", request, key), preview.preview_digest);
        });
        if (sessionContext.current(snapshot)) acceptedReference(result,
          "Reference workflow recorded. Independent review and any business approval still apply; no success is inferred from queuing.");
      }
    } catch (e) {
      if (sessionContext.current(snapshot)) {
        setError((e as Error).message);
        if (referenceNeedsFreshReview(e)) {setReferenceEvidence(null); clearReferenceReview();}
        setPendingReference(pendingIntent(referenceScope));
      }
    } finally {if (sessionContext.current(snapshot)) setBusy(false);}
  }
  async function resolveReference(command: "recover" | "cancel-pending") {
    if (!pendingReference || busy) return;
    const snapshot = sessionContext.capture();
    setBusy(true); setError("");
    try {
      const value = command === "recover"
        ? checkedReferenceRun(await api("/v1/agent-runs/recover", "POST", {key: pendingReference.key}))
        : checkedReferenceCancellation(await api("/v1/reference-evidence/cancel-pending", "POST", {key: pendingReference.key}));
      const result = command === "recover" ? value : value.run ? checkedReferenceRun(value.run) : null;
      if (sessionContext.current(snapshot)) {
        if (!result && (value.status !== "cancelled" || typeof value.id !== "string" || !value.id))
          throw Error("The pending request outcome is incomplete. Keep its original recovery key.");
        acknowledgeRecovery(sessionStorage, referenceScope, pendingReference, value);
        if (result) acceptedReference(result, "Original reference run recovered unchanged. Use its normal controls to manage recorded work.");
        else {setPendingReference(null); clearReferenceReview(); setNotice("Pending reference intent cancelled. A delayed request with that key cannot queue a workflow.");}
      }
    } catch (e) {if (sessionContext.current(snapshot)) setError((e as Error).message);}
    finally {if (sessionContext.current(snapshot)) setBusy(false);}
  }
  async function recover() {
    if (!pendingRun) return;
    setBusy(true);
    try {
      const r = await api("/v1/agent-runs/recover", "POST", {
        key: pendingRun.key,
      });
      acknowledgeRecovery(sessionStorage, scope, pendingRun, r);
      setPendingRun(null);
      setSelected(r.id);
      setAttentionOnly(false);
      setNotice("Original run recovered without dispatching it again.");
      await load();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function act(e: React.FormEvent) {
    e.preventDefault();
    if (!run) return;
    setBusy(true);
    setError("");
    try {
      const review = ["approve", "reject"].includes(command);
      const result = await api(
        "/v1/agent-runs/" + run.id + (review ? "/decision" : "/control"),
        "POST",
        {
          expected_version: run.version,
          ...(review ? { decision: command } : { command }),
          note,
        },
      );
      setRows((items) => items.map((x) => (x.id === run.id ? result : x)));
      setCommand("");
      setNotice(
        "Run updated. Existing in-flight effects retain their dispatch boundary.",
      );
      await load();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <section
      className="live-workspace ops-console"
      aria-label="Durable execution workspace"
    >
      <div className="live-hero">
        <div>
          <small>PERSISTENT EXECUTION / CONNECTED TO THE BACKEND</small>
          <h2>Run. Review. Recover.</h2>
          <p>
            Database-backed checkpoints and governed actions.{" "}
            {me.synthetic
              ? "Business tools use the local synthetic connector."
              : "Approved requests use the configured customer HTTP adapter and may create external records."}{" "}
            Autonomous model planning remains disabled.
          </p>
        </div>
        <div>
          <button
            className="btn btn-outline"
            onClick={() => {
              setError("");
              load();
            }}
          >
            <RefreshCw size={16} /> Refresh runs
          </button>
          <button
            className="btn btn-primary"
            disabled={!canEdit || busy || !!pendingRun || !!pendingReference}
            onClick={() => setCreating(true)}
          >
            <Play size={16} /> Start durable run
          </button>
        </div>
      </div>
      <Alerts error={error} notice={notice} />
      {canEdit && (
        <PlanProposalPanel
          key={scope}
          me={me}
          agents={agents}
          tools={data.tools || []}
          onQueued={(result) => {
            setSelected(result.id);
            setAttentionOnly(false);
            setOffset(0);
            setNotice(
              "Reviewed proposal queued. Independent approvals and current worker permissions still apply.",
            );
            load();
          }}
        />
      )}
      <label>
        <input
          type="checkbox"
          checked={attentionOnly}
          onChange={(event) => {
            listRequests.current.invalidate();
            setAttentionOnly(event.target.checked);
            setOffset(0);
            setSelected("");
            setRows([]);
            setLoading(true);
            setError("");
          }}
        />{" "}
        Needs attention only
      </label>
      {attentionOnly && (
        <p>
          Checkpoint reviews, pending business approvals, uncertain outcomes and
          stopped runs. Inspect the original action before using existing
          controls; this view does not retry anything.
        </p>
      )}
      {pendingReference && (
        <div className="ops-alert" role="status">
          <p>A reference queue request is awaiting confirmation. Recover it or cancel its pending key before creating another run.
            Cancellation preserves an already-recorded run; it does not undo an effect.</p>
          <button className="btn btn-outline" disabled={busy} onClick={() => void resolveReference("recover")}>Recover reference run</button>
          <button className="btn btn-outline" disabled={busy} onClick={() => void resolveReference("cancel-pending")}>Cancel pending reference intent</button>
        </div>
      )}
      {pendingRun && (
        <div className="ops-alert" role="status">
          <p>
            An unacknowledged run intent is saved in this tab. Recover it before
            submitting different inputs.
          </p>
          <button className="btn btn-outline" disabled={busy} onClick={recover}>
            Recover pending run
          </button>
        </div>
      )}
      {loading ? (
        <p role="status">Loading persisted agent runs…</p>
      ) : !rows.length ? (
        <div className="ops-empty">
          <Play size={28} />
          <h3>
            {attentionOnly
              ? "No runs need attention on this page"
              : "No runs on this page"}
          </h3>
          <p>
            {attentionOnly
              ? "No workflow currently matches this filter on this page. Turn it off to inspect other runs."
              : "Create a supplier lookup or supervised procurement run. Keep the execution worker running."}
          </p>
        </div>
      ) : (
        <div className="live-grid">
          <section className="live-list" aria-label="Persisted runs">
            {rows.map((r) => (
              <button
                key={r.id}
                className={run?.id === r.id ? "selected" : ""}
                onClick={() => setSelected(r.id)}
              >
                <strong>{r.name}</strong>
                <State value={r.status} />
                <small>
                  {r.cursor} / {r.steps.length} checkpoints · version{" "}
                  {r.version}
                </small>
                <small>{new Date(r.created * 1000).toLocaleString()}</small>
              </button>
            ))}
          </section>
          <article className="live-detail">
            <header>
              <div>
                <small>RUN-{run.id.slice(0, 8).toUpperCase()}</small>
                <h3>{run.name}</h3>
              </div>
              <State value={run.status} />
            </header>
            {me.permissions?.includes("export") && (
              <RunEvidencePanel key={run.id} id={run.id} />
            )}
            <p>
              Checkpoint {Math.min(run.cursor + 1, run.steps.length)} of{" "}
              {run.steps.length} · lease recoveries {run.recoveries}
            </p>
            <CheckpointWaitStatus run={run} />
            {run.scheduled_start_at && (
              <p>
                Scheduled start:{" "}
                {new Date(run.scheduled_start_at * 1000).toLocaleString()}. This
                is the earliest start; the worker must be running. Current
                approvals and permissions still apply.
              </p>
            )}
            {run.error && (
              <p className="ops-alert error">
                Run stopped: {run.error}. Inspect the affected step before
                retrying.
              </p>
            )}
            {run.steps.some((step: Row) => step.status === "skipped") && (
              <p>
                Some steps were skipped by the supplier condition. Workflow
                completion does not mean a purchase was executed.
              </p>
            )}
            <ol className="live-steps">
              {run.steps.map((step: Row, i: number) => (
                <li
                  key={step.id}
                  className={step.status === "completed" ? "done" : ""}
                >
                  <span>
                    {step.status === "completed" ? (
                      <CheckCircle2 size={20} />
                    ) : (
                      i + 1
                    )}
                  </span>
                  <div>
                    <strong>{step.label}</strong>
                    <State value={step.status} />
                    <small>{step.kind.replaceAll("_", " ")}</small>
                    {typeof run.definition?.steps?.[i]?.delay_seconds === "number" && (
                      <small>Configured wait: {run.definition.steps[i].delay_seconds} seconds</small>
                    )}
                    {step.kind === "condition" &&
                      typeof step.result?.matched === "boolean" && (
                        <p>
                          {step.result.matched
                            ? "Supplier matched; existing review and purchase controls continue."
                            : "Supplier did not match; the workflow continued to its final output."}
                        </p>
                      )}
                    {step.action_id && (
                      <>
                        <p>
                          Action: {step.action_id.slice(0, 8).toUpperCase()}
                        </p>
                        <button
                          className="btn btn-outline"
                          onClick={() =>
                            onNavigate(
                              step.result?.status === "awaiting_approval"
                                ? "approvals"
                                : "executions",
                            )
                          }
                        >
                          Inspect governed action <ArrowRight size={14} />
                        </button>
                      </>
                    )}
                    {step.result?.external_ref && (
                      <p>
                        Verified external reference: {step.result.external_ref}
                      </p>
                    )}
                    {step.result?.note && <p>{step.result.note}</p>}
                  </div>
                </li>
              ))}
            </ol>
            <div className="live-actions">
              {runControls({
                status: run.status,
                can_retry: run.can_retry,
              }).map((c) => (
                <button
                  className="btn btn-outline"
                  key={c}
                  disabled={!canEdit || busy}
                  onClick={() => {
                    setCommand(c);
                    setNote("");
                    setError("");
                  }}
                >
                  {c === "retry"
                    ? "Retry unsubmitted step"
                    : c[0].toUpperCase() + c.slice(1)}
                </button>
              ))}
              {run.status === "waiting_review" &&
                canReview &&
                run.author_id !== me.user.id &&
                ["approve", "reject"].map((c) => (
                  <button
                    key={c}
                    className="btn btn-primary"
                    onClick={() => {
                      setCommand(c);
                      setNote("");
                    }}
                  >
                    {c === "approve"
                      ? "Approve checkpoint"
                      : "Reject checkpoint"}
                  </button>
                ))}
            </div>
            {run.status === "waiting_review" && (
              <p>
                Independent review expires{" "}
                {new Date(run.review_until * 1000).toLocaleString()}. Sign in as
                the reviewer to decide this checkpoint. A purchase may require a
                second policy approval in Human approvals.
              </p>
            )}
            {run.status === "outcome_unknown" && (
              <p className="ops-permission">
                Do not replay this effect. Open Execution ledger and reconcile
                the original action; the run will continue only after a verified
                result.
              </p>
            )}
            {run.status === "paused" && (
              <p>
                Pause stops future checkpoints. An already queued or dispatched
                business action can still finish.
              </p>
            )}
            {run.cancel_requested === 1 && (
              <p>
                Cancellation requested. Dispatched or uncertain effects must
                finish or be reconciled; cancellation cannot undo them.
              </p>
            )}
          </article>
        </div>
      )}
      <footer className="ops-pagination">
        <span>Page {Math.floor(offset / 20) + 1}</span>
        <button
          className="btn btn-outline"
          disabled={offset === 0}
          onClick={() => {
            setOffset(Math.max(0, offset - 20));
            setSelected("");
          }}
        >
          Previous runs
        </button>
        <button
          className="btn btn-outline"
          disabled={next === null}
          onClick={() => {
            setOffset(next!);
            setSelected("");
          }}
        >
          Next runs
        </button>
      </footer>
      {creating && (
        <Modal
          title="Start a persisted agent run"
          onClose={() => {
            if (!busy) setCreating(false);
          }}
        >
          <form onSubmit={create}>
            <fieldset disabled={busy || !!pendingReference || !!pendingRun} style={{border: 0, padding: 0, margin: 0}}>
            <legend>Run inputs</legend>
            {mode !== "reference" && <>
            <label>
              Start once at (this computer’s local time; leave empty to start
              now)
              <input
                type="datetime-local"
                value={startAt}
                onChange={(e) => setStartAt(e.target.value)}
              />
            </label>
            <p>
              Choose a future time within seven days. This does not create a
              recurring schedule or guarantee an exact start time.
            </p>
            <fieldset className="checkpoint-delay-field" disabled={busy}>
              <legend>Timed checkpoint</legend>
              <label className="checkpoint-delay-toggle">
                <input type="checkbox" checked={delayEnabled}
                  onChange={(event) => setDelayEnabled(event.target.checked)} />
                {" "}Wait at the first checkpoint
              </label>
              {delayEnabled && (
                <label htmlFor="checkpoint-delay-seconds">
                  Checkpoint wait (seconds)
                  <input id="checkpoint-delay-seconds" name="checkpoint_delay_seconds"
                    type="number" inputMode="numeric" min={1} max={3600} step={1}
                    required value={checkpointDelay}
                    aria-describedby="checkpoint-delay-help"
                    onChange={(event) => setCheckpointDelay(event.target.value)} />
                </label>
              )}
              <small id="checkpoint-delay-help">
                Choose 1–3600 seconds. The wait starts when the first checkpoint is reached.
                Pausing keeps its deadline; purchase approvals still apply.
              </small>
            </fieldset>
            </>}
            <p>
              This creates real database records and sends authorized work to
              {me.synthetic
                ? "the synthetic business connector"
                : "the configured customer HTTP adapter"}
              . It is separate from design studio rehearsals.{" "}
              {me.synthetic
                ? ""
                : "Approved actions can have real external effects."}
            </p>
            <label>
              Workflow
              <select value={mode} onChange={(e) => setMode(e.target.value)}>
                <option value="lookup">Supplier lookup</option>
                <option value="procurement">Supervised procurement</option>
                {me.mode === "local" && me.synthetic && <option value="reference">Reference evidence request</option>}
              </select>
            </label>
            {mode === "reference" && <ReferenceEvidencePicker key={referenceScope} selected={referenceEvidence}
              onSelect={setReferenceEvidence} now={referenceNow / 1000} disabled={busy || !!pendingReference} />}
            <label>
              Active requesting agent
              <select
                required
                value={agent}
                onChange={(e) => setAgent(e.target.value)}
              >
                <option value="">Select agent</option>
                {agents.map((a: Row) => (
                  <option key={a.id} value={a.id}>
                    {a.name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Supplier reference
              {me.synthetic ? (
                <select
                  value={supplier}
                  onChange={(e) => setSupplier(e.target.value)}
                >
                  <option>SUP-DEMO-104</option>
                  <option>SUP-DEMO-205</option>
                </select>
              ) : (
                <input
                  required
                  maxLength={64}
                  value={supplier}
                  onChange={(e) => setSupplier(e.target.value)}
                  placeholder="Customer supplier reference"
                />
              )}
            </label>
            {mode !== "lookup" && (
              <>
                {mode === "procurement" && <><label>
                  <input
                    type="checkbox"
                    checked={conditional}
                    onChange={(e) => setConditional(e.target.checked)}
                  />{" "}
                  Continue only for listed suppliers
                </label>
                {conditional && (
                  <label>
                    Allowed supplier references (comma separated)
                    <input
                      required
                      maxLength={649}
                      value={allowedSuppliers}
                      onChange={(e) => setAllowedSuppliers(e.target.value)}
                      placeholder="SUP-DEMO-104, SUP-DEMO-205"
                    />
                    <small>
                      A verified non-match skips the remaining purchase steps. A
                      match still requires the existing approvals.
                    </small>
                  </label>
                )}
                </>}
                <label>
                  Amount USD
                  <input
                    required
                    inputMode="decimal"
                    pattern="[0-9]+\.[0-9]{2}"
                    value={amount}
                    onChange={(e) => setAmount(e.target.value)}
                  />
                </label>
                <label>
                  Purchase purpose
                  <textarea
                    required
                    minLength={3}
                    maxLength={300}
                    value={purpose}
                    onChange={(e) => setPurpose(e.target.value)}
                  />
                </label>
                <p>
                  {mode === "reference" ? "Reference evidence → independent workflow review → purchase" : "Supplier lookup → independent workflow review → purchase"}
                  {" "}policy evaluation → execution verification. The requester
                  cannot approve their own checkpoints.
                </p>
              </>
            )}
            {mode === "reference" && referencePreview && (
              <section aria-label="Reviewed reference request" className="ops-alert">
                <h3>Review exact reference request</h3>
                <p>Evidence {referenceEvidence?.evidence_id} · revision {referenceEvidence?.revision}. This records a synthetic workflow, not a verified effect.</p>
                <pre style={{whiteSpace: "pre-wrap", overflowWrap: "anywhere"}}>{JSON.stringify(referencePreview.workflow, null, 2)}</pre>
                <label>Reference request review note
                  <input required minLength={5} maxLength={500} value={referenceNote} onChange={event => {setReferenceNote(event.target.value); setReferenceReviewed(false);}} />
                </label>
                <label><input type="checkbox" checked={referenceReviewed} onChange={event => setReferenceReviewed(event.target.checked)} />
                  {" "}I reviewed the pinned evidence and exact proposed action.
                </label>
                <button type="button" className="btn btn-outline" onClick={clearReferenceReview}>Discard reference preview</button>
              </section>
            )}
            </fieldset>
            {error && (
              <p className="error" role="alert">
                {error}
              </p>
            )}
            <footer>
              <button
                className="btn btn-outline"
                type="button"
                disabled={busy}
                onClick={() => setCreating(false)}
              >
                Cancel
              </button>
              <button className="btn btn-primary" disabled={busy || !agent || !!pendingReference || !!pendingRun ||
                (mode === "reference" && (!referenceUsable || (!!referencePreview && (!referenceReviewed || referenceNote.trim().length < 5))))}>
                {busy ? "Saving run…" : mode === "reference" ? (referencePreview ? "Queue reviewed reference run" : "Preview reference request") : "Create and queue run"}
              </button>
            </footer>
          </form>
        </Modal>
      )}
      {command && run && (
        <Modal
          title={command + " · " + run.name}
          onClose={() => {
            if (!busy) setCommand("");
          }}
        >
          <form onSubmit={act}>
            <p>
              Current state: {run.status.replaceAll("_", " ")} · version{" "}
              {run.version}. A stale request will be rejected.
            </p>
            <p>
              {command === "cancel"
                ? "Cancel future checkpoints. Queued work is cancelled where possible; dispatched or uncertain effects are preserved for reconciliation."
                : command === "pause"
                  ? "Stop future checkpoints. This does not retract a business action already dispatched."
                  : "Review the run and its current checkpoint before continuing."}
            </p>
            <label>
              Operator / decision note
              <textarea
                required
                minLength={5}
                maxLength={500}
                value={note}
                onChange={(e) => setNote(e.target.value)}
              />
            </label>
            {error && (
              <p className="error" role="alert">
                {error}
              </p>
            )}
            <footer>
              <button
                className="btn btn-outline"
                type="button"
                disabled={busy}
                onClick={() => setCommand("")}
              >
                Keep current state
              </button>
              <button className="btn btn-primary" disabled={busy}>
                Confirm {command}
              </button>
            </footer>
          </form>
        </Modal>
      )}
    </section>
  );
}

export function DocumentLibrary({ me }: { me: Row }) {
  const [rows, setRows] = useState<Row[]>([]),
    [loading, setLoading] = useState(true),
    [error, setError] = useState(""),
    [notice, setNotice] = useState(""),
    [busy, setBusy] = useState(false),
    [detail, setDetail] = useState<Row | null>(null),
    [query, setQuery] = useState(""),
    [onePerDocument, setOnePerDocument] = useState(false),
    [searchMethod, setSearchMethod] = useState(
      "ACL-filtered BM25-style lexical ranking",
    ),
    [results, setResults] = useState<Row[] | null>(null),
    [offset, setOffset] = useState(0),
    [next, setNext] = useState<number | null>(null),
    [uploading, setUploading] = useState(false),
    [replacing, setReplacing] = useState<Row | null>(null),
    [updateIntent, setUpdateIntent] =
      useState<ReturnType<typeof pendingIntent>>(null),
    [filename, setFilename] = useState(""),
    [title, setTitle] = useState(""),
    [content, setContent] = useState(""),
    [language, setLanguage] = useState("English"),
    [roles, setRoles] = useState<string[]>([]),
    [managing, setManaging] = useState(""),
    [note, setNote] = useState(""),
    [leave, setLeave] = useState(false);
  const [refreshingSource, setRefreshingSource] = useState(false);
  const [revisionReview,setRevisionReview] = useState<PublishedReference|null>(null);
  const [referenceHistoryVersion,setReferenceHistoryVersion] = useState(0);
  const scope = liveIntentScope("document", me.user.org_id, me.user.id, me.environment);
  const [pendingUpload, setPendingUpload] = useState(() =>
    pendingIntent(scope),
  );
  const detailReads = useRef(0);
  const pending = useRef<() => void>(() => {}),
    canEdit = me.permissions?.includes("operate");
  const updateScope =
    liveIntentScope("document-update", me.user.org_id, me.user.id, me.environment) +
    ":" +
    (detail?.id || "none");
  useEffect(() => {
    setUpdateIntent(pendingIntent(updateScope));
  }, [updateScope]);
  const dirty = uploading && Boolean(content);
  useEffect(() => {
    if (!dirty) return;
    const stop = registerNavigationGuard((next) => {
      pending.current = next;
      setLeave(true);
    });
    const unload = (e: BeforeUnloadEvent) => {
      e.preventDefault();
      e.returnValue = "";
    };
    window.addEventListener("beforeunload", unload);
    return () => {
      stop();
      window.removeEventListener("beforeunload", unload);
    };
  }, [dirty]);
  async function load() {
    try {
      const r = await api("/v1/documents?offset=" + offset + "&limit=20");
      setRows(r.items);
      setNext(r.next_offset);
      setError("");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  }
  useEffect(() => {
    load();
  }, [offset]);
  async function choose(file?: File) {
    if (!file) return;
    try {
      intakeMetadata(file);
      const bytes = new Uint8Array(await file.arrayBuffer());
      new TextDecoder("utf-8", { fatal: true }).decode(bytes);
      let binary = "";
      for (const b of bytes) binary += String.fromCharCode(b);
      setContent(btoa(binary));
      setFilename(file.name);
      setTitle(file.name.replace(/\.[^.]+$/, ""));
      setError("");
    } catch (e) {
      setContent("");
      setError((e as Error).message);
    }
  }
  async function upload(e: React.FormEvent) {
    e.preventDefault();
    if (!content) return;
    detailReads.current++;
    setBusy(true);
    setError("");
    try {
      const body = replacing
        ? {
            title,
            filename,
            content_base64: content,
            language,
            expected_version: replacing.version,
            note,
          }
        : {
            title,
            filename,
            content_base64: content,
            language,
            allowed_roles: roles,
            allowed_users: [],
          };
      const created = await sendLiveIntent<
        Row & { id: string; status: string }
      >(sessionStorage, replacing ? updateScope : scope, body, (key) =>
        api(
          replacing
            ? "/v1/documents/" + replacing.id + "/content"
            : "/v1/documents",
          replacing ? "PUT" : "POST",
          body,
          key,
        ),
      );
      if (replacing) setUpdateIntent(null);
      else setPendingUpload(null);
      detailReads.current++;
      setDetail(null);
      setResults(null);
      setContent("");
      setRefreshingSource(true);
      setNotice(
        replacing
          ? "Source replaced and reindexed. Access grants preserved; prior citations require a fresh search."
          : "Document persisted, chunked and indexed for authorized lexical retrieval.",
      );
      setOffset(0);
      await load();
      await inspect(created.id);
      setUploading(false);
      setReplacing(null);
    } catch (e) {
      if (replacing) setUpdateIntent(pendingIntent(updateScope));
      else setPendingUpload(pendingIntent(scope));
      setError((e as Error).message);
    } finally {
      setRefreshingSource(false);
      setBusy(false);
    }
  }
  async function recover() {
    if (!pendingUpload) return;
    setBusy(true);
    try {
      const d = await api("/v1/documents/recover", "POST", {
        key: pendingUpload.key,
      });
      acknowledgeRecovery(sessionStorage, scope, pendingUpload, d);
      setPendingUpload(null);
      setNotice("Original upload recovered; current state: " + d.status + ".");
      await load();
      if (d.status === "indexed") await inspect(d.id);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function recoverUpdate() {
    if (!detail || !updateIntent) return;
    setBusy(true);
    try {
      const receipt = await api(
        "/v1/documents/" + detail.id + "/updates/recover",
        "POST",
        { key: updateIntent.key },
      );
      acknowledgeRecovery(sessionStorage, updateScope, updateIntent, receipt);
      setUpdateIntent(null);
      setNotice(
        "Update acknowledged at version " +
          receipt.version +
          "; current source version " +
          receipt.current_version +
          ". No content was submitted again.",
      );
      await inspect(detail.id);
      await load();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function verifyCitation(citation: Row) {
    try {
      await api(
        "/v1/documents/" +
          citation.document_id +
          "/citations/" +
          citation.document_version +
          "/" +
          citation.chunk,
      );
      const source = await inspect(citation.document_id);
      if (source && source.version === citation.document_version)
        setNotice(
          "Citation verified against the current source version and your current access.",
        );
      else {
        setResults(null);
        setNotice("");
        if (source)
          setError(
            "The source changed during inspection. Search again for a current citation.",
          );
      }
    } catch (e) {
      setError((e as Error).message);
      setDetail(null);
      setResults(null);
    }
  }
  async function inspect(id: string) {
    const ticket = ++detailReads.current, snapshot = sessionContext.capture();
    const current = () => detailReads.current === ticket && sessionContext.current(snapshot);
    try {
      const source = await api("/v1/documents/" + id);
      if (!current()) return;
      setDetail(source);
      setError("");
      return source;
    } catch (e) {
      if (current()) {
        setError((e as Error).message);
        setDetail(null);
      }
    }
  }
  async function search(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const r = await api(
        "/v1/documents/search?q=" +
          encodeURIComponent(query) +
          "&top_k=10" +
          (onePerDocument ? "&one_per_document=true" : ""),
      );
      setResults(r.items);
      setSearchMethod(r.method || "ACL-filtered lexical ranking");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function manage(e: React.FormEvent) {
    e.preventDefault();
    if (!detail) return;
    setBusy(true);
    setError("");
    try {
      if (managing === "delete") {
        await api("/v1/documents/" + detail.id, "DELETE", {
          expected_version: detail.version,
          note,
        });
        // Successful deletion supersedes every detail read started before its acknowledgement.
        detailReads.current++;
        setDetail(null);
        setResults(null);
        setNotice(
          "Document content and chunks were removed from active retrieval.",
        );
      } else {
        await api("/v1/documents/" + detail.id + "/access", "PUT", {
          expected_version: detail.version,
          allowed_roles: roles,
          allowed_users: detail.allowed_users,
          note,
        });
        setResults(null);
        setNotice(
          "Document access updated. New searches use the current ACL; prior citations are stale.",
        );
        await inspect(detail.id);
      }
      setManaging("");
      await load();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  function rolePicker() {
    return (
      <fieldset className="live-role-options">
        <legend>Additional reader roles</legend>
        {["engineer", "approver", "auditor"].map((role) => (
          <label key={role}>
            <input
              type="checkbox"
              checked={roles.includes(role)}
              onChange={(e) =>
                setRoles(
                  e.target.checked
                    ? [...roles, role]
                    : roles.filter((r) => r !== role),
                )
              }
            />
            {role}
          </label>
        ))}
        <p>
          The author and organization owner/security administrators retain
          access. Others require an explicit role or user grant.
        </p>
      </fieldset>
    );
  }
  return (
    <section
      className="live-workspace ops-console"
      aria-label="Document library workspace"
    >
      <div className="live-hero">
        <div>
          <small>PERSISTED DOCUMENTS / ACCESS-CONTROLLED RETRIEVAL</small>
          <h2>Knowledge with an access boundary.</h2>
          <p>
            Upload text directly, or use the file queue below for PDF, DOCX and
            configured image OCR. Review extracted evidence before publication.
            Search authorized chunks with citations; semantic search and
            generated answers remain separate work.
          </p>
        </div>
        <button
          className="btn btn-primary"
          disabled={!canEdit || busy}
          onClick={() => {
            setReplacing(null);
            setUploading(true);
            setContent("");
            setFilename("");
            setTitle("");
            setRoles([]);
            setError("");
          }}
        >
          <Upload size={16} /> Upload text document
        </button>
      </div>
      <Alerts error={error} notice={notice} />
      {pendingUpload && (
        <div className="ops-alert" role="status">
          <p>
            An unacknowledged upload intent is saved in this tab. File contents
            were not stored in browser storage.
          </p>
          <button className="btn btn-outline" disabled={busy} onClick={recover}>
            Recover pending upload
          </button>
        </div>
      )}
      <ReferenceWithdrawals key={scope + ":withdrawals:" + referenceHistoryVersion} me={me} onReviewRevision={setRevisionReview} />
      <ReferencePublisher key={scope} me={me} document={detail} revising={revisionReview} onRevisionClosed={()=>setRevisionReview(null)} onRecorded={()=>{setRevisionReview(null);setReferenceHistoryVersion(value=>value+1);}} />
      <Suspense fallback={<p role="status">Loading document intake…</p>}>
        <IntakeQueue
          me={me}
          onPublished={(id) => {
            inspect(id);
            load();
          }}
        />
      </Suspense>
      <form className="live-search" onSubmit={search}>
        <label className="ops-search">
          <Search size={18} />
          <input
            required
            minLength={2}
            maxLength={1000}
            aria-label="Search authorized document text"
            placeholder="Search your authorized evidence…"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </label>
        <label className="live-search-diversity">
          <input
            type="checkbox"
            checked={onePerDocument}
            disabled={busy}
            onChange={(e) => setOnePerDocument(e.target.checked)}
          />
          One result per document
        </label>
        <button className="btn btn-primary" disabled={busy}>
          Search documents
        </button>
        <button
          className="btn btn-outline"
          type="button"
          onClick={() => {
            setResults(null);
            setQuery("");
          }}
        >
          Clear results
        </button>
      </form>
      {results !== null && (
        <section aria-label="Authorized search results">
          <h3>{results.length} matching chunks</h3>
          <p>{searchMethod} · no provider request.</p>
          {!results.length ? (
            <div className="ops-empty">
              No authorized text matched this query.
            </div>
          ) : (
            results.map((r: Row) => (
              <article className="live-citation" key={r.citation}>
                <header>
                  <strong>{r.title}</strong>
                  <small>
                    Score {r.score} · version {r.document_version}
                  </small>
                </header>
                <p>{r.excerpt}</p>
                <code>{r.citation}</code>
                <button
                  className="btn btn-outline"
                  onClick={() => verifyCitation(r)}
                >
                  Verify citation and inspect <ArrowRight size={15} />
                </button>
              </article>
            ))
          )}
        </section>
      )}
      <div className="live-grid">
        <section className="live-list" aria-label="Authorized documents">
          {loading ? (
            <p role="status">Loading authorized documents…</p>
          ) : !rows.length ? (
            <div className="ops-empty">
              <BookOpen size={28} />
              <h3>No documents in this view</h3>
              <p>Upload evidence or ask its owner for access.</p>
            </div>
          ) : (
            rows.map((d) => (
              <button
                key={d.id}
                className={detail?.id === d.id ? "selected" : ""}
                onClick={() => inspect(d.id)}
              >
                <strong>{d.title}</strong>
                <small>
                  {d.filename} · {d.byte_count.toLocaleString()} bytes ·{" "}
                  {d.language}
                </small>
                <small>
                  Version {d.version} ·{" "}
                  {d.allowed_roles.length
                    ? "Shared roles: " + d.allowed_roles.join(", ")
                    : "Author and administrators only"}
                </small>
              </button>
            ))
          )}
        </section>
        <article className="live-detail">
          {detail ? (
            <>
              <header>
                <div>
                  <small>AUTHORIZED SOURCE</small>
                  <h3>{detail.title}</h3>
                </div>
                <State value={detail.status} />
              </header>
              <p>
                {detail.filename} · {detail.byte_count.toLocaleString()} bytes ·
                version {detail.version}
              </p>
              <code className="live-hash">SHA-256 {detail.content_hash}</code>
              {detail.provenance && (
                <div className="ops-alert">
                  <strong>Reviewed file extraction</strong>
                  <p>
                    {detail.provenance.original_filename} ·{" "}
                    {detail.provenance.extraction.method} · original bytes{" "}
                    {detail.provenance.original_bytes} · published version{" "}
                    {detail.provenance.published_version}
                  </p>
                  <code className="live-hash">
                    Original SHA-256 {detail.provenance.original_sha256}
                  </code>
                  {!detail.provenance.current_version_matches && (
                    <p>
                      The current content or permissions changed after this
                      initial publication.
                    </p>
                  )}
                </div>
              )}
              {updateIntent && (
                <div className="ops-alert">
                  <p>
                    An unacknowledged content update is saved for this source.
                    Recover it before replacing it again.
                  </p>
                  <button
                    className="btn btn-outline"
                    disabled={busy}
                    onClick={recoverUpdate}
                  >
                    Recover pending update
                  </button>
                </div>
              )}
              <pre className="live-document">{detail.content}</pre>
              <DocumentCopyReview key={`${detail.id}:${detail.version}`} id={detail.id} version={detail.version} onOpen={inspect} />
              {canEdit && <QuotationReview
                key={`${me.user.org_id}:${me.user.id}:${me.environment}:${detail.id}:${detail.version}:${detail.content_hash}`}
                source={{ id: detail.id, version: detail.version, content_hash: detail.content_hash,
                  env: detail.env, content: detail.content }} />}

              {canEdit && <QuotationComparison
                key={`comparison:${me.user.org_id}:${me.user.id}:${me.environment}:${detail.id}:${detail.version}:${detail.content_hash}`}
                initial={{ id:detail.id, version:detail.version, content_hash:detail.content_hash,
                  env:detail.env, content:detail.content }} />}
              <div className="live-actions">
                {canEdit && detail.can_manage && (
                  <>
                    <button
                      className="btn btn-outline"
                      onClick={() => {
                        setRoles(detail.allowed_roles);
                        setManaging("access");
                        setNote("");
                      }}
                    >
                      <ShieldCheck size={16} /> Manage access
                    </button>
                    <button
                      className="btn btn-outline"
                      onClick={() => {
                        setReplacing(detail);
                        setUploading(true);
                        setContent("");
                        setFilename("");
                        setTitle(detail.title);
                        setLanguage(detail.language);
                        setNote("");
                        setError("");
                      }}
                    >
                      Replace content
                    </button>
                    <button
                      className="btn btn-outline"
                      onClick={() => {
                        setManaging("delete");
                        setNote("");
                      }}
                    >
                      Delete document
                    </button>
                  </>
                )}
              </div>
            </>
          ) : (
            <div className="ops-empty">
              <FileText size={30} />
              <h3>Inspect an authorized source</h3>
              <p>
                Choose a document or citation to read its stored content and
                version.
              </p>
            </div>
          )}
        </article>
      </div>
      <footer className="ops-pagination">
        <span>Page {Math.floor(offset / 20) + 1}</span>
        <button
          className="btn btn-outline"
          disabled={offset === 0}
          onClick={() => setOffset(Math.max(0, offset - 20))}
        >
          Previous documents
        </button>
        <button
          className="btn btn-outline"
          disabled={next === null}
          onClick={() => setOffset(next!)}
        >
          Next documents
        </button>
      </footer>
      <Suspense
        fallback={<p role="status">Loading retrieval quality tools…</p>}
      >
        <RetrievalQuality me={me} documents={rows} />
      </Suspense>
      {uploading && (
        <Modal
          title={
            replacing
              ? "Replace and reindex source content"
              : "Upload and index a UTF-8 document"
          }
          onClose={() => {
            if (!busy) {
              if (content) {
                pending.current = () => {
                  setUploading(false);
                  setContent("");
                };
                setLeave(true);
              } else setUploading(false);
            }
          }}
        >
          <form onSubmit={upload}>
            <label>
              Document file
              <input
                type="file"
                accept=".txt,.md,.csv,.json"
                onChange={(e) => choose(e.target.files?.[0])}
              />
            </label>
            <label>
              Document title
              <input
                required
                minLength={2}
                maxLength={120}
                value={title}
                onChange={(e) => setTitle(e.target.value)}
              />
            </label>
            <label>
              Language
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
              >
                <option>English</option>
                <option>Arabic</option>
                <option>Bilingual</option>
              </select>
            </label>
            {replacing ? (
              <>
                <p>
                  Replacing version {replacing.version}. Existing reader
                  permissions are preserved. Old chunks are replaced atomically;
                  previous content is not retained as a readable version.
                </p>
                <label>
                  Content update note
                  <textarea
                    required
                    minLength={5}
                    maxLength={500}
                    value={note}
                    onChange={(e) => setNote(e.target.value)}
                  />
                </label>
              </>
            ) : (
              rolePicker()
            )}
            <p>
              {filename || "No file selected"}. File content is submitted to
              your configured backend and stored in its database. Keep
              confidential data within your approved deployment.
            </p>
            {error && (
              <p className="error" role="alert">
                {error}
              </p>
            )}
            {refreshingSource && <p role="status">Write acknowledged. Refreshing indexed source details before review.</p>}
            <footer>
              <button className="btn btn-primary" disabled={busy || !content}>
                {busy
                  ? refreshingSource ? "Refreshing indexed source…" : "Indexing document…"
                  : replacing
                    ? "Replace and reindex document"
                    : "Upload and index document"}
              </button>
            </footer>
          </form>
        </Modal>
      )}
      {managing && detail && (
        <Modal
          title={
            managing === "delete"
              ? "Delete this document?"
              : "Manage document readers"
          }
          onClose={() => {
            if (!busy) setManaging("");
          }}
        >
          <form onSubmit={manage}>
            {managing === "access" ? (
              rolePicker()
            ) : (
              <p>
                Content and chunks will be removed from active storage and
                search. Metadata and audit evidence remain. Backup/WAL erasure
                is a deployment responsibility.
              </p>
            )}
            <label>
              Access / deletion note
              <textarea
                required
                minLength={5}
                maxLength={500}
                value={note}
                onChange={(e) => setNote(e.target.value)}
              />
            </label>
            {error && (
              <p className="error" role="alert">
                {error}
              </p>
            )}
            <footer>
              <button
                className="btn btn-outline"
                type="button"
                disabled={busy}
                onClick={() => setManaging("")}
              >
                Cancel
              </button>
              <button className="btn btn-primary" disabled={busy}>
                Confirm {managing === "delete" ? "deletion" : "access change"}
              </button>
            </footer>
          </form>
        </Modal>
      )}
      {leave && (
        <Modal
          title="Discard the selected document draft?"
          onClose={() => setLeave(false)}
        >
          <p>
            The file has not been uploaded. Keep editing or discard the draft
            before leaving.
          </p>
          <footer>
            <button className="btn btn-outline" onClick={() => setLeave(false)}>
              Keep editing
            </button>
            <button
              className="btn btn-primary"
              onClick={() => {
                setLeave(false);
                pending.current();
              }}
            >
              Discard draft and continue
            </button>
          </footer>
        </Modal>
      )}
    </section>
  );
}
