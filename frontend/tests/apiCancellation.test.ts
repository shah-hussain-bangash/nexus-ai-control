import { test } from "node:test";
import assert from "node:assert/strict";
import { api } from "../src/api.ts";
import { sessionContext } from "../src/sessionContext.ts";

test("cancellation during body reading rejects before late auth errors can clear context", async () => {
  const originalFetch = globalThis.fetch;
  const controller = new AbortController();
  sessionContext.adopt({
    user: { id: "test-user", org_id: "test-workspace" }, environment: "staging",
    runtime_context: {
      user_id: "test-user", workspace_id: "test-workspace", environment: "staging",
      revision: 1, binding_id: "11111111-1111-1111-1111-111111111111",
    },
  });
  const snapshot = sessionContext.capture();
  let finishBody!: (value: unknown) => void;
  let bodyStarted!: () => void;
  const started = new Promise<void>(resolve => { bodyStarted = resolve; });
  globalThis.fetch = async (_input, options) => {
    assert.equal(options?.signal, controller.signal);
    return {
      ok: false, status: 401,
      json: () => { bodyStarted(); return new Promise(resolve => { finishBody = resolve; }); },
    } as unknown as Response;
  };
  try {
    const pending = api("/v1/overview", "GET", undefined, undefined, controller.signal);
    await started;
    controller.abort();
    finishBody({ error: { code: "AUTH_REQUIRED", message: "Late synthetic auth response" } });
    await assert.rejects(pending, { name: "AbortError" });
    assert.equal(sessionContext.current(snapshot), true);
    assert.equal(sessionContext.capture().context?.workspace_id, "test-workspace");
  } finally {
    globalThis.fetch = originalFetch;
    sessionContext.clear();
  }
});
