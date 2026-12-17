"""Detect disposable stored-state corruption, not a public payload-write bypass."""
from copy import deepcopy
from contextlib import closing
import json
import pytest
from sqlalchemy import select
from conftest import submit, approve, auth
from nexus.db import Action, Audit
from nexus.worker import run_once


@pytest.mark.parametrize('corruption', [
    'omitted_argument', 'changed_argument', 'null_envelope', 'array_envelope', 'fingerprint',
])
def test_reconciliation_rejects_corruption_before_lookup_and_recovers_original(ctx, monkeypatch, corruption):
    submitted = submit(ctx, simulation='timeout_after_commit')
    assert submitted.status_code == 202
    action_id = submitted.json()['id']
    assert approve(ctx).status_code == 200
    assert run_once(ctx['db'], ctx['settings'], ctx['connector'])
    receipt = ctx['connector'].lookup(action_id)
    with ctx['db'].begin() as db:
        action = db.get(Action, action_id)
        assert action.status == 'outcome_unknown' and action.attempts == 1
        original_envelope, original_hash = deepcopy(action.envelope), action.payload_hash
        original_audit = {(e.id, e.event) for e in db.scalars(select(Audit).where(Audit.action_id == action_id))}
        changed = deepcopy(original_envelope)
        if corruption == 'omitted_argument':
            del changed['arguments']['purpose']
        elif corruption == 'changed_argument':
            changed['arguments']['amount'] = '1.00'
        elif corruption == 'null_envelope':
            changed = None
        elif corruption == 'array_envelope':
            changed = []
        else:
            action.payload_hash = '0' * 64
        action.envelope = changed

    lookups = []
    original_lookup = ctx['connector'].lookup
    def lookup(*args, **kwargs):
        lookups.append(1)
        return original_lookup(*args, **kwargs)
    monkeypatch.setattr(ctx['connector'], 'lookup', lookup)
    headers, _ = auth(ctx)
    response = ctx['client'].post('/v1/actions/' + action_id + '/reconcile', headers=headers)
    assert response.status_code == 409 and response.json()['error']['code'] == 'PAYLOAD_CHANGED'
    assert lookups == []
    with ctx['db'].begin() as db:
        action = db.get(Action, action_id)
        assert action.status == 'outcome_unknown' and action.attempts == 1
        assert action.verification == {'matched': False, 'result': {}}
        assert {(e.id, e.event) for e in db.scalars(select(Audit).where(Audit.action_id == action_id))} == original_audit
        # Restore only the original disposable fixture evidence; no restore API is added.
        action.envelope, action.payload_hash = original_envelope, original_hash

    recovered = ctx['client'].post('/v1/actions/' + action_id + '/reconcile', headers=headers)
    assert recovered.status_code == 200 and recovered.json()['status'] == 'verified'
    assert recovered.json()['verification']['result'] == receipt and lookups == [1]
    assert ctx['client'].post('/v1/actions/' + action_id + '/reconcile', headers=headers).status_code == 409
    assert lookups == [1] and ctx['connector'].count() == 1
    with closing(ctx['connector'].connect()) as business:
        calls = business.execute('SELECT intent FROM calls').fetchall()
        effects = business.execute('SELECT intent,payload FROM results').fetchall()
    assert calls == [(action_id,)] and len(effects) == 1
    assert effects[0][0] == action_id and json.loads(effects[0][1]) == receipt
    with ctx['db']() as db:
        action = db.get(Action, action_id)
        events = {(e.id, e.event) for e in db.scalars(select(Audit).where(Audit.action_id == action_id))}
        assert action.status == 'verified' and action.attempts == 1 and action.payload_hash == original_hash
        assert original_audit.issubset(events)
        assert len(events - original_audit) == 1 and next(iter(events - original_audit))[1] == 'execution.reconciled'
