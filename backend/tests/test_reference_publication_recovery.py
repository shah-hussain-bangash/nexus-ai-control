"""Recovery reads the original producer receipt without authorizing new publication."""
from copy import deepcopy
from sqlalchemy import select,func
from conftest import auth
from test_reference_handoff import reference,publish,send,grant,BASE,EVENT
from nexus.db import WorkbenchRun,Audit,now


def test_own_matching_delivery_recovers_after_producer_revocation_and_source_deletion(ctx,reference):
    receipt=publish(ctx,reference)
    grant(ctx,'reference-publisher',version=1)
    headers,_=auth(ctx)
    response=ctx['client'].request('DELETE','/v1/documents/'+reference['document']['id'],headers=headers,
        json={'expected_version':1,'note':'Remove synthetic source after delivery.'})
    assert response.status_code==200
    recovered=send(ctx,reference['message'])
    assert recovered.status_code==200,recovered.text
    assert recovered.json()['id']==receipt['id'] and recovered.json()['replayed']
    changed={**reference['message'],'review_ref':'different-review'}
    assert send(ctx,changed).status_code==409
    other=send(ctx,reference['message'],role='owner')
    assert other.status_code==409 and 'source' not in other.json()
    fresh={**reference['message'],'evidence_id':'12345678-1234-1234-1234-123456789abc'}
    assert send(ctx,fresh).status_code==403
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind==EVENT))==1
        assert db.scalar(select(func.count()).select_from(Audit).where(Audit.event=='reference_evidence.received'))==1
    assert ctx['connector'].count()==0


def test_unrecorded_expiry_is_distinct_from_a_future_clock_even_without_producer_access(ctx,reference):
    grant(ctx,'reference-publisher',version=1)
    message=deepcopy(reference['message'])
    message.update(issued_at=int(now())-3600,expires_at=int(now())-1)
    expired=send(ctx,message)
    assert expired.status_code==409 and expired.json()['error']['code']=='REFERENCE_EVENT_EXPIRED'
    message.update(issued_at=int(now())+120,expires_at=int(now())+600)
    future=send(ctx,message)
    assert future.status_code==409 and future.json()['error']['code']=='REFERENCE_EVENT_CLOCK_SKEW'
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind==EVENT))==0
