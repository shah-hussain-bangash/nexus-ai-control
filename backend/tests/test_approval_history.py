"""Bounded review pages, lazy expiry and the unchanged independent decision boundary."""
import copy
import hashlib
import hmac
import time

import jwt
import pytest
from sqlalchemy import func, select

from conftest import auth, submit
from nexus.db import Action, Agent, Approval, Audit, EnvironmentAssignment, Tool, now
from nexus.security import digest
from nexus.service import canonical


def records(ctx, count=65):
    response = submit(ctx)
    assert response.status_code == 202
    with ctx['db'].begin() as db:
        source = db.get(Action, response.json()['id'])
        review = db.scalar(select(Approval).where(Approval.action_id == source.id))
        source.created = review.created = 1000
        source.envelope = {**source.envelope, 'arguments': {**source.envelope['arguments'],
            'purpose': 'Archive مراجعة شراء 100% literal_under'}}
        source.payload_hash = review.payload_hash = digest(canonical(source.envelope))
        old, action_id = review.id, source.id
        for i in range(count - 1):
            values = {c.name: copy.deepcopy(getattr(source, c.name)) for c in Action.__table__.columns}
            values.update(id=f'review-action-{i:04d}', idem_key=f'review-intent-{i}', created=2000)
            values['envelope']['arguments']['purpose'] = f'Synthetic review filler {i}'
            values['payload_hash'] = payload_hash = digest(canonical(values['envelope']))
            db.add(Action(**values))
            values = {c.name: copy.deepcopy(getattr(review, c.name)) for c in Approval.__table__.columns}
            values.update(id=f'review-{i:04d}', action_id=f'review-action-{i:04d}', created=2000, payload_hash=payload_hash)
            db.add(Approval(**values))
    return old, action_id


def get(ctx, **params):
    return ctx['client'].get('/v1/approval-history', params=params)


def expiry_count(ctx):
    with ctx['db']() as db:
        return db.scalar(select(func.count()).select_from(Audit).where(Audit.event == 'approval.expired'))


def test_review_pages_cover_all_tied_rows_and_find_older_business_fields(ctx):
    old, action_id = records(ctx)
    seen = []; cursor = ''
    while True:
        response = get(ctx, limit=25, cursor=cursor)
        assert response.status_code == 200, response.text
        page = response.json()
        assert len(page['items']) <= 25
        seen.extend(r['id'] for r in page['items'])
        if not page['has_more']:
            assert page['next_cursor'] is None
            break
        cursor = page['next_cursor']
    assert len(seen) == len(set(seen)) == 65 and seen[-1] == old
    for q in ['APR-' + old[:8].upper(), 'ACT-' + action_id[:8].upper(), 'مراجعة شراء', '100%', 'literal_under']:
        rows = get(ctx, q=q).json()['items']
        assert [r['id'] for r in rows] == [old]
        assert rows[0]['self_review'] is True and rows[0]['action']['agent_name'] == 'Procurement Atlas'
    assert get(ctx, q='literal%').json()['items'] == []
    assert get(ctx, q='100_').json()['items'] == []
    assert len(get(ctx, q='Atlas SUP-DEMO 12500').json()['items']) == 25
    assert ctx['connector'].count() == 0


def test_overdue_filters_are_correct_before_visit_and_expiry_is_recorded_once(ctx):
    old, action_id = records(ctx, 3)
    with ctx['db'].begin() as db:
        db.get(Approval, old).expires = now() - 60
    pending = get(ctx, status='pending').json()['items']
    assert len(pending) == 2 and old not in {r['id'] for r in pending}
    assert ctx['client'].get('/v1/overview').json()['pending'] == 2
    with ctx['db']() as db:
        assert db.get(Approval, old).status == 'pending'  # No unreturned expiry work.
    expired = get(ctx, status='expired', q='Archive').json()['items'][0]
    assert expired['id'] == old and expired['status'] == 'expired' and expired['version'] == 2
    assert expired['action']['status'] == 'expired'
    get(ctx, status='expired')
    legacy = ctx['client'].get('/v1/approvals')
    assert legacy.status_code == 200 and len(legacy.json()) == 3
    assert expiry_count(ctx) == 1
    with ctx['db']() as db:
        assert db.get(Approval, old).version == 2
        assert db.get(Action, action_id).status == 'expired'


def test_expiry_maintenance_is_limited_to_returned_page_not_lookahead(ctx):
    records(ctx, 3)
    with ctx['db'].begin() as db:
        for row in db.scalars(select(Approval).where(Approval.org_id == 'northstar')):
            row.expires = now() - 60
    page = get(ctx, status='expired', limit=1).json()
    assert len(page['items']) == 1 and page['has_more']
    with ctx['db']() as db:
        rows = list(db.scalars(select(Approval).where(Approval.org_id == 'northstar')))
        assert sum(r.status == 'expired' for r in rows) == 1
        assert sum(r.status == 'pending' for r in rows) == 2
    assert expiry_count(ctx) == 1
    assert get(ctx, status='pending').json()['items'] == []
    assert expiry_count(ctx) == 1


def test_competing_legacy_and_paged_reads_record_one_expiry(ctx):
    from concurrent.futures import ThreadPoolExecutor
    old, _ = records(ctx, 1)
    with ctx['db'].begin() as db: db.get(Approval, old).expires = now() - 60
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(ctx['client'].get, ['/v1/approvals', '/v1/approval-history']))
    assert [response.status_code for response in responses] == [200, 200]
    assert expiry_count(ctx) == 1
    with ctx['db']() as db: assert db.get(Approval, old).version == 2


def test_overdue_read_cannot_erase_a_later_action_outcome(ctx):
    old, action_id = records(ctx, 1)
    with ctx['db'].begin() as db:
        db.get(Approval, old).expires = now() - 60
        db.get(Action, action_id).status = 'verified'
    row = get(ctx).json()['items'][0]
    assert row['status'] == 'expired' and row['action']['status'] == 'verified'
    assert expiry_count(ctx) == 1


def test_paged_review_keeps_self_review_and_exact_version_checks_and_changes_requested(ctx):
    old, _ = records(ctx, 1)
    own = get(ctx).json()['items'][0]
    csrf, _ = auth(ctx)
    body = {'decision': 'request_changes', 'expected_version': own['version'],
            'request_hash': own['payload_hash'], 'comment': 'Independent changes required for the synthetic request.'}
    assert ctx['client'].post('/v1/approvals/' + old + '/decision', headers=csrf, json=body).status_code == 403
    csrf, _ = auth(ctx, 'approver')
    row = get(ctx).json()['items'][0]
    assert row['self_review'] is False
    bad = {**body, 'expected_version': 99}
    assert ctx['client'].post('/v1/approvals/' + old + '/decision', headers=csrf, json=bad).status_code == 409
    accepted = ctx['client'].post('/v1/approvals/' + old + '/decision', headers=csrf, json=body)
    assert accepted.status_code == 200 and accepted.json()['status'] == 'changes_requested'
    assert get(ctx, status='changes_requested').json()['items'][0]['id'] == old
    assert ctx['client'].get('/v1/action-history?status=changes_requested').json()['items'][0]['id'] == own['action']['id']
    assert ctx['connector'].count() == 0


def test_unvisited_overdue_approval_still_cannot_be_approved(ctx):
    old, _ = records(ctx, 1)
    csrf, _ = auth(ctx, 'approver')
    row = get(ctx).json()['items'][0]
    with ctx['db'].begin() as db: db.get(Approval, old).expires = now() - 60
    response = ctx['client'].post('/v1/approvals/' + old + '/decision', headers=csrf, json={
        'decision': 'approve', 'expected_version': row['version'], 'request_hash': row['payload_hash'], 'comment': 'Review after deadline must fail.'})
    assert response.status_code == 409 and response.json()['error']['code'] == 'APPROVAL_EXPIRED'
    assert expiry_count(ctx) == 0 and ctx['connector'].count() == 0


@pytest.mark.parametrize('change', [{'q': 'Archive'}, {'status': 'pending'}, {'limit': 10}])
def test_cursor_rejects_changed_search_or_page_size(ctx, change):
    records(ctx, 3)
    cursor = get(ctx, limit=1).json()['next_cursor']
    response = get(ctx, **{'cursor': cursor, 'limit': 1, **change})
    assert response.status_code == 400 and response.json()['error']['code'] == 'INVALID_CURSOR'


def test_cursor_scope_and_membership_are_rechecked_on_every_page(ctx):
    from test_local_switching import prepare, switch, current, headers
    records(ctx, 3); target = prepare(ctx)
    cursor = get(ctx, limit=1).json()['next_cursor']
    auth(ctx, 'approver')
    assert get(ctx, limit=1, cursor=cursor).status_code == 400
    auth(ctx, org='other')
    assert get(ctx).json()['items'] == [] and get(ctx, limit=1, cursor=cursor).status_code == 400
    auth(ctx); switch(ctx, target); context = headers(current(ctx))
    assert ctx['client'].get('/v1/approval-history', headers=context).json()['items'] == []
    assert ctx['client'].get('/v1/approval-history', headers=context, params={'limit': 1, 'cursor': cursor}).status_code == 400
    _, owner = auth(ctx)
    with ctx['db'].begin() as db: db.delete(db.get(EnvironmentAssignment, (owner, 'northstar', 'staging')))
    assert get(ctx, limit=1, cursor=cursor).status_code == 403


def test_foreign_environment_rows_cannot_be_searched_or_expired(ctx):
    records(ctx, 1)
    with ctx['db'].begin() as db:
        source = db.scalar(select(Action).where(Action.org_id == 'northstar'))
        review = db.scalar(select(Approval).where(Approval.action_id == source.id))
        agent = Agent(org_id='northstar', env='production', name='PrivateReviewAgent', owner_id=source.requester_id)
        tool = Tool(org_id='northstar', env='production', name='Private tool', kind='purchase', risk='high')
        db.add_all([agent, tool]); db.flush()
        values = {c.name: copy.deepcopy(getattr(source, c.name)) for c in Action.__table__.columns}
        values.update(id='private-review-action', env='production', agent_id=agent.id, tool_id=tool.id)
        db.add(Action(**values))
        values = {c.name: copy.deepcopy(getattr(review, c.name)) for c in Approval.__table__.columns}
        values.update(id='private-review', action_id='private-review-action', env='production', expires=now() - 60)
        db.add(Approval(**values))
    assert get(ctx, q='PrivateReviewAgent').json()['items'] == []
    assert 'private-review' not in get(ctx).text and expiry_count(ctx) == 0
    with ctx['db']() as db: assert db.get(Approval, 'private-review').status == 'pending'


@pytest.mark.parametrize('mutation', ['expired', 'nonfinite', 'wrong_audience', 'tampered'])
def test_invalid_cursor_has_generic_recovery_message(ctx, mutation):
    records(ctx, 3)
    cursor = get(ctx, limit=1).json()['next_cursor']
    key = hmac.new(ctx['settings'].secret.encode(), b'nexus-approval-history-v1', hashlib.sha256).digest()
    claims = jwt.decode(cursor, key, algorithms=['HS256'], audience='nexus-approval-history')
    if mutation == 'expired': claims['exp'] = int(time.time()) - 60
    if mutation == 'nonfinite': claims['created'] = float('inf')
    if mutation == 'wrong_audience': claims['aud'] = 'nexus-action-history'
    cursor = jwt.encode(claims, key if mutation != 'tampered' else b'wrong-page-key'*4, algorithm='HS256')
    assert get(ctx, limit=1, cursor=cursor).status_code == 400


@pytest.mark.parametrize('params', [{'limit': 0}, {'limit': 101}, {'q': 'x' * 121},
                                  {'q': 'a ' * 13}, {'status': 'invented'}, {'cursor': 'x' * 2049}])
def test_history_inputs_remain_bounded(ctx, params):
    auth(ctx)
    assert get(ctx, **params).status_code == 422


def test_history_requires_authentication(ctx):
    assert get(ctx).status_code == 401
