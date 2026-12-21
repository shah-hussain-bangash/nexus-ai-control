export type MetadataStore = Pick<Storage, "getItem" | "setItem" | "removeItem">;
export function readDelivery<T>(
  storage: MetadataStore,
  scope: string,
  check: (value: unknown) => T,
): T | null {
  const raw = storage.getItem(scope);
  if (raw === null) return null;
  if (raw.length > 16384)
    throw Error(
      "Saved reference metadata is too large. Resolve the original delivery before proceeding.",
    );
  const record = JSON.parse(raw);
  if (
    !record ||
    typeof record !== "object" ||
    Array.isArray(record) ||
    Object.keys(record).sort().join(",") !== "event,scope,version" ||
    record.version !== 1 ||
    record.scope !== scope
  )
    throw Error(
      "Saved reference delivery belongs to another context or format.",
    );
  return check(record.event);
}
export function saveDelivery<T>(
  storage: MetadataStore,
  scope: string,
  event: T,
  check: (value: unknown) => T,
): T {
  const next = check(event),
    prior = readDelivery(storage, scope, check);
  if (prior && JSON.stringify(prior) !== JSON.stringify(next))
    throw Error("Resolve the original reference delivery before replacing it.");
  const value = JSON.stringify({ version: 1, scope, event: next });
  if (value.length > 16384)
    throw Error("Reference metadata exceeds this tab's delivery bound.");
  storage.setItem(scope, value);
  if (storage.getItem(scope) !== value)
    throw Error(
      "The tab could not retain the original metadata for delivery recovery.",
    );
  return next;
}
export function clearDelivery<T>(
  storage: MetadataStore,
  scope: string,
  event: T,
  check: (value: unknown) => T,
) {
  const current = readDelivery(storage, scope, check);
  if (current && JSON.stringify(current) === JSON.stringify(check(event)))
    storage.removeItem(scope);
}
