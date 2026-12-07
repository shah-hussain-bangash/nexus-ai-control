"""Overview contract, UTC edges, isolation and bounded ORM materialization."""
import copy
import time
from collections import Counter

import pytest
from sqlalchemy import event, select
from sqlalchemy.orm import Session

from conftest import auth
from nexus.db import Action, Agent, Approval, Audit, public
from nexus.overview import summary
from nexus.runtime_context import bind_runtime_context
from test_approval_history import records


FIXED = 1796644800.0  # Fixed epoch; chart windows use UTC, independent of host locale.


def get(ctx):
    response = ctx['client'].get('/v1/overview')
    assert response.status_code == 200, response.text
    return response.json()


def test_empty_overview_keeps_zero_values_and_seven_utc_days(ctx, monkeypatch):
    monkeypatch.setattr('nexus.overview.now', lambda: FIXED)
    auth(ctx)
    result = get(ctx)
    assert result['actions'] == result['denied'] == result['verified'] == result['unknown'] == result['pending'] == 0
    assert result['verification_rate'] == 0 and result['recent'] == []
    assert result['agents'] == 3 and 0 <= result['active_agents'] <= 3
    assert len(result['trend']) == 7 and all(d['allowed'] == d['denied'] == d['approval'] == 0 for d in result['trend'])
    assert result['cost'] is None and result['updated'] == FIXED
    auth(ctx, org='other')
    empty = get(ctx)
    assert empty['agents'] == empty['active_agents'] == empty['actions'] == 0


def test_aggregates_match_prior_contract_across_full_history(ctx, monkeypatch):
    records(ctx, 151)
    monkeypatch.setattr('nexus.overview.now', lambda: FIXED)
    today = int(FIXED // 86400) * 86400
    statuses = ['verified', 'denied', 'outcome_unknown', 'awaiting_approval', 'expired']
    decisions = ['allow', 'deny', 'require_approval', 'unexpected']
    with ctx['db'].begin() as db:
        actions = db.scalars(select(Action).order_by(Action.id)).all()
        for i, row in enumerate(actions):
            row.status = statuses[i % len(statuses)]; row.decision = decisions[i % len(decisions)]
            row.attempts = (0, 1, 4)[i % 3]
            row.created = today - (i % 10) * 86400 + (i % 2) * 500
        reviews = db.scalars(select(Approval).order_by(Approval.id)).all()
        for i, row in enumerate(reviews):
            row.status = 'approved' if i % 4 == 0 else 'pending'
            row.expires = FIXED + (i % 3 - 1)
    with ctx['db']() as db:
        rows = db.scalars(select(Action)).all()
        counts = Counter(r.status for r in rows)
        expected_recent = [public(r) for r in sorted(rows, key=lambda r: (r.created, r.id), reverse=True)[:6]]
        expected_trend = []
        for day in range(6, -1, -1):
            start = today - day * 86400
            subset = [r for r in rows if start <= r.created < start + 86400]
            expected_trend.append({'day': time.strftime('%a', time.gmtime(start)),
                **{label: sum(r.decision == decision for r in subset) for label, decision in
                    [('allowed', 'allow'), ('denied', 'deny'), ('approval', 'require_approval')]}})
        expected_pending = sum(r.status == 'pending' and r.expires > FIXED for r in db.scalars(select(Approval)))
        before = [(r.id, r.status, r.version) for r in db.scalars(select(Approval))]
        audit_before = [public(r) for r in db.scalars(select(Audit).order_by(Audit.id))]
        rate = round(100 * counts['verified'] / max(1, sum(r.attempts > 0 for r in rows)), 1)
    for _ in range(2):
        result = get(ctx)
        assert result['actions'] == 151 and result['denied'] == counts['denied']
        assert result['verified'] == counts['verified'] and result['unknown'] == counts['outcome_unknown']
        assert result['verification_rate'] == rate and result['pending'] == expected_pending
        assert result['trend'] == expected_trend and result['recent'] == expected_recent
    with ctx['db']() as db:
        assert [(r.id, r.status, r.version) for r in db.scalars(select(Approval))] == before
        assert [public(r) for r in db.scalars(select(Audit).order_by(Audit.id))] == audit_before
    assert ctx['connector'].count() == 0


@pytest.mark.parametrize('offset,expected_day', [(-6*86400-0.001, None), (-6*86400, 0),
    (-5*86400-0.001, 0), (-5*86400, 1), (0, 6), (86400-0.001, 6), (86400, None)])
def test_trend_half_open_utc_boundaries(ctx, monkeypatch, offset, expected_day):
    records(ctx, 1)
    today = int(FIXED // 86400) * 86400
    monkeypatch.setattr('nexus.overview.now', lambda: FIXED)
    with ctx['db'].begin() as db:
        row = db.scalar(select(Action)); row.created = today + offset; row.decision = 'allow'
    result = get(ctx)
    assert result['actions'] == 1  # Overall counts include records outside chart window.
    assert [d['allowed'] for d in result['trend']] == [int(i == expected_day) for i in range(7)]


def test_overview_hydrates_only_six_actions_no_agents_or_approvals(ctx):
    records(ctx, 240)
    loaded = []
    def capture(session, instance):
        if isinstance(instance, (Action, Agent, Approval)): loaded.append(type(instance))
    event.listen(Session, 'loaded_as_persistent', capture)
    try:
        result = get(ctx)
    finally:
        event.remove(Session, 'loaded_as_persistent', capture)
    assert result['actions'] == 240 and len(result['recent']) == 6
    assert Counter(loaded) == {Action: 6}


def test_explicit_scope_survives_other_records_and_selected_empty_environment(ctx):
    records(ctx, 9)
    with ctx['db'].begin() as db:
        source = db.scalar(select(Action))
        agent = db.get(Agent, source.agent_id)
        values = {c.name: copy.deepcopy(getattr(agent, c.name)) for c in Agent.__table__.columns}
        values.update(id='overview-hidden-agent', org_id='other', owner_id='other-user')
        db.add(Agent(**values))
    auth(ctx)
    assert get(ctx)['actions'] == 9 and get(ctx)['agents'] == 3
    _, user_id = auth(ctx, org='other')
    with ctx['db']() as db:
        from nexus.db import User
        user = db.get(User, user_id)
        bind_runtime_context(db, 'other', 'staging')
        other = summary(db, user, ctx['settings'])
        assert other['agents'] == 1 and other['actions'] == other['pending'] == 0 and other['recent'] == []
        # Trusted internal helper still requires and follows a bound environment.
        bind_runtime_context(db, 'other', 'production')
        empty = summary(db, user, ctx['settings'])
        assert empty['agents'] == empty['actions'] == empty['pending'] == 0 and empty['recent'] == []
