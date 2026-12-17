import pytest
from sqlalchemy import select, delete
from conftest import submit, approve
from nexus.db import Action, Approval, Audit, User, EnvironmentAssignment
from nexus.worker import run_once


@pytest.mark.parametrize('change', [
    'deactivated', 'role_revoked', 'membership_revoked', 'missing_reviewer',
    'requester_substitution', 'requester_binding', 'policy_binding', 'foreign_reviewer',
])
def test_reviewer_change_after_approval_blocks_without_effect(ctx, change):
    submitted = submit(ctx)
    assert submitted.status_code == 202
    identifier = submitted.json()['id']
    assert approve(ctx).status_code == 200
    with ctx['db'].begin() as db:
        action = db.get(Action, identifier)
        approval = db.scalar(select(Approval).where(Approval.action_id == identifier))
        reviewer = db.get(User, approval.approver_id)
        if change == 'deactivated':
            reviewer.active = 0
        elif change == 'role_revoked':
            reviewer.role = 'auditor'
        elif change == 'membership_revoked':
            db.execute(delete(EnvironmentAssignment).where(
                EnvironmentAssignment.user_id == reviewer.id,
                EnvironmentAssignment.org_id == action.org_id,
                EnvironmentAssignment.environment_key == action.env))
        elif change == 'missing_reviewer':
            approval.approver_id = None
        elif change == 'requester_substitution':
            approval.approver_id = action.requester_id
        elif change == 'requester_binding':
            approval.requester_id = 'different-requester'
        elif change == 'policy_binding':
            approval.policy_version = action.policy_version + 1
        else:
            approval.approver_id = 'other-user'
    assert run_once(ctx['db'], ctx['settings'], ctx['connector'])
    assert ctx['connector'].count() == 0
    with ctx['db']() as db:
        action = db.get(Action, identifier)
        assert action.status == 'blocked' and action.reason == 'DISPATCH_REVIEWER_ACCESS_CHANGED'
        event = db.scalar(select(Audit).where(Audit.action_id == identifier,
                                             Audit.event == 'execution.blocked'))
        assert event and event.org_id == action.org_id and event.env == action.env
    assert not run_once(ctx['db'], ctx['settings'], ctx['connector'])


def test_unchanged_independent_reviewer_allows_one_execution(ctx):
    submitted = submit(ctx)
    assert approve(ctx).status_code == 200
    assert run_once(ctx['db'], ctx['settings'], ctx['connector'])
    with ctx['db']() as db:
        assert db.get(Action, submitted.json()['id']).status == 'verified'
    assert ctx['connector'].count() == 1
    assert not run_once(ctx['db'], ctx['settings'], ctx['connector'])


def test_policy_allowed_request_does_not_require_a_reviewer(ctx):
    submitted = submit(ctx, amount='3000.00')
    assert submitted.json()['status'] == 'queued'
    with ctx['db'].begin() as db:
        reviewer = db.scalar(select(User).where(User.role == 'approver', User.org_id == 'northstar'))
        reviewer.active = 0
    assert run_once(ctx['db'], ctx['settings'], ctx['connector'])
    with ctx['db']() as db:
        assert db.get(Action, submitted.json()['id']).status == 'verified'
    assert ctx['connector'].count() == 1
