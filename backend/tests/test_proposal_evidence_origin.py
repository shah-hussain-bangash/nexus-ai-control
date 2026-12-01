"""Origin metadata in unsigned workflow snapshots; synthetic proposals only."""
from test_plan_proposals import source,preview,queue


def proposal(ctx):
    h,request,_=source(ctx,purchase=False,review=False)
    receipt=preview(ctx,h,request).json()
    response=queue(ctx,h,request,receipt)
    assert response.status_code==201,response.text
    return request,receipt,response.json()


def test_proposal_export_identifies_recorded_immutable_origin(ctx):
    request,receipt,run=proposal(ctx)
    response=ctx['client'].get('/v1/agent-runs/'+run['id']+'/evidence')
    assert response.status_code==200,response.text
    assert response.json()['payload']['run']['proposal_origin']=={
        'status':'recorded','call_id':request['call_id'],'preview_digest':receipt['preview_digest']}


import copy
import json
import pytest
from sqlalchemy import select,func
from conftest import auth
from test_durable import create
from test_evidence_verifier import resign
from nexus.db import DurableRun,InferenceCall,Audit
from nexus.service import canonical
from nexus.security import digest
from nexus.evidence_verifier import verify_report,parse_report,InvalidEvidence


def exported(ctx,id):
    response=ctx['client'].get('/v1/agent-runs/'+id+'/evidence')
    assert response.status_code==200,response.text
    return response.json()


def test_export_and_offline_verification_do_not_load_answer_text_or_dispatch(ctx):
    request,receipt,run=proposal(ctx)
    with ctx['db'].begin() as db:
        row=db.get(InferenceCall,request['call_id'])
        row.result={'answer_retention':{'removed':True},'answer':'PRIVATE-RETAINED-ANSWER'}
    with ctx['db']() as db:before=db.scalar(select(func.count()).select_from(Audit))
    report=exported(ctx,run['id'])
    result=verify_report(parse_report(json.dumps(report).encode()))
    assert result['proposal_origin_status']=='recorded' and not result['authenticated_signature']
    assert result['status']=='queued' and 'PRIVATE' not in json.dumps(report)
    assert 'SUP-DEMO-104' not in json.dumps(report) and ctx['connector'].count()==0
    with ctx['db']() as db:assert db.scalar(select(func.count()).select_from(Audit))==before


def test_absent_origin_is_not_inferred_to_be_manual_or_model_generated(ctx):
    run=create(ctx,review=False,purchase=False)
    report=exported(ctx,run['id'])
    assert report['payload']['run']['proposal_origin']=={'status':'not_recorded'}
    assert verify_report(report)['proposal_origin_status']=='not_recorded'
    # Historical v1 reports without this optional field continue to verify.
    del report['payload']['run']['proposal_origin']
    assert verify_report(resign(report))['proposal_origin_status']=='not_recorded'


@pytest.mark.parametrize('origin',[
    None,{}, {'status':'authenticated'}, {'status':'not_recorded','call_id':'extra'},
    {'status':'recorded'}, {'status':'recorded','call_id':'','preview_digest':'a'*64},
    {'status':'recorded','call_id':'https://private.invalid','preview_digest':'a'*64},
    {'status':'recorded','call_id':'call','preview_digest':True},
    {'status':'recorded','call_id':'call','preview_digest':'A'*64},
    {'status':'recorded','call_id':'call','preview_digest':'a'*64,'answer':'PRIVATE'},
])
def test_offline_origin_shape_remains_strict_even_with_recomputed_checksum(ctx,origin):
    _,_,run=proposal(ctx)
    report=exported(ctx,run['id'])
    report['payload']['run']['proposal_origin']=origin
    with pytest.raises(InvalidEvidence):verify_report(resign(report))


@pytest.mark.parametrize('source',[
    None,{}, {'call_id':'PRIVATE','preview_digest':'bad'},
    {'call_id':'call','preview_digest':'a'*64,'answer':'PRIVATE'},
])
def test_export_rejects_malformed_definition_origin_without_echoing_it(ctx,source):
    _,_,run=proposal(ctx)
    with ctx['db'].begin() as db:
        row=db.get(DurableRun,run['id'])
        row.definition={**row.definition,'proposal_source':source}
        row.request_digest=row.payload_hash=digest(canonical(row.definition))
    response=ctx['client'].get('/v1/agent-runs/'+run['id']+'/evidence')
    assert response.status_code==409 and response.json()['error']['code']=='RUN_EVIDENCE_INCONSISTENT'
    assert 'PRIVATE' not in response.text


def test_recomputed_unsigned_origin_reference_does_not_authenticate_a_source(ctx):
    _,_,run=proposal(ctx)
    report=exported(ctx,run['id'])
    report['payload']['run']['proposal_origin']['call_id']='synthetic-unconfirmed-source'
    result=verify_report(resign(report))
    assert result['file_integrity']=='valid' and result['proposal_origin_status']=='recorded'
    assert not result['authenticated_signature'] and 'does not prove authenticity' in result['boundary']
