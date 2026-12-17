"""Approver eligibility is revalidated at the persisted dispatch cutoff."""
import pytest
from sqlalchemy import select
from nexus.db import User, Action
from nexus.worker import run_once
from conftest import submit, approve

@pytest.mark.parametrize('change',['deactivate','remove_permission'])
def test_approved_request_blocks_if_reviewer_loses_eligibility(ctx,change):
    response=submit(ctx);assert response.status_code==202
    id=response.json()['id']
    assert approve(ctx).status_code==200
    with ctx['db'].begin() as db:
        user=db.scalar(select(User).where(User.role=='approver'))
        if change=='deactivate':user.active=0
        else:user.role='auditor'
    assert run_once(ctx['db'],ctx['settings'],ctx['connector'])
    with ctx['db']() as db:
        row=db.get(Action,id)
        assert row.status=='blocked' and row.reason=='DISPATCH_AUTHORIZATION_CHANGED'
        assert row.verification=={}
