"""Fixed-size overview aggregates; only the six recent actions are materialized."""
import time

from sqlalchemy import and_, case, func, select

from .db import Action, Agent, Approval, now, public
from .runtime_context import runtime_environment


def total_when(condition):
    return func.coalesce(func.sum(case((condition, 1), else_=0)), 0)


def summary(db, user, settings):
    environment = runtime_environment(db, user.org_id)
    cutoff = now()
    today = int(cutoff // 86400) * 86400
    starts = [today - day * 86400 for day in range(6, -1, -1)]
    agent_count, active = db.execute(select(func.count(), total_when(Agent.status == 'active'))
        .select_from(Agent).where(Agent.org_id == user.org_id, Agent.env == environment)).one()
    columns = [func.count().label('actions'),
        total_when(Action.status == 'denied').label('denied'),
        total_when(Action.status == 'verified').label('verified'),
        total_when(Action.status == 'outcome_unknown').label('unknown'),
        total_when(Action.attempts > 0).label('attempted')]
    for day, start in enumerate(starts):
        for name, decision in [('allowed', 'allow'), ('denied', 'deny'), ('approval', 'require_approval')]:
            columns.append(total_when(and_(Action.created >= start, Action.created < start + 86400,
                Action.decision == decision)).label(f'day_{day}_{name}'))
    counts = db.execute(select(*columns).select_from(Action).where(
        Action.org_id == user.org_id, Action.env == environment)).one()._mapping
    pending = db.scalar(select(func.count()).select_from(Approval).where(
        Approval.org_id == user.org_id, Approval.env == environment,
        Approval.status == 'pending', Approval.expires > cutoff))
    recent = db.scalars(select(Action).where(Action.org_id == user.org_id, Action.env == environment)
        .order_by(Action.created.desc(), Action.id.desc()).limit(6)).all()
    return {'agents': agent_count, 'active_agents': active,
        **{name: counts[name] for name in ('actions', 'denied', 'verified', 'unknown')},
        'pending': pending,
        'verification_rate': round(100 * counts['verified'] / max(1, counts['attempted']), 1),
        'trend': [{'day': time.strftime('%a', time.gmtime(start)),
            **{name: counts[f'day_{day}_{name}'] for name in ('allowed', 'denied', 'approval')}}
            for day, start in enumerate(starts)],
        'updated': cutoff, 'policy_engine': settings.policy_mode, 'recent': [public(a) for a in recent],
        'cost': None, 'cost_note': 'Provider usage is not connected. No billed cost is claimed.'}
