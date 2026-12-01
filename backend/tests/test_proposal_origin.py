"""Model-proposal origin identity; disposable saved answers only."""
import json
from conftest import auth
from test_plan_proposals import source,preview,queue
from test_inference_retention import call


def test_identical_workflow_from_different_saved_call_cannot_reuse_queue_key(ctx):
    h,request,workflow=source(ctx)
    receipt=preview(ctx,h,request).json()
    first=queue(ctx,h,request,receipt)
    assert first.status_code==201,first.text
    second_id=call(ctx,marker=json.dumps(workflow))
    h,_=auth(ctx)
    second={**request,'call_id':second_id}
    second_receipt=preview(ctx,h,second).json()
    response=queue(ctx,h,second,second_receipt)
    assert response.status_code==409,response.text
    assert ctx['connector'].count()==0


import pytest
from sqlalchemy import select,func
from nexus.db import DurableRun,Audit,Policy,InferenceCall
from nexus.security import digest
from nexus.service import canonical
from test_durable import advance


def test_new_run_pins_origin_and_replays_once_without_execution(ctx):
    h,request,_=source(ctx)
    receipt=preview(ctx,h,request).json()
    first=queue(ctx,h,request,receipt).json()
    expected={'call_id':request['call_id'],'preview_digest':receipt['preview_digest']}
    assert first['definition']['proposal_source']==expected
    assert queue(ctx,h,request,receipt).json()['id']==first['id']
    with ctx['db']() as db:
        run=db.get(DurableRun,first['id'])
        assert digest(canonical(run.definition))==run.request_digest==run.payload_hash
        events=db.scalars(select(Audit).where(Audit.event=='agent_run.proposal_reviewed')).all()
        assert len(events)==1
        assert db.scalar(select(func.count()).select_from(DurableRun))==1
    assert ctx['connector'].count()==0


def test_new_preview_of_same_source_cannot_reuse_original_key(ctx):
    h,request,_=source(ctx)
    receipt=preview(ctx,h,request).json()
    assert queue(ctx,h,request,receipt).status_code==201
    with ctx['db'].begin() as db:
        db.scalar(select(Policy).where(Policy.org_id=='northstar',Policy.active==1)).version+=1
    changed=preview(ctx,h,request).json()
    assert changed['preview_digest']!=receipt['preview_digest']
    assert queue(ctx,h,request,changed).status_code==409


@pytest.mark.parametrize('first_endpoint',['proposal','generic'])
def test_proposal_and_generic_creation_do_not_share_provenance(ctx,first_endpoint):
    h,request,workflow=source(ctx)
    receipt=preview(ctx,h,request).json()
    body={**workflow,'agent_id':request['agent_id']}
    generic_headers={**h,'Idempotency-Key':'reviewed-plan-0001'}
    if first_endpoint=='proposal':
        assert queue(ctx,h,request,receipt).status_code==201
        response=ctx['client'].post('/v1/agent-runs',headers=generic_headers,json=body)
    else:
        assert ctx['client'].post('/v1/agent-runs',headers=generic_headers,json=body).status_code==201
        response=queue(ctx,h,request,receipt)
    assert response.status_code==409,response.text
    assert ctx['connector'].count()==0


def legacy(ctx,id):
    with ctx['db'].begin() as db:
        run=db.get(DurableRun,id)
        definition={k:v for k,v in run.definition.items() if k!='proposal_source'}
        run.definition=definition
        run.payload_hash=run.request_digest=digest(canonical(definition))


@pytest.mark.parametrize('audit_state',['intact','missing','wrong_source','duplicate'])
def test_legacy_replay_needs_one_original_scoped_review_but_recovery_remains_available(ctx,audit_state):
    h,request,_=source(ctx)
    receipt=preview(ctx,h,request).json()
    first=queue(ctx,h,request,receipt).json()
    legacy(ctx,first['id'])
    with ctx['db'].begin() as db:
        event=db.scalar(select(Audit).where(Audit.event=='agent_run.proposal_reviewed'))
        if audit_state=='missing':db.delete(event)
        if audit_state=='wrong_source':event.detail={**event.detail,'call_id':'different-source'}
        if audit_state=='duplicate':db.add(Audit(org_id=event.org_id,env=event.env,actor=event.actor,
            event=event.event,detail=dict(event.detail)))
    response=queue(ctx,h,request,receipt)
    assert response.status_code==(201 if audit_state=='intact' else 409),response.text
    recovered=ctx['client'].post('/v1/agent-runs/recover',headers=h,json={'key':'reviewed-plan-0001'})
    assert recovered.status_code==200 and recovered.json()['id']==first['id']
    assert ctx['connector'].count()==0


def test_run_recovery_survives_answer_retention_and_keeps_pinned_origin(ctx):
    h,request,_=source(ctx,purchase=False,review=False)
    receipt=preview(ctx,h,request).json()
    first=queue(ctx,h,request,receipt).json()
    with ctx['db'].begin() as db:
        row=db.get(InferenceCall,request['call_id']);row.result={'answer_retention':{'removed':True}}
    assert queue(ctx,h,request,receipt).status_code==409
    recovered=ctx['client'].post('/v1/agent-runs/recover',headers=h,json={'key':'reviewed-plan-0001'})
    assert recovered.json()['definition']['proposal_source']==first['definition']['proposal_source']
    assert advance(ctx,first['id'])['status']=='succeeded'


def test_generic_api_cannot_inject_server_provenance(ctx):
    h,request,workflow=source(ctx)
    response=ctx['client'].post('/v1/agent-runs',headers={**h,'Idempotency-Key':'generic-forged-proposal'},
        json={**workflow,'agent_id':request['agent_id'],'proposal_source':{'call_id':request['call_id']}})
    assert response.status_code==422
