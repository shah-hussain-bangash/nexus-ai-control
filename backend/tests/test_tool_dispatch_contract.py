import pytest
from sqlalchemy import select
from conftest import submit, approve
from nexus.db import Action, Audit, Tool
from nexus.worker import run_once


@pytest.mark.parametrize('field,value', [
    ('status', 'draft'), ('status', 'disabled'), ('version', '2.0'),
    ('kind', 'supplier'), ('kind', 'unsupported'),
])
def test_registry_change_after_approval_blocks_without_connector_call(ctx, field, value):
    submitted = submit(ctx)
    assert submitted.status_code == 202
    identifier = submitted.json()['id']
    assert approve(ctx).status_code == 200
    with ctx['db'].begin() as db:
        action = db.get(Action, identifier)
        setattr(db.get(Tool, action.tool_id), field, value)
    assert run_once(ctx['db'], ctx['settings'], ctx['connector'])
    assert ctx['connector'].count() == 0
    with ctx['db']() as db:
        action = db.get(Action, identifier)
        assert action.status == 'blocked'
        assert action.reason == 'DISPATCH_TOOL_CONTRACT_CHANGED'
        event = db.scalar(select(Audit).where(Audit.action_id == identifier,
                                             Audit.event == 'execution.blocked'))
        assert event and event.org_id == action.org_id and event.env == action.env
    assert not run_once(ctx['db'], ctx['settings'], ctx['connector'])
    assert ctx['connector'].count() == 0


def test_unchanged_registered_tool_executes_the_approved_request_once(ctx):
    submitted = submit(ctx)
    assert approve(ctx).status_code == 200
    assert run_once(ctx['db'], ctx['settings'], ctx['connector'])
    with ctx['db']() as db:
        assert db.get(Action, submitted.json()['id']).status == 'verified'
    assert ctx['connector'].count() == 1
    assert not run_once(ctx['db'], ctx['settings'], ctx['connector'])


def test_registry_change_also_blocks_policy_allowed_request(ctx):
    submitted = submit(ctx, amount='3000.00')
    assert submitted.json()['status'] == 'queued'
    with ctx['db'].begin() as db:
        action = db.get(Action, submitted.json()['id'])
        db.get(Tool, action.tool_id).status = 'disabled'
    assert run_once(ctx['db'], ctx['settings'], ctx['connector'])
    assert ctx['connector'].count() == 0
    with ctx['db']() as db:
        assert db.get(Action, submitted.json()['id']).reason == 'DISPATCH_TOOL_CONTRACT_CHANGED'
