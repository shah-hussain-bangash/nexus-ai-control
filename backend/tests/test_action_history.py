"""Full-history search beyond the legacy cap, with bounded and scoped pages."""
import copy
import hashlib
import hmac
import time

import jwt
import pytest
from sqlalchemy import select

from conftest import auth, submit
from nexus.db import Action, Agent, EnvironmentAssignment, Tool


def records(ctx, count=130):
    response = submit(ctx, amount='50000.00')
    assert response.status_code == 202, response.text
    original = response.json()['id']
    with ctx['db'].begin() as db:
        source = db.get(Action, original)
        source.created = 1000
        source.envelope = {**source.envelope, 'arguments': {**source.envelope['arguments'],
            'purpose': 'Archive شراء جهاز 100% literal_under'}}
        for i in range(count - 1):
            values = {c.name: copy.deepcopy(getattr(source, c.name)) for c in Action.__table__.columns}
            values.update(id=f'history-{i:04d}', idem_key=f'history-intent-{i}', created=2000, external_ref=None)
            values['envelope']['arguments']['purpose'] = f'Synthetic filler {i}'
            db.add(Action(**values))
    return original


def get(ctx, **params):
    return ctx['client'].get('/v1/action-history', params=params)


def test_older_request_is_searchable_beyond_legacy_100_and_literal_unicode_fields(ctx):
    old = records(ctx)
    legacy = ctx['client'].get('/v1/actions').json()
    assert len(legacy) == 100 and old not in {r['id'] for r in legacy}
    for query in ['ACT-' + old[:8].upper(), 'Atlas SUP-DEMO 50000', 'شراء جهاز', '100%', 'literal_under']:
        response = get(ctx, q=query)
        assert response.status_code == 200, response.text
        if query == 'Atlas SUP-DEMO 50000':
            assert len(response.json()['items']) == 25 and response.json()['has_more']
        else:
            assert [r['id'] for r in response.json()['items']] == [old]
    assert get(ctx, q='100_').json()['items'] == []
    assert get(ctx, q='literal%').json()['items'] == []
    result = get(ctx, q='Archive', status='denied').json()
    assert result['items'][0]['agent_name'] == 'Procurement Atlas'
    assert not {'idem_key', 'request_digest'} & result['items'][0].keys()
    assert get(ctx, q='Archive', status='verified').json()['items'] == []
    assert ctx['connector'].count() == 0


def test_tied_timestamps_traverse_all_rows_once_with_stable_keyset_and_bounded_size(ctx):
    old = records(ctx)
    seen = []; cursor = ''
    while True:
        response = get(ctx, limit=25, cursor=cursor)
        assert response.status_code == 200, response.text
        result = response.json()
        assert 0 < len(result['items']) <= 25
        seen.extend(r['id'] for r in result['items'])
        if not result['has_more']:
            assert result['next_cursor'] is None
            break
        cursor = result['next_cursor']
    assert len(seen) == len(set(seen)) == 130
    assert seen[-1] == old
    assert seen[:-1] == sorted(seen[:-1], reverse=True)


@pytest.mark.parametrize('change', [{'q': 'supplier'}, {'status': 'denied'}, {'limit': 10}])
def test_cursor_cannot_be_reused_for_different_criteria(ctx, change):
    records(ctx, 3)
    cursor = get(ctx, limit=1).json()['next_cursor']
    result = get(ctx, **{'cursor': cursor, 'limit': 1, **change})
    assert result.status_code == 400 and result.json()['error']['code'] == 'INVALID_CURSOR'


def test_cursor_is_actor_workspace_and_environment_bound_and_access_is_rechecked(ctx):
    from test_local_switching import prepare, switch, current, headers
    records(ctx, 3)
    target = prepare(ctx)
    cursor = get(ctx, limit=1).json()['next_cursor']
    auth(ctx, 'approver')
    assert get(ctx, limit=1, cursor=cursor).status_code == 400
    auth(ctx, org='other')
    assert get(ctx).json()['items'] == []
    assert get(ctx, limit=1, cursor=cursor).status_code == 400
    auth(ctx)
    assert switch(ctx, target)['environment'] == 'production'
    context = headers(current(ctx))
    assert ctx['client'].get('/v1/action-history', headers=context).json()['items'] == []
    mismatch = ctx['client'].get('/v1/action-history', headers=context, params={'limit': 1, 'cursor': cursor})
    assert mismatch.status_code == 400
    auth(ctx)
    with ctx['db'].begin() as db:
        owner = current(ctx)['user']['id']
        db.delete(db.get(EnvironmentAssignment, (owner, 'northstar', 'staging')))
    assert get(ctx, limit=1, cursor=cursor).status_code == 403


def test_search_hides_other_environment_records_and_agent_names(ctx):
    records(ctx, 2)
    with ctx['db'].begin() as db:
        source = db.scalar(select(Action).where(Action.org_id == 'northstar'))
        agent = Agent(org_id='northstar', env='production', name='PrivateHistoryAgent', owner_id=source.requester_id)
        tool = Tool(org_id='northstar', env='production', name='Private tool', kind='purchase', risk='high')
        db.add_all([agent, tool]); db.flush()
        values = {c.name: copy.deepcopy(getattr(source, c.name)) for c in Action.__table__.columns}
        values.update(id='private-history-action', agent_id=agent.id, tool_id=tool.id, env='production')
        db.add(Action(**values))
    assert get(ctx, q='PrivateHistoryAgent').json()['items'] == []
    assert 'private-history-action' not in get(ctx).text


@pytest.mark.parametrize('mutation', ['expired', 'nonfinite', 'boolean', 'wrong_audience', 'tampered'])
def test_invalid_cursor_has_generic_recovery_response(ctx, mutation):
    records(ctx, 3)
    cursor = get(ctx, limit=1).json()['next_cursor']
    key = hmac.new(ctx['settings'].secret.encode(), b'nexus-action-history-v1', hashlib.sha256).digest()
    claims = jwt.decode(cursor, key, algorithms=['HS256'], audience='nexus-action-history')
    if mutation == 'expired': claims['exp'] = int(time.time()) - 60
    if mutation == 'nonfinite': claims['created'] = float('inf')
    if mutation == 'boolean': claims['created'] = True
    if mutation == 'wrong_audience': claims['aud'] = 'nexus-inference-history'
    cursor = jwt.encode(claims, key if mutation != 'tampered' else b'not-the-page-signing-key'*3, algorithm='HS256')
    result = get(ctx, limit=1, cursor=cursor)
    assert result.status_code == 400 and result.json()['error']['code'] == 'INVALID_CURSOR'


@pytest.mark.parametrize('params', [{'limit': 0}, {'limit': 101}, {'q': 'x' * 121},
                                  {'status': 'invented'}, {'cursor': 'x' * 2049}, {'q': 'a ' * 13}])
def test_history_requests_are_bounded(ctx, params):
    auth(ctx)
    assert get(ctx, **params).status_code == 422


def test_history_requires_authentication(ctx):
    assert get(ctx).status_code == 401
