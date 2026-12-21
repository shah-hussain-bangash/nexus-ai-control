import { useEffect, useRef, useState } from "react";
import { api } from "./api";
import { readDelivery, saveDelivery, clearDelivery } from "./referenceDelivery";
import {
  checkedReviewEvent,
  reviewRevisionDraft,
  confirmReviewEvent,
  checkedReviewReceipt,
  reviewRejectedPermanently,
  type ReviewedReferenceEvent,
} from "./referenceRevision";
import type { PublishedReference } from "./referenceWithdrawal";
import { sessionContext } from "./sessionContext";
import { liveIntentScope } from "./liveIntent";
import {
  referenceAccessDirectory,
  type ReferenceAccess,
} from "./referenceAccess";
import { publicationSource, publicationDraft } from "./referencePublication";
type Row = Record<string, any>;
const message = (e: unknown) =>
  e instanceof Error
    ? e.message
    : "Reference publication could not be confirmed.";
export function ReferencePublisher({
  me,
  document,
  revising = null,
  onRevisionClosed,
  onRecorded,
}: {
  me: Row;
  document: Row | null;
  revising?: PublishedReference | null;
  onRevisionClosed?: () => void;
  onRecorded?: () => void;
}) {
  const enabled =
    me.mode === "local" &&
    me.synthetic &&
    me.permissions?.includes("policy") &&
    me.permissions?.includes("members");
  const scope = liveIntentScope(
    "reference-publication",
    me.user.org_id,
    me.user.id,
    me.environment,
  );
  const [members, setMembers] = useState<ReferenceAccess[]>([]),
    [subjects, setSubjects] = useState<string[]>([]);
  const [chunk, setChunk] = useState("1"),
    [minutes, setMinutes] = useState("10"),
    [pin, setPin] = useState<ReturnType<typeof publicationSource> | null>(null);
  const [preview, setPreview] = useState<ReviewedReferenceEvent | null>(null),
    [pending, setPending] = useState<ReviewedReferenceEvent | null>(null);
  const [reviewed, setReviewed] = useState(false),
    [loading, setLoading] = useState(true),
    [reading, setReading] = useState(false),
    [saving, setSaving] = useState(false);
  const [blocked, setBlocked] = useState(false),
    [error, setError] = useState(""),
    [notice, setNotice] = useState("");
  const [revisionInvalid, setRevisionInvalid] = useState(false);
  const [receipt, setReceipt] = useState<Row | null>(null),
    [clock, setClock] = useState(Date.now());
  const active = useRef(false),
    loads = useRef(0),
    reads = useRef(0);
  const busy = loading || reading || saving,
    producer = members.some(
      (m) => m.id === me.user.id && m.active && m.producer,
    );
  const consumers = members.filter((m) => m.active && m.consumer);
  const docKey = JSON.stringify([
    document?.id,
    document?.version,
    document?.content_hash,
  ]);
  useEffect(() => {
    active.current = true;
    const unsubscribe = sessionContext.subscribe(() => {
      loads.current++;
      reads.current++;
      setMembers([]);
      setSubjects([]);
      setPin(null);
      setPreview(null);
      setPending(null);
      setReceipt(null);
      setNotice("");
      setError("");
      setBlocked(true);
      setLoading(false);
      setReading(false);
      setSaving(false);
    });
    if (enabled) void refresh();
    return () => {
      active.current = false;
      loads.current++;
      reads.current++;
      unsubscribe();
    };
  }, [scope, enabled]);
  useEffect(() => {
    reads.current++;
    setPin(null);
    setPreview(null);
    setReviewed(false);
    setReading(false);
    setChunk("1");
  }, [docKey]);
  useEffect(() => {
    reads.current++;
    setPin(null);
    setPreview(null);
    setReviewed(false);
    setReading(false);
    setSubjects([]);
    setRevisionInvalid(false);
  }, [revising]);
  useEffect(() => {
    setPreview(null);
    setReviewed(false);
  }, [subjects, minutes, chunk]);
  useEffect(() => {
    if (!preview && !pending) return;
    setClock(Date.now());
    const timer = setInterval(() => setClock(Date.now()), 1000);
    return () => clearInterval(timer);
  }, [preview, pending]);
  async function refresh() {
    const ticket = ++loads.current,
      snapshot = sessionContext.capture();
    const current = () =>
      active.current &&
      loads.current === ticket &&
      sessionContext.current(snapshot);
    setLoading(true);
    setError("");
    setNotice("");
    setPin(null);
    setPreview(null);
    setReviewed(false);
    setSubjects([]);
    try {
      const saved = readDelivery(sessionStorage, scope, checkedReviewEvent);
      if (current()) {
        setPending(saved);
        setBlocked(false);
      }
      const [directory, grants] = await Promise.all([
        api("/v1/member-admin"),
        api("/v1/reference-evidence/entitlements"),
      ]);
      const rows = referenceAccessDirectory(directory, grants);
      if (current()) setMembers(rows);
    } catch (e) {
      if (current()) {
        setBlocked(true);
        setError(message(e));
      }
    } finally {
      if (current()) setLoading(false);
    }
  }
  async function inspect() {
    if (!document || busy || pending || blocked || !producer || revisionInvalid)
      return;
    const ticket = ++reads.current,
      snapshot = sessionContext.capture(),
      selected = { ...document };
    const current = () =>
      active.current &&
      reads.current === ticket &&
      sessionContext.current(snapshot);
    setReading(true);
    setPin(null);
    setPreview(null);
    setReviewed(false);
    setError("");
    try {
      if (!/^[1-9][0-9]{0,9}$/.test(chunk) || Number(chunk) > 2147483647)
        throw Error("Choose a positive passage number.");
      const value = await api(
        "/v1/documents/" +
          encodeURIComponent(selected.id) +
          "/citations/" +
          selected.version +
          "/" +
          chunk,
      );
      const result = publicationSource(selected, value, Number(chunk));
      if (current()) setPin(result);
    } catch (e) {
      if (current()) setError(message(e));
    } finally {
      if (current()) setReading(false);
    }
  }
  function prepare() {
    setError("");
    setReceipt(null);
    setNotice("");
    try {
      if (
        !pin ||
        !producer ||
        revisionInvalid ||
        subjects.some((id) => !consumers.some((m) => m.id === id))
      )
        throw Error(
          "Read the selected passage and choose explicitly granted consumers.",
        );
      setPreview(
        revising
          ? reviewRevisionDraft(
              revising,
              pin.source,
              subjects,
              minutes,
              me.user.id,
            )
          : publicationDraft(pin.source, subjects, minutes),
      );
      setReviewed(false);
    } catch (e) {
      setError(message(e));
    }
  }
  async function deliver(original?: ReviewedReferenceEvent) {
    if (busy || blocked) return;
    const snapshot = sessionContext.capture();
    const current = () => active.current && sessionContext.current(snapshot);
    let event: ReviewedReferenceEvent | null = null;
    setError("");
    setNotice("");
    try {
      if (original)
        event = saveDelivery(
          sessionStorage,
          scope,
          original,
          checkedReviewEvent,
        );
      else {
        if (!preview || !producer || revisionInvalid)
          throw Error(
            "Prepare and review the original reference metadata before publishing.",
          );
        event = saveDelivery(
          sessionStorage,
          scope,
          confirmReviewEvent(preview, reviewed),
          checkedReviewEvent,
        );
      }
      setPending(event);
      setSaving(true);
      const result = checkedReviewReceipt(
        await api("/v1/reference-evidence/events", "POST", event),
        event,
      );
      if (!current()) return;
      clearDelivery(sessionStorage, scope, event, checkedReviewEvent);
      setPending(readDelivery(sessionStorage, scope, checkedReviewEvent));
      setPreview(null);
      setReviewed(false);
      setPin(null);
      setReceipt(result);
      onRecorded?.();
      setNotice(
        "Original reference event receipt confirmed. This does not approve a purchase or prove that the evidence remains current.",
      );
    } catch (e) {
      if (!current()) return;
      if (reviewRejectedPermanently(e)) {
        try {
          if (event)
            clearDelivery(sessionStorage, scope, event, checkedReviewEvent);
          setPending(readDelivery(sessionStorage, scope, checkedReviewEvent));
          setPreview(null);
          setReviewed(false);
          setPin(null);
          if (revising) setRevisionInvalid(true);
          setError(
            "The server refused this original review metadata: " +
              message(e) +
              ". No new reference review is confirmed. " +
              (revising
                ? "Refresh published history and reselect the current revision before another review."
                : "Read the current source again and prepare a fresh publication preview."),
          );
        } catch (storageError) {
          setBlocked(true);
          setError(message(storageError));
        }
      } else {
        try {
          setPending(readDelivery(sessionStorage, scope, checkedReviewEvent));
        } catch {
          setBlocked(true);
        }
        setError(
          message(e) +
            " Resolve any saved original delivery before publishing another event.",
        );
      }
    } finally {
      if (current()) setSaving(false);
    }
  }
  if (!enabled) return null;
  const locked = busy || blocked || !!pending || revisionInvalid;
  return (
    <section
      className="panel runtime-card"
      aria-label="Reference evidence publication"
    >
      <h2>
        {revising
          ? "Review next reference revision"
          : "Publish reference evidence"}
      </h2>
      {revising && (
        <div
          className="ops-alert"
          aria-label="Reference revision being reviewed"
        >
          <p>
            Evidence {revising.evidence_id}: recorded revision{" "}
            {revising.revision} ({revising.status}) → proposed revision{" "}
            {revising.revision + 1}. Previous source{" "}
            {revising.source.document_id} · version{" "}
            {revising.source.document_version} · passage {revising.source.chunk}
            . Previous recipients:{" "}
            {revising.subject_ids
              .map((id) => members.find((m) => m.id === id)?.name || id)
              .join(", ")}
            .
          </p>
          <p>
            A new review does not reactivate older workflow pins or retry their
            purchases. Read the current source and explicitly select the new
            recipients.
          </p>
          <button
            className="btn"
            type="button"
            disabled={busy || !!pending}
            onClick={onRevisionClosed}
          >
            Close revision review
          </button>
        </div>
      )}
      {revisionInvalid && (
        <p role="alert">
          Refresh your published history and reselect its current revision. This
          rejected review will not be replaced automatically.
        </p>
      )}
      <p>
        Local synthetic review metadata only. This records a producer assertion
        about an existing NEXUS document; it does not authenticate a native NAWA
        review or approve an action.
      </p>
      <button
        type="button"
        className="btn"
        disabled={busy}
        onClick={() => void refresh()}
      >
        Refresh publication access
      </button>
      {!loading && !producer && (
        <p>
          An explicit producer grant is required. Review Reference application
          access in Workspace settings; being an owner does not grant
          publication access.
        </p>
      )}
      {error && (
        <p className="ops-alert error" role="alert">
          {error}
        </p>
      )}
      {notice && <p role="status">{notice}</p>}
      {pending ? (
        <div className="ops-alert" role="status">
          <p>
            Original metadata delivery awaiting confirmation: evidence{" "}
            {pending.evidence_id}, revision {pending.revision}. The tab retains
            its source identifiers, hashes, recipients and expiry, without
            document text. Closing this panel does not cancel delivery.
          </p>
          <p>
            Original expiry:{" "}
            {new Date(pending.expires_at * 1000).toLocaleString()}.{" "}
            {pending.expires_at * 1000 <= clock
              ? "Ask the server to resolve the original receipt or expiry."
              : "Retry uses the same immutable metadata."}
          </p>
          <button
            className="btn btn-outline"
            disabled={busy || blocked}
            onClick={() => void deliver(pending)}
          >
            Retry original metadata delivery
          </button>
        </div>
      ) : (
        <>
          {!document ? (
            <p>
              Inspect a document in the library below to prepare its reference
              review.
            </p>
          ) : (
            <p>
              Selected source: <strong>{document.title}</strong> · version{" "}
              {document.version}.
            </p>
          )}
          <fieldset disabled={locked || !producer || !document}>
            <legend>Source and recipients</legend>
            <label>
              Reference passage number
              <input
                type="number"
                min={1}
                max={2147483647}
                step={1}
                value={chunk}
                onChange={(e) => {
                  setChunk(e.target.value);
                  setPin(null);
                }}
              />
            </label>
            <button
              type="button"
              className="btn"
              onClick={() => void inspect()}
            >
              Read publication passage
            </button>
            {pin && (
              <blockquote aria-label="Publication source passage">
                {pin.excerpt}
              </blockquote>
            )}
            <fieldset>
              <legend>Explicit reference consumers (choose 1–30)</legend>
              {consumers.map((member) => (
                <label key={member.id}>
                  <input
                    type="checkbox"
                    checked={subjects.includes(member.id)}
                    disabled={
                      !subjects.includes(member.id) && subjects.length >= 30
                    }
                    onChange={(e) =>
                      setSubjects((ids) =>
                        e.target.checked
                          ? [...ids, member.id]
                          : ids.filter((id) => id !== member.id),
                      )
                    }
                  />{" "}
                  Consumer: {member.name}
                </label>
              ))}
              {!loading && !consumers.length && (
                <p>No active consumers have an explicit reference grant.</p>
              )}
            </fieldset>
            <p>
              Consumer access does not grant document access. Each consumer
              still needs independent permission to read this source when
              requesting or reviewing work.
            </p>
            <label>
              Reference lifetime in minutes
              <input
                type="number"
                min={5}
                max={60}
                step={1}
                value={minutes}
                onChange={(e) => setMinutes(e.target.value)}
              />
            </label>
            <button
              className="btn btn-outline"
              type="button"
              disabled={!pin || !subjects.length}
              onClick={prepare}
            >
              Preview publication metadata
            </button>
          </fieldset>
          {preview && (
            <section
              aria-label="Exact reference publication review"
              className="ops-alert"
            >
              <h3>Review original metadata</h3>
              <p>
                Evidence {preview.evidence_id} · revision {preview.revision}.
                Source {preview.source.document_id} · version{" "}
                {preview.source.document_version} · passage{" "}
                {preview.source.chunk}.
              </p>
              <p>
                Recipients:{" "}
                {preview.subject_ids
                  .map((id) => members.find((m) => m.id === id)?.name || id)
                  .join(", ")}
                . Expires {new Date(preview.expires_at * 1000).toLocaleString()}
                .
              </p>
              <p>
                Only identifiers and hashes will be delivered. The pinned
                passage above is not copied into the event.
              </p>
              <label>
                <input
                  type="checkbox"
                  checked={reviewed}
                  disabled={locked}
                  onChange={(e) => setReviewed(e.target.checked)}
                />{" "}
                I reviewed this passage, the selected recipients and exact
                reference metadata.
              </label>
              <div className="live-actions">
                <button
                  type="button"
                  className="btn"
                  disabled={locked}
                  onClick={() => {
                    setPreview(null);
                    setReviewed(false);
                  }}
                >
                  Discard publication preview
                </button>
                <button
                  type="button"
                  className="btn btn-primary"
                  disabled={
                    locked || !reviewed || preview.expires_at * 1000 <= clock
                  }
                  onClick={() => void deliver()}
                >
                  Publish reviewed reference metadata
                </button>
              </div>
            </section>
          )}
        </>
      )}
      {receipt && (
        <div className="ops-alert" aria-label="Reference publication receipt">
          <p>
            Recorded evidence {receipt.evidence_id} · revision{" "}
            {receipt.revision} · receipt status {receipt.status}.
            {receipt.replayed
              ? " Original delivery receipt recovered."
              : " New reference event recorded."}
          </p>
          <p>
            Consumers can inspect eligible evidence in Agent execution. Current
            permissions, expiry and both independent approval gates still apply.
            Owners can review new revisions or withdrawals from their published
            history. Producers retain the existing reference event API.
          </p>
        </div>
      )}
    </section>
  );
}
