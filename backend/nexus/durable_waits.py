"""Persisted bounded checkpoint deadlines; no database, settings or network."""
import math


def finite_number(value):
    if type(value) not in (int,float):
        return False
    try:return math.isfinite(value)
    except OverflowError:return False


def checkpoint_wait(result, delay_seconds, timestamp):
    if (type(result) is not dict or type(delay_seconds) is not int
            or not 1 <= delay_seconds <= 3600 or not finite_number(timestamp) or timestamp < 0):
        raise ValueError('Invalid checkpoint wait')
    started = not result
    if started:
        state = {'wait_started_at': timestamp, 'resume_at': timestamp + delay_seconds}
    else:
        if set(result) != {'wait_started_at', 'resume_at'}:
            raise ValueError('Invalid checkpoint wait')
        state = dict(result)
    beginning, deadline = state['wait_started_at'], state['resume_at']
    if (not finite_number(beginning) or not finite_number(deadline) or beginning < 0
            or deadline <= beginning or deadline != beginning + delay_seconds):
        raise ValueError('Invalid checkpoint wait')
    return state, started, timestamp >= deadline
