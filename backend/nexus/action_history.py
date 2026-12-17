"""Read-only, scoped action search using bounded keyset pages; no schema change."""
import hashlib
import hmac
import math
import time
from typing import Literal

import jwt
from fastapi import Query, Request
from sqlalchemy import and_, func, literal, or_, select

from .db import Action, Agent, public
from .runtime_context import runtime_environment
from .security import fail
from .history_reference import parse_reference


ActionStatus = Literal['all', 'awaiting_approval', 'queued', 'executing', 'denied',
                       'rejected', 'changes_requested', 'expired', 'failed', 'blocked', 'outcome_unknown', 'verified']


def page(db, settings, user, q='', status='all', limit=25, cursor='', reference=''):
    environment = runtime_environment(db, user.org_id)
    q = ' '.join(q.split()).lower()
    terms = q.split()
    if len(terms) > 12:
        fail(422, 'INVALID_SEARCH', 'Use at most 12 search words.')
    key = hmac.new(settings.secret.encode(), b'nexus-action-history-v1', hashlib.sha256).digest()
    lookup = parse_reference(reference, 'action')
    scope = {'org': user.org_id, 'env': environment, 'user': user.id,
             'q': q, 'status': status, 'limit': limit, 'reference': lookup.binding if lookup else ''}
    conditions = [Action.org_id == user.org_id, Action.env == environment]
    if lookup:
        conditions.append(lookup.condition(Action.id))
    if status != 'all':
        conditions.append(Action.status == status)
    args = Action.envelope['arguments']
    fields = [Action.id, literal('ACT-') + Action.id, Action.external_ref,
              Action.status, Action.decision, Action.envelope['action'].as_string(),
              args['supplier_id'].as_string(), args['amount'].as_string(),
              args['currency'].as_string(), args['purpose'].as_string()]
    for term in terms:
        agents = select(Agent.id).where(Agent.org_id == user.org_id, Agent.env == environment,
            func.lower(Agent.name).contains(term, autoescape=True))
        conditions.append(or_(*[func.lower(field).contains(term, autoescape=True) for field in fields],
                              Action.agent_id.in_(agents)))
    if cursor:
        try:
            claims = jwt.decode(cursor, key, algorithms=['HS256'], audience='nexus-action-history',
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
        conditions.append(or_(Action.created < created, and_(Action.created == created, Action.id < row_id)))
    rows = db.scalars(select(Action).where(*conditions)
        .order_by(Action.created.desc(), Action.id.desc()).limit(limit + 1)).all()
    more = len(rows) > limit
    rows = rows[:limit]
    next_cursor = None
    if more:
        last = rows[-1]
        next_cursor = jwt.encode({**scope, 'aud': 'nexus-action-history',
            'created': last.created, 'id': last.id, 'exp': int(time.time()) + 900}, key, algorithm='HS256')
    agent_ids = {row.agent_id for row in rows}
    names = dict(db.execute(select(Agent.id, Agent.name).where(Agent.org_id == user.org_id,
        Agent.env == environment, Agent.id.in_(agent_ids))).all()) if agent_ids else {}
    return {'items': [{**public(row), 'agent_name': names.get(row.agent_id)} for row in rows],
            'has_more': more, 'next_cursor': next_cursor, 'limit': limit, 'reference_applied': lookup is not None}


def register(app, settings, factory, human):
    @app.get('/v1/action-history')
    def action_history(request: Request, q: str = Query('', max_length=120),
                       status: ActionStatus = 'all', limit: int = Query(25, ge=1, le=100),
                       cursor: str = Query('', max_length=2048), reference: str = Query('', max_length=104)):
        with factory() as db:
            user = human(request, db)
            return page(db, settings, user, q, status, limit, cursor, reference)
