export const workspaceResources = [
  { key: "overview", path: "overview", label: "Workspace overview", array: false },
  { key: "agents", path: "agents", label: "Agent registry", array: true },
  { key: "tools", path: "tools", label: "Tools", array: true },
  { key: "policies", path: "policies", label: "Policies", array: true },
  { key: "actions", path: "actions", label: "Recent actions", array: true },
  { key: "audit", path: "audit-events", label: "Recent audit feed", array: true },
  { key: "evaluations", path: "evaluations", label: "Policy evaluations", array: true },
  { key: "incidents", path: "incidents", label: "Incidents", array: true },
  { key: "settings", path: "settings", label: "Workspace settings", array: false },
  { key: "operations", path: "operations", label: "Operations summary", array: false },
] as const;
export type WorkspaceResource = typeof workspaceResources[number]["key"];

export const WORKSPACE_READ_TIMEOUT_MS = 8000;

export async function readWorkspace(
  read: (path: string, signal: AbortSignal) => Promise<unknown>,
  timeoutMs = WORKSPACE_READ_TIMEOUT_MS,
) {
  const results = await Promise.allSettled(workspaceResources.map(async r => {
    const controller = new AbortController();
    let timer: ReturnType<typeof setTimeout> | undefined;
    const deadline = new Promise<never>((_, reject) => {
      timer = setTimeout(() => {
        reject(new Error("Workspace read deadline exceeded"));
        controller.abort();
      }, timeoutMs);
    });
    try {
      // The race also bounds a reader that does not honor cancellation.
      return await Promise.race([Promise.resolve().then(() => read("/v1/" + r.path, controller.signal)), deadline]);
    } finally {
      clearTimeout(timer);
    }
  }));
  const values: Partial<Record<WorkspaceResource, any>> = {};
  const failed: WorkspaceResource[] = [];
  workspaceResources.forEach((resource, index) => {
    const result = results[index];
    const value = result.status === "fulfilled" ? result.value : undefined;
    const shape = resource.array ? Array.isArray(value) : value !== null && typeof value === "object" && !Array.isArray(value);
    const counts = (keys: string[]) => keys.every(key =>
      Number.isSafeInteger((value as any)?.[key]) && (value as any)[key] >= 0);
    const summary = resource.key === "overview" ? counts(["actions", "pending"]) :
      resource.key === "operations" ? Array.isArray((value as any)?.checks) && counts(["expired_sessions", "expired_exports"]) :
      resource.key === "settings" ? ["reference", "opa"].includes((value as any)?.policy_engine) : true;
    if (result.status === "fulfilled" && shape && summary) values[resource.key] = value;
    else failed.push(resource.key);
  });
  return { values, failed };
}

export function resourceLabel(key: WorkspaceResource) {
  return workspaceResources.find(r => r.key === key)!.label;
}
