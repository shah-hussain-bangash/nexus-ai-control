"""Explicit ID predicates preserve scope, ambiguity and broad-q compatibility."""
import copy
import hashlib
import hmac

import jwt
import pytest
from sqlalchemy import func, select

from conftest import auth
from test_approval_history import records
from nexus.db import Action, Approval, Audit, now
from nexus.security import digest
from nexus.service import canonical


def get(ctx, kind, **params):
    return ctx['client'].get('/v1/' + kind + '-history', params=params)


def collision_records(ctx, action_prefix='abcdef12', approval_prefix='baadf00d'):
    old, action_id = records(ctx, 1)
    with ctx['db'].begin() as db:
        action, approval = db.get(Action, action_id), db.get(Approval, old)
        for i in (1, 2):
            values = {c.name: copy.deepcopy(getattr(action, c.name)) for c in Action.__table__.columns}
            values.update(id=f'{action_prefix}-0000-4000-8000-{i:012d}', idem_key=f'collision-{i}', created=2000)
            db.add(Action(**values))
            values = {c.name: copy.deepcopy(getattr(approval, c.name)) for c in Approval.__table__.columns}
            values.update(id=f'{approval_prefix}-0000-4000-8000-{i:012d}', action_id=f'{action_prefix}-0000-4000-8000-{i:012d}', created=2000)
            db.add(Approval(**values))


@pytest.mark.parametrize('kind', ['action', 'approval'])
def test_full_reference_and_default_id_are_exact_and_combine_with_existing_filters(ctx, kind):
    approval, action = records(ctx, 3)
    identity = action if kind == 'action' else approval
    prefix = 'ACT-' if kind == 'action' else 'APR-'
    for reference in (identity, prefix + identity, prefix.lower() + identity.upper()):
        response = get(ctx, kind, reference=reference)
        assert response.status_code == 200, response.text
        assert response.json()['reference_applied'] is True
        assert [row['id'] for row in response.json()['items']] == [identity]
    assert get(ctx, kind, reference=prefix + identity, q='never-present').json()['items'] == []
    assert get(ctx, kind, reference=prefix + identity, status='verified' if kind == 'action' else 'approved').json()['items'] == []
    assert get(ctx, kind, reference='00000000-0000-0000-0000-000000000000').json()['items'] == []
    assert ctx['connector'].count() == 0


def test_approval_can_be_found_by_associated_action_reference(ctx):
    approval, action = records(ctx, 2)
    assert [row['id'] for row in get(ctx, 'approval', reference='ACT-' + action).json()['items']] == [approval]
    assert get(ctx, 'approval', reference='ACT-' + action[:8].upper()).json()['items'][0]['action']['id'] == action


def test_opaque_full_ids_remain_literal_exact_lookups(ctx):
    records(ctx, 3)
    for reference in ('review-action-0000', 'ACT-review-action-0000'):
        assert [row['id'] for row in get(ctx, 'action', reference=reference).json()['items']] == ['review-action-0000']
    assert get(ctx, 'approval', reference='APR-review-0000').json()['items'][0]['id'] == 'review-0000'


@pytest.mark.parametrize('kind,prefix', [('action', 'ACT-ABCDEF12'), ('approval', 'APR-BAADF00D'), ('approval', 'ACT-ABCDEF12')])
def test_short_reference_collision_returns_all_matches_without_selecting_one(ctx, kind, prefix):
    collision_records(ctx)
    rows = get(ctx, kind, reference=prefix).json()['items']
    assert len(rows) == 2 and len({row['id'] for row in rows}) == 2
    assert all(row['org_id'] == 'northstar' and row['env'] == 'staging' for row in rows)


@pytest.mark.parametrize('prefix', ['00000000', 'ffffffff'])
def test_prefix_range_edges_keep_matching_ids(ctx, prefix):
    collision_records(ctx, action_prefix=prefix)
    result = get(ctx, 'action', reference='ACT-' + prefix.upper())
    assert result.status_code == 200 and len(result.json()['items']) == 2


def test_broad_q_still_returns_mentions_as_well_as_the_referenced_request(ctx):
    _, action = records(ctx, 2)
    reference = 'ACT-' + action
    with ctx['db'].begin() as db:
        other = db.get(Action, 'review-action-0000')
        other.envelope = {**other.envelope, 'arguments': {**other.envelope['arguments'], 'purpose': 'Mentioned reference ' + reference}}
        other.payload_hash = digest(canonical(other.envelope))
        db.get(Approval, 'review-0000').payload_hash = other.payload_hash
    assert len(get(ctx, 'action', q=reference).json()['items']) == 2
    assert [row['id'] for row in get(ctx, 'action', reference=reference).json()['items']] == [action]
    assert len(get(ctx, 'approval', q=reference).json()['items']) == 2


@pytest.mark.parametrize('kind,prefix', [('action', 'ACT-abcdef12'), ('approval', 'APR-baadf00d')])
def test_cursor_is_bound_to_reference_and_prefix_vs_exact_mode(ctx, kind, prefix):
    collision_records(ctx)
    first = get(ctx, kind, reference=prefix, limit=1).json()
    cursor = first['next_cursor']; assert cursor
    second = get(ctx, kind, reference=prefix.upper(), limit=1, cursor=cursor)
    assert second.status_code == 200 and second.json()['items'][0]['id'] != first['items'][0]['id']
    assert get(ctx, kind, reference='', limit=1, cursor=cursor).status_code == 400
    assert get(ctx, kind, reference=first['items'][0]['id'], limit=1, cursor=cursor).status_code == 400
    assert get(ctx, kind, reference=prefix[4:], limit=1, cursor=cursor).status_code == 400


@pytest.mark.parametrize('kind', ['action', 'approval'])
def test_pre_filter_cursors_remain_valid_only_without_an_explicit_reference(ctx, kind):
    records(ctx, 3)
    page = get(ctx, kind, limit=1).json()
    key = hmac.new(ctx['settings'].secret.encode(), ('nexus-' + kind + '-history-v1').encode(), hashlib.sha256).digest()
    claims = jwt.decode(page['next_cursor'], key, algorithms=['HS256'], audience='nexus-' + kind + '-history')
    claims.pop('reference', None)
    legacy = jwt.encode(claims, key, algorithm='HS256')
    accepted = get(ctx, kind, cursor=legacy, limit=1)
    assert accepted.status_code == 200 and accepted.json()['reference_applied'] is False
    assert get(ctx, kind, cursor=legacy, limit=1, reference=page['items'][0]['id']).status_code == 400


@pytest.mark.parametrize('kind', ['action', 'approval'])
def test_known_reference_cannot_cross_workspace_or_environment(ctx, kind):
    from test_local_switching import prepare, switch, current, headers
    approval, action = records(ctx, 1)
    identity = action if kind == 'action' else approval
    target = prepare(ctx)
    auth(ctx, org='other')
    assert get(ctx, kind, reference=identity).json()['items'] == []
    auth(ctx); switch(ctx, target)
    result = ctx['client'].get('/v1/' + kind + '-history', headers=headers(current(ctx)), params={'reference': identity})
    assert result.status_code == 200 and result.json()['items'] == []


@pytest.mark.parametrize('reference', ['APR-%', 'ACT-hello world', 'ACT-../bad', 'ACT-', 'ACT-' + 'a' * 101])
def test_invalid_reference_is_rejected_before_expiry_maintenance(ctx, reference):
    approval, _ = records(ctx, 1)
    with ctx['db'].begin() as db: db.get(Approval, approval).expires = now() - 60
    assert get(ctx, 'approval', reference=reference).status_code == 422
    with ctx['db']() as db:
        assert db.get(Approval, approval).status == 'pending'
        assert db.scalar(select(func.count()).select_from(Audit).where(Audit.event == 'approval.expired')) == 0


def test_approval_reference_is_not_an_action_id_alias(ctx):
    records(ctx, 1)
    assert get(ctx, 'action', reference='APR-abcdef12').status_code == 422
