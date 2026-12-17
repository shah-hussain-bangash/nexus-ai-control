"""Synthetic failure signals and post-approval dispatch evidence."""
import pytest
from sqlalchemy import select
from conftest import auth,approve,submit
from nexus.db import Action,Approval,Audit,Grant,Policy,User,now
from nexus.worker import run_once


@pytest.mark.parametrize('change',['expiry','payload','policy','grant','requester'])
def test_post_review_change_blocks_effect_and_records_audit(ctx,change):
    action_id=submit(ctx).json()['id']
    assert approve(ctx).status_code==200
    with ctx['db'].begin() as db:
        action=db.get(Action,action_id)
        if change=='expiry':db.scalar(select(Approval).where(Approval.action_id==action_id)).expires=now()-1
        if change=='payload':action.envelope={**action.envelope,'arguments':{**action.envelope['arguments'],'amount':'1.00'}}
        if change=='policy':db.scalar(select(Policy).where(Policy.org_id==action.org_id,Policy.active==1)).version+=1
        if change=='grant':
            grant=db.scalar(select(Grant).where(Grant.agent_id==action.agent_id,Grant.tool_id==action.tool_id,Grant.scope=='purchase:create'))
            db.delete(grant)
        if change=='requester':db.get(User,action.requester_id).active=0
    assert run_once(ctx['db'],ctx['settings'],ctx['connector']) is True
    assert ctx['connector'].count()==0
    with ctx['db']() as db:
        assert db.get(Action,action_id).status=='blocked'
        events=list(db.scalars(select(Audit.event).where(Audit.action_id==action_id)))
        assert events.count('execution.blocked')==1 and 'execution.started' not in events
    assert run_once(ctx['db'],ctx['settings'],ctx['connector']) is False
    assert ctx['connector'].count()==0


def test_failed_stalled_and_uncertain_work_have_scoped_operational_signals(ctx):
    for i in range(3):
        submit(ctx,amount='3000.00',simulation='fail_before_commit',key=f'synthetic-failure-{i:04}')
        assert run_once(ctx['db'],ctx['settings'],ctx['connector'])
    submit(ctx,amount='3000.00',simulation='timeout_after_commit',key='synthetic-unknown-0001')
    assert run_once(ctx['db'],ctx['settings'],ctx['connector'])
    action_id=submit(ctx,amount='3000.00',key='synthetic-expired-0001').json()['id']
    with ctx['db'].begin() as db:
        row=db.get(Action,action_id);row.status='executing';row.created=now()-65;row.lease_until=now()-1
    submit(ctx,amount='3000.00',key='synthetic-queue-age-0001')
    with ctx['db'].begin() as db:
        row=db.scalar(select(Action).where(Action.status=='queued'));row.created=now()-20
    auth(ctx)
    values=ctx['client'].get('/v1/runtime-operations').json()
    assert values['recent_execution_failures']==3 and values['recent_failure_window_seconds']==900
    assert values['expired_executing_claims']==1 and values['oldest_executing_action_age_seconds']>=65
    assert values['actions']['outcome_unknown']==1 and values['oldest_queued_action_age_seconds']>=20
    assert ctx['connector'].count()==1
    auth(ctx,org='other')
    foreign=ctx['client'].get('/v1/runtime-operations').json()
    assert foreign['expired_executing_claims']==foreign['recent_execution_failures']==0
    assert foreign['oldest_executing_action_age_seconds']==0 and foreign['actions']=={}
    ctx['settings'].metrics_token='synthetic-metrics-token-'+'z'*32
    response=ctx['client'].get('/metrics',headers={'X-Nexus-Metrics-Token':ctx['settings'].metrics_token})
    assert response.status_code==200 and 'nexus_expired_executing_claims 1' in response.text
    assert 'nexus_recent_execution_failures 3' in response.text
    assert 'northstar' not in response.text and action_id not in response.text
