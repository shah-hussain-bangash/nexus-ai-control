export type ReferenceAccess = {
  id: string;
  name: string;
  email: string;
  active: boolean;
  role: string;
  version: number;
  producer: boolean;
  consumer: boolean;
};
type Row = Record<string, unknown>;
const opaque = /^[A-Za-z0-9_-]{1,64}$/;
function row(value: unknown): Row {
  if (!value || typeof value !== "object" || Array.isArray(value))
    throw Error(
      "Reference access response is incomplete. Refresh before editing.",
    );
  return value as Row;
}
export function referenceAccessDirectory(
  directory: unknown,
  entitlements: unknown,
): ReferenceAccess[] {
  const people = row(directory).items,
    grants = row(entitlements).items;
  if (
    !Array.isArray(people) ||
    people.length > 200 ||
    !Array.isArray(grants) ||
    grants.length > 200
  )
    throw Error("Reference access directory is invalid.");
  const byId = new Map<
    string,
    { version: number; producer: boolean; consumer: boolean }
  >();
  for (const value of grants) {
    const grant = row(value);
    if (
      typeof grant.user_id !== "string" ||
      !opaque.test(grant.user_id) ||
      byId.has(grant.user_id) ||
      !Number.isSafeInteger(grant.version) ||
      Number(grant.version) < 1 ||
      typeof grant.producer !== "boolean" ||
      typeof grant.consumer !== "boolean"
    )
      throw Error(
        "Reference grant metadata is invalid. Refresh before editing.",
      );
    byId.set(grant.user_id, {
      version: grant.version as number,
      producer: grant.producer,
      consumer: grant.consumer,
    });
  }
  const seen = new Set<string>();
  return people.map((value) => {
    const member = row(value);
    if (
      typeof member.id !== "string" ||
      !opaque.test(member.id) ||
      seen.has(member.id) ||
      typeof member.name !== "string" ||
      !member.name ||
      typeof member.email !== "string" ||
      typeof member.role !== "string" ||
      typeof member.active !== "boolean"
    )
      throw Error(
        "Reference member metadata is invalid. Refresh before editing.",
      );
    seen.add(member.id);
    const current = byId.get(member.id) || {
      version: 0,
      producer: false,
      consumer: false,
    };
    return {
      id: member.id,
      name: member.name,
      email: member.email,
      role: member.role,
      active: member.active,
      ...current,
    };
  });
}
export function referenceAccessChange(
  member: ReferenceAccess,
  producer: boolean,
  consumer: boolean,
  note: string,
  reviewed: boolean,
) {
  if (
    !member.active ||
    !opaque.test(member.id) ||
    !Number.isSafeInteger(member.version) ||
    member.version < 0 ||
    member.version >= Number.MAX_SAFE_INTEGER
  )
    throw Error(
      "Select a current active workspace member and refresh their grant version.",
    );
  if (
    typeof producer !== "boolean" ||
    typeof consumer !== "boolean" ||
    reviewed !== true ||
    note.trim().length < 5 ||
    note.length > 500 ||
    /[\u0000-\u001f\u007f]/.test(note)
  )
    throw Error(
      "Review the exact access change and add a visible one-line reason.",
    );
  if (producer === member.producer && consumer === member.consumer)
    throw Error("Choose an access change before saving.");
  return {
    expected_version: member.version,
    producer,
    consumer,
    note: note.trim(),
  };
}
export function referenceAccessAcknowledged(
  value: unknown,
  member: ReferenceAccess,
  change: ReturnType<typeof referenceAccessChange>,
) {
  const result = row(value);
  if (
    result.user_id !== member.id ||
    result.version !== change.expected_version + 1 ||
    result.producer !== change.producer ||
    result.consumer !== change.consumer
  )
    throw Error(
      "The reference access change could not be confirmed. Refresh saved access before making another change.",
    );
  return result;
}
