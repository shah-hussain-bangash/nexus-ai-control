"""Classify a worker completion against its persisted claim identity."""


def completion_state(action, *, attempt, lease_until, timestamp):
    if (action is None or action.status != 'executing'
            or action.attempts != attempt or action.lease_until != lease_until):
        return 'superseded'
    return 'expired' if lease_until <= timestamp else 'current'
