"""Conservative process ancestry for native tests; never infer ownership from PID alone."""


def scoped_descendants(root, parents, created_at):
    root_time = created_at(root)
    if root_time is None:
        raise RuntimeError('Cannot verify the owned launcher creation time')
    owned = {root: root_time}
    while True:
        extra = {}
        for pid, parent in parents.items():
            if pid in owned or parent not in owned:
                continue
            created = created_at(pid)
            # An older process can retain a recycled parent's numeric PID.
            # Inaccessible/gone processes are not adopted or traversed.
            if created is not None and created >= owned[parent]:
                extra[pid] = created
        if not extra:
            return owned
        owned.update(extra)
