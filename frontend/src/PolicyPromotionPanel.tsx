import { useState } from "react";
import { api } from "./api";
import { sessionContext, type ContextSnapshot } from "./sessionContext";
import { liveIntentScope, sendLiveIntent } from "./liveIntent";
import { readRecovery, acknowledgeRecovery } from "./inferenceRecovery";
type Row = Record<string, any>;
const BASE = "/v1/environment-policy-promotions";
export function PolicyPromotionPanel({
  me,
  targets,
}: {
  me: Row;
  targets: { key: string; state: string; owner_assigned?: boolean }[];
}) {
  const scope = liveIntentScope(
    "policy-promotion",
    me.user.org_id,
    me.user.id,
    "staging",
  );
  const [target, setTarget] = useState(""),
    [confirmation, setConfirmation] = useState(""),
    [reason, setReason] = useState(""),
    [busy, setBusy] = useState(false),
    [message, setMessage] = useState("");
  const [preview, setPreview] = useState<{
    value: Row;
    snapshot: ContextSnapshot;
  } | null>(null);
  const [pending, setPending] = useState(() =>
    readRecovery(sessionStorage, scope),
  );
  async function inspect() {
    const snapshot = sessionContext.capture();
    setBusy(true);
    setMessage("");
    setPreview(null);
    setConfirmation("");
    try {
      const value = await api(BASE + "/preview", "POST", {
        target_environment: target,
      });
      if (sessionContext.current(snapshot)) setPreview({ value, snapshot });
    } catch (e) {
      if (sessionContext.current(snapshot)) setMessage((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function apply() {
    if (!preview || !sessionContext.current(preview.snapshot)) return;
    const snapshot = preview.snapshot;
    const body = {
      target_environment: preview.value.target_environment,
      preview_digest: preview.value.preview_digest,
      confirmation,
      reason: reason.trim(),
    };
    setBusy(true);
    setMessage("");
    try {
      const result = await sendLiveIntent<Row & { id: string; status: string }>(
        sessionStorage,
        scope,
        body,
        (key) => api(BASE, "POST", body, key),
      );
      if (sessionContext.current(snapshot)) {
        setPreview(null);
        setConfirmation("");
        setMessage(
          `Local target policy version ${result.target_policy_version} applied. Previous policy retained. Receipt: ${result.id}`,
        );
      }
    } catch (e) {
      if (sessionContext.current(snapshot)) setMessage((e as Error).message);
    } finally {
      setPending(readRecovery(sessionStorage, scope));
      setBusy(false);
    }
  }
  async function resolve(cancel = false) {
    if (!pending) return;
    const snapshot = sessionContext.capture();
    setBusy(true);
    setMessage("");
    try {
      const result = await api(
        BASE + (cancel ? "/cancel" : "/recover"),
        "POST",
        { key: pending.key },
      );
      if (sessionContext.current(snapshot)) {
        acknowledgeRecovery(sessionStorage, scope, pending, result);
        setPending(null);
        setPreview(null);
        setMessage(
          result.status === "cancelled"
            ? "Unapplied promotion cancelled. Late submissions cannot apply it."
            : `Original promotion recovered; target policy version ${result.target_policy_version}. Receipt: ${result.id}`,
        );
      }
    } catch (e) {
      if (sessionContext.current(snapshot)) setMessage((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  const visible = preview && sessionContext.current(preview.snapshot);
  return (
    <details className="ops-card">
      <summary>Promote local business approval limits from staging</summary>
      <p>
        Owner review only. The target must be active, assigned to you, and have
        no unfinished work or selected sessions. This copies approval and
        maximum purchase limits; it can enable purchasing. It does not copy
        grants, credentials, records or other settings.
      </p>
      <label>
        Local target environment
        <select
          value={target}
          disabled={busy || !!pending}
          onChange={(e) => {
            setTarget(e.target.value);
            setPreview(null);
          }}
        >
          <option value="">Choose a target</option>
          {targets
            .filter(
              (t) =>
                t.key !== "staging" && t.state === "active" && t.owner_assigned,
            )
            .map((t) => (
              <option key={t.key} value={t.key}>
                {t.key}
              </option>
            ))}
        </select>
      </label>
      <button
        className="btn btn-outline"
        disabled={busy || !!pending || !target}
        onClick={inspect}
      >
        Preview limit changes
      </button>
      {message && (
        <p className="ops-alert" role="status">
          {message}
        </p>
      )}
      {pending && (
        <p>
          An unacknowledged promotion is saved in this tab.{" "}
          <button disabled={busy} onClick={() => resolve()}>
            Recover original promotion
          </button>{" "}
          <button disabled={busy} onClick={() => resolve(true)}>
            Cancel unapplied promotion
          </button>{" "}
          Cancellation preserves any promotion already applied.
        </p>
      )}
      {visible && (
        <div>
          <h3>Review limits for {preview.value.target_environment}</h3>
          <table>
            <thead>
              <tr>
                <th>Limit (USD)</th>
                <th>Current target</th>
                <th>Proposed from staging</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <th>Approval required above</th>
                <td>{preview.value.target_policy.threshold}</td>
                <td>{preview.value.source_policy.threshold}</td>
              </tr>
              <tr>
                <th>Maximum purchase amount</th>
                <td>{preview.value.target_policy.maximum}</td>
                <td>{preview.value.source_policy.maximum}</td>
              </tr>
            </tbody>
          </table>
          {preview.value.enables_purchasing && (
            <p role="alert">
              The target currently has purchasing disabled. Applying these
              limits can enable purchasing under its existing or future grants.
            </p>
          )}
          {preview.value.raises_approval_threshold && (
            <p>
              Raising the approval threshold permits more purchases without an
              amount-based approval.
            </p>
          )}
          {preview.value.raises_maximum && (
            <p>The maximum permitted purchase amount increases.</p>
          )}
          <p>
            Four reference-policy boundary checks passed. Target policy version{" "}
            {preview.value.target_policy.version} will be retained and replaced
            by version {preview.value.target_policy.version + 1}. These checks
            are not deployment acceptance.
          </p>
          <label>
            Review reason
            <input
              value={reason}
              maxLength={500}
              disabled={busy || !!pending}
              onChange={(e) => setReason(e.target.value)}
            />
          </label>
          <label>
            Type APPLY BUSINESS POLICY TO {preview.value.target_environment}
            <input
              value={confirmation}
              disabled={busy || !!pending}
              onChange={(e) => setConfirmation(e.target.value)}
            />
          </label>
          <button
            className="btn btn-primary"
            disabled={
              busy ||
              !!pending ||
              reason.trim().length < 5 ||
              confirmation !==
                "APPLY BUSINESS POLICY TO " + preview.value.target_environment
            }
            onClick={apply}
          >
            Apply reviewed local policy
          </button>
        </div>
      )}
    </details>
  );
}
