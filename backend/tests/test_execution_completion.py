import pytest
from sqlalchemy import select
from conftest import submit
from nexus.db import Action, Audit
from nexus.mock_connector import UncertainOutcome
from nexus.worker import run_once
import nexus.worker as worker


@pytest.mark.parametrize('field,value', [
    ('status', 'outcome_unknown'), ('status', 'verified'), ('status', 'failed'),
    ('attempts', 2), ('lease_until', 1.0),
])
def test_superseded_completion_preserves_newer_record(ctx, field, value):
    submitted = submit(ctx, amount='3000.00')
    identifier = submitted.json()['id']
    original = ctx['connector'].invoke
    class ChangedDuringCall:
        def invoke(self, *args):
            result = original(*args)
            with ctx['db'].begin() as db:
                action = db.get(Action, identifier)
                setattr(action, field, value)
                action.verification = {'newer_record': True}
                action.external_ref = 'NEWER-REF'
            return result
    assert run_once(ctx['db'], ctx['settings'], ChangedDuringCall())
    with ctx['db']() as db:
        action = db.get(Action, identifier)
        assert getattr(action, field) == value
        assert action.verification == {'newer_record': True}
        assert action.external_ref == 'NEWER-REF'
        event = db.scalar(select(Audit).where(Audit.action_id == identifier,
                                             Audit.event == 'execution.completion_ignored'))
        assert event and event.org_id == action.org_id and event.env == action.env
    assert ctx['connector'].count() == 1


@pytest.mark.parametrize('outcome', ['success', 'value_error', 'uncertain'])
def test_completion_after_lease_is_unknown_without_replay(ctx, monkeypatch, outcome):
    submitted = submit(ctx, amount='3000.00')
    identifier = submitted.json()['id']
    original = ctx['connector'].invoke
    class ExpiredDuringCall:
        def invoke(self, *args):
            result = original(*args)
            with ctx['db']() as db:
                deadline = db.get(Action, identifier).lease_until
            monkeypatch.setattr(worker, 'now', lambda: deadline + 1)
            if outcome == 'value_error':
                raise ValueError('synthetic late failure')
            if outcome == 'uncertain':
                raise UncertainOutcome('synthetic late timeout')
            return result
    assert run_once(ctx['db'], ctx['settings'], ExpiredDuringCall())
    with ctx['db']() as db:
        action = db.get(Action, identifier)
        assert action.status == 'outcome_unknown'
        assert action.reason == 'EXECUTION_COMPLETION_AFTER_LEASE'
        assert action.verification == {} and action.external_ref is None
        assert db.scalar(select(Audit).where(Audit.action_id == identifier,
                                            Audit.event == 'execution.completion_expired'))
    assert ctx['connector'].count() == 1
    assert not run_once(ctx['db'], ctx['settings'], ctx['connector'])
    assert ctx['connector'].count() == 1


def test_current_completion_records_verified_result(ctx):
    submitted = submit(ctx, amount='3000.00')
    assert run_once(ctx['db'], ctx['settings'], ctx['connector'])
    with ctx['db']() as db:
        action = db.get(Action, submitted.json()['id'])
        assert action.status == 'verified' and action.verification['matched']
    assert ctx['connector'].count() == 1
