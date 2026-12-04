"""Deterministic two-worker interleaving: expired dispatch must not erase recovery."""
from concurrent.futures import ThreadPoolExecutor
from threading import Event
import pytest
from sqlalchemy import select
from conftest import auth, submit
from nexus.db import Action, Audit, now
from nexus.mock_connector import UncertainOutcome
from nexus.worker import run_once


@pytest.mark.parametrize('late_response', ['success', 'timeout', 'rejection'])
@pytest.mark.parametrize('reconcile_before_return', [True, False])
def test_expired_worker_cannot_overwrite_reconciliation_or_resolve_unknown(
        ctx, late_response, reconcile_before_return):
    response=submit(ctx,amount='3000.00')
    assert response.status_code==202
    action_id=response.json()['id']
    entered=Event();release=Event()
    original=ctx['connector']

    class PausedResponse:
        def invoke(self,intent,envelope,simulation='normal'):
            result=original.invoke(intent,envelope,'normal')
            entered.set()
            assert release.wait(15), 'Test failed to release synthetic connector'
            if late_response=='timeout':raise UncertainOutcome('Synthetic late timeout')
            if late_response=='rejection':raise ValueError('Synthetic late rejection')
            return result

    with ThreadPoolExecutor(max_workers=1) as pool:
        running=pool.submit(run_once,ctx['db'],ctx['settings'],PausedResponse())
        try:
            assert entered.wait(10)
            with ctx['db'].begin() as db:
                action=db.get(Action,action_id)
                assert action.status=='executing'
                action.lease_until=now()-1
            # A different worker recovers the lease; it must not replay the call.
            assert run_once(ctx['db'],ctx['settings'],original) is False
            headers,_=auth(ctx)
            if reconcile_before_return:
                result=ctx['client'].post('/v1/actions/'+action_id+'/reconcile',headers=headers)
                assert result.status_code==200 and result.json()['status']=='verified'
        finally:
            release.set()
        assert running.result(timeout=10) is True
    with ctx['db']() as db:
        action=db.get(Action,action_id)
        assert action.status==('verified' if reconcile_before_return else 'outcome_unknown')
        if reconcile_before_return:assert action.verification['reconciled'] is True
        events=list(db.scalars(select(Audit).where(Audit.action_id==action_id).order_by(Audit.created)))
        assert sum(x.event=='execution.started' for x in events)==1
        assert sum(x.event=='execution.lease_expired' for x in events)==1
        assert sum(x.event=='execution.late_result_ignored' for x in events)==1
        assert not any(x.event in ('execution.failed','execution.verified','execution.outcome_unknown') for x in events)
    if not reconcile_before_return:
        headers,_=auth(ctx)
        result=ctx['client'].post('/v1/actions/'+action_id+'/reconcile',headers=headers)
        assert result.status_code==200 and result.json()['status']=='verified'
    # Restart/poll neither replays nor erases the reconciled proof.
    for _ in range(2):assert run_once(ctx['db'],ctx['settings'],original) is False
    assert original.count()==1
    with ctx['db']() as db:
        action=db.get(Action,action_id)
        assert action.attempts==1 and action.verification['reconciled'] is True
        assert len(list(db.scalars(select(Audit).where(Audit.action_id==action_id,Audit.event=='execution.reconciled'))))==1
