"""Bounded approval pages with deadline-aware filtering and guarded visible expiry."""
import hashlib
import hmac
import math
import time
from typing import Literal

import jwt
from fastapi import Query, Request
from sqlalchemy import and_, case, func, literal, or_, select, update

from .db import Action, Agent, Approval, now, public
from .runtime_context import runtime_environment
from .security import fail
from .service import audit
from .history_reference import parse_reference


ApprovalStatus = Literal['all', 'pending', 'approved', 'rejected', 'expired', 'changes_requested']


def expire_visible(db, approval, action, cutoff):
    """A read may persist the existing expiry transition, once, without erasing later work."""
    if approval.status != 'pending' or approval.expires > cutoff:
        return
    changed = db.execute(update(Approval).where(Approval.id == approval.id,
        Approval.org_id == approval.org_id, Approval.env == approval.env,
        Approval.status == 'pending', Approval.version == approval.version,
        Approval.expires <= cutoff).values(status='expired', version=Approval.version + 1)
        .execution_options(synchronize_session=False))
    if changed.rowcount == 1:
        db.execute(update(Action).where(Action.id == action.id, Action.org_id == approval.org_id,
            Action.env == approval.env, Action.status == 'awaiting_approval')
            .values(status='expired', updated=cutoff).execution_options(synchronize_session=False))
        audit(db, approval.org_id, 'system', 'approval.expired', action)
    db.refresh(approval)
    db.refresh(action)


def page(db, settings, user, q='', status='all', limit=25, cursor='', reference=''):
    environment = runtime_environment(db, user.org_id)
    cutoff = now()
    q = ' '.join(q.split()).lower()
    if len(q.split()) > 12:
        fail(422, 'INVALID_SEARCH', 'Use at most 12 search words.')
    key = hmac.new(settings.secret.encode(), b'nexus-approval-history-v1', hashlib.sha256).digest()
    lookup = parse_reference(reference, 'approval')
    scope = {'org': user.org_id, 'env': environment, 'user': user.id,
             'q': q, 'status': status, 'limit': limit, 'reference': lookup.binding if lookup else ''}
    effective = case((and_(Approval.status == 'pending', Approval.expires <= cutoff), 'expired'), else_=Approval.status)
    conditions = [Approval.org_id == user.org_id, Approval.env == environment,
                  Action.org_id == user.org_id, Action.env == environment]
    if lookup:
        conditions.append(lookup.condition(Action.id if lookup.kind == 'action' else Approval.id))
    if status != 'all':
        conditions.append(effective == status)
    args = Action.envelope['arguments']
    fields = [Approval.id, literal('APR-') + Approval.id, Action.id, literal('ACT-') + Action.id,
              effective, Action.external_ref, args['supplier_id'].as_string(),
              args['amount'].as_string(), args['currency'].as_string(), args['purpose'].as_string()]
    for term in q.split():
        agents = select(Agent.id).where(Agent.org_id == user.org_id, Agent.env == environment,
            func.lower(Agent.name).contains(term, autoescape=True))
        conditions.append(or_(*[func.lower(field).contains(term, autoescape=True) for field in fields],
                              Action.agent_id.in_(agents)))
    if cursor:
        try:
            claims = jwt.decode(cursor, key, algorithms=['HS256'], audience='nexus-approval-history',
                options={'require': ['exp', 'aud', *[name for name in scope if name != 'reference'], 'created', 'id']})
            if any(claims.get(name, '') != value for name, value in scope.items()):
                raise ValueError('Cursor context differs')
            created, row_id = claims['created'], claims['id']
            if type(created) not in (int, float) or not math.isfinite(created):
                raise ValueError('Invalid timestamp')
            if not isinstance(row_id, str) or not 1 <= len(row_id) <= 100:
                raise ValueError('Invalid reference')
        except (jwt.PyJWTError, ValueError, TypeError, KeyError):
            fail(400, 'INVALID_CURSOR', 'This page expired or belongs to a different search. Start at the latest requests.')
        conditions.append(or_(Approval.created < created, and_(Approval.created == created, Approval.id < row_id)))
    rows = db.execute(select(Approval, Action).join(Action, and_(Action.id == Approval.action_id,
        Action.org_id == Approval.org_id, Action.env == Approval.env)).where(*conditions)
        .order_by(Approval.created.desc(), Approval.id.desc()).limit(limit + 1)).all()
    more = len(rows) > limit
    rows = rows[:limit]
    for approval, action in rows:
        expire_visible(db, approval, action, cutoff)
    names = dict(db.execute(select(Agent.id, Agent.name).where(Agent.org_id == user.org_id,
        Agent.env == environment, Agent.id.in_({action.agent_id for _, action in rows}))).all()) if rows else {}
    next_cursor = None
    if more:
        last = rows[-1][0]
        next_cursor = jwt.encode({**scope, 'aud': 'nexus-approval-history', 'created': last.created,
            'id': last.id, 'exp': int(time.time()) + 900}, key, algorithm='HS256')
    return {'items': [{**public(approval), 'action': {**public(action), 'agent_name': names.get(action.agent_id)},
                      'self_review': approval.requester_id == user.id} for approval, action in rows],
            'has_more': more, 'next_cursor': next_cursor, 'limit': limit, 'reference_applied': lookup is not None}


def register(app, settings, factory, human):
    @app.get('/v1/approval-history')
    def approval_history(request: Request, q: str = Query('', max_length=120),
                         status: ApprovalStatus = 'all', limit: int = Query(25, ge=1, le=100),
                         cursor: str = Query('', max_length=2048), reference: str = Query('', max_length=104)):
        with factory.begin() as db:
            user = human(request, db)
            return page(db, settings, user, q, status, limit, cursor, reference)
