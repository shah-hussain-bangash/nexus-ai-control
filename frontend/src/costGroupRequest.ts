export type CostGroup = { id: string; label: string };
export function costGroupRequest(
  version: number,
  groups: CostGroup[],
  models: { id: string; version: number }[],
  assignments: Record<string, string>,
  note: string,
) {
  if (!Number.isSafeInteger(version) || version < 0)
    throw Error("Reload the current mapping.");
  if (
    note.trim().length < 10 ||
    note.length > 1000 ||
    /[\u0000-\u001f\u007f]/.test(note)
  )
    throw Error("Use a visible 10–1000 character mapping reason.");
  const ids = new Set<string>(),
    labels = new Set<string>();
  if (groups.length > 20) throw Error("Use at most 20 cost groups.");
  for (const group of groups) {
    const label = group.label.trim().toLowerCase();
    if (
      !/^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$/.test(group.id) ||
      ids.has(group.id) ||
      labels.has(label) ||
      ["unassigned", "all routes", "total"].includes(label) ||
      label.length < 2 ||
      group.label.length > 80 ||
      /[\u0000-\u001f\u007f]/.test(group.label)
    )
      throw Error(
        "Use unique visible group names and identifiers; summary names are reserved.",
      );
    ids.add(group.id);
    labels.add(label);
  }
  const inventory = new Map(models.map((model) => [model.id, model]));
  const members = Object.entries(assignments).filter(([, group]) => !!group);
  if (members.length > 200) throw Error("Assign at most 200 model routes.");
  for (const [id, group] of members) {
    const model = inventory.get(id);
    if (
      !ids.has(group) ||
      !model ||
      !Number.isSafeInteger(model.version) ||
      model.version < 1
    )
      throw Error("Reload the inventory and remove unavailable assignments.");
  }
  return {
    expected_version: version,
    note: note.trim(),
    groups: groups.map((group) => {
      const selected = members.filter(([, id]) => id === group.id);
      if (selected.length > 100)
        throw Error("Assign at most 100 routes per group.");
      return {
        id: group.id,
        label: group.label.trim(),
        models: selected.map(([id]) => ({
          model_id: id,
          expected_model_version: inventory.get(id)!.version,
        })),
      };
    }),
  };
}
