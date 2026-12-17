"""One business journey; synthetic Business v1 reference, never an external ERP."""
import base64
from dataclasses import replace
import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from conftest import identifiers, assign_staging, auth
from nexus.app import create_app
from nexus.business_connector import HTTPBusiness
from nexus.business_reference import ReferenceBusinessStore, create_reference_gateway
from nexus.db import Action, Audit, Approval, EnvironmentAssignment, Grant, Policy, Tool, User, now
from nexus.security import password_hash
from nexus.worker import run_once
from test_business_reference import reference, counts, TOKEN


def login(client, email):
    assert client.post('/auth/local/login',json={'email':email,'password':'Test-Only-Password-123!'}).status_code==200
    me=client.get('/v1/me').json()
    context=me['runtime_context']
    return {'X-CSRF-Token':me['csrf'],'X-Nexus-Environment':me['environment'],
            'X-Nexus-Context-ID':context['binding_id'],'X-Nexus-Context-Revision':str(context['revision'])}


def binding(ctx, gateway, monkeypatch, mode='lost_response'):
    settings=replace(ctx['settings'],business_connector='http',business_base_url='https://reference.customer.invalid/api/v1',
        business_host='reference.customer.invalid',business_tenant='demo-tenant',business_token_env='NEXUS_FLAGSHIP_TEST_KEY')
    monkeypatch.setenv('NEXUS_FLAGSHIP_TEST_KEY',TOKEN)
    calls=[]
    def send(request):
        assert request.url.scheme=='https' and request.url.host=='reference.customer.invalid'
        calls.append((request.method,request.url.path))
        if mode=='connect_loss':raise httpx.ConnectError('Synthetic connection loss',request=request)
        response=gateway.request(request.method,request.url.path,headers=dict(request.headers),content=request.content)
        if mode=='lost_response' and request.method=='POST':
            assert response.status_code==201
            raise httpx.ReadTimeout('Synthetic timeout after committed effect',request=request)
        return httpx.Response(response.status_code,headers={'Content-Type':'application/json'},content=response.content)
    connector=HTTPBusiness(settings,transport=httpx.MockTransport(send))
    ctx['app'].state.connector=connector
    # Admission and worker must bind the identical destination.
    for key in ['business_connector','business_base_url','business_host','business_tenant','business_token_env']:
        setattr(ctx['settings'],key,getattr(settings,key))
    return settings,connector,calls


def request_body(ctx):
    agent,tool=identifiers(ctx)
    return {'agent_id':agent,'tool_id':tool,'request':{'action':'purchase:create','resource':'purchase_requests',
        'arguments':{'supplier_id':'SUP-DEMO-104','amount':'12500.00','currency':'USD','purpose':'Synthetic approved procurement request'},'simulation':'normal'}}


def decision(client,headers,approval,**changes):
    return client.post('/v1/approvals/'+approval['id']+'/decision',headers=headers,json={
        'decision':'approve','expected_version':approval['version'],'request_hash':approval['payload_hash'],
        'comment':'Independently reviewed exact synthetic purchase',**changes})


def test_flagship_purchase_authorized_evidence_review_and_reopened_reconciliation(ctx,reference,monkeypatch,record_testsuite_property):
    store,gateway,grants=reference
    settings,connector,calls=binding(ctx,gateway,monkeypatch)
    client=ctx['client'];owner=login(client,'owner@nexus.local')
    with ctx['db'].begin() as db:
        person=User(id='flagship-requester',org_id='northstar',email='requester@test.invalid',name='Synthetic requester',role='engineer',password_hash=password_hash('Test-Only-Password-123!'))
        db.add(person);db.flush();assign_staging(db,person)
    document=client.post('/v1/documents',headers={**owner,'Idempotency-Key':'flagship-policy-0001'},json={
        'title':'Synthetic procurement policy','filename':'policy.txt','allowed_roles':['approver','engineer'],
        'content_base64':base64.b64encode(b'Flagship procurement: independent review required above USD 5000.').decode()})
    assert document.status_code==201
    doc=document.json()
    requester=login(client,'requester@test.invalid')
    assert client.get('/v1/documents/search?q=Flagship').json()['items'][0]['document_id']==doc['id']
    assert client.put('/v1/documents/'+doc['id']+'/access',headers=requester,json={
        'expected_version':1,'allowed_roles':['auditor'],'allowed_users':[],'note':'Attempt ungranted policy sharing.'}).status_code==403
    with TestClient(ctx['app']) as reviewer, TestClient(ctx['app']) as auditor:
        review_headers=login(reviewer,'reviewer@nexus.local')
        audit_headers=login(auditor,'auditor@nexus.local')
        assert reviewer.get('/v1/documents/search?q=Flagship').json()['items'][0]['document_id']==doc['id']
        assert auditor.get('/v1/documents/search?q=Flagship').json()['items']==[]
        assert auditor.get('/v1/documents/'+doc['id']).status_code==404
        payload=request_body(ctx);key={'Idempotency-Key':'flagship-purchase-0001'}
        assert auditor.post('/v1/console/actions',headers={**audit_headers,**key},json=payload).status_code==403
        assert reviewer.post('/v1/console/actions',headers={**review_headers,**key},json=payload).status_code==403
        submitted=client.post('/v1/console/actions',headers={**requester,**key},json=payload)
        assert submitted.status_code==202 and submitted.json()['status']=='awaiting_approval'
        action=submitted.json();approval=reviewer.get('/v1/approvals').json()[0]
        with TestClient(ctx['app']) as foreign:
            auth({**ctx,'client':foreign},org='other')
            assert foreign.get('/v1/actions/'+action['id']).status_code==404
            assert foreign.get('/v1/documents/'+doc['id']).status_code==404
        assert client.get('/v1/actions/'+action['id'],headers={'X-Nexus-Environment':'production'}).status_code in (403,409)
        assert decision(client,requester,approval).status_code==403
        assert decision(reviewer,review_headers,approval,request_hash='0'*64).status_code==409
        assert not run_once(ctx['db'],settings,connector) and counts(store)==(0,0) and calls==[]
        assert decision(reviewer,review_headers,approval).status_code==200
        assert run_once(ctx['db'],settings,connector)
        with ctx['db']() as db:
            stored=db.get(Action,action['id']);approved=db.scalar(select(Approval).where(Approval.action_id==stored.id))
            assert stored.status=='outcome_unknown' and stored.attempts==1
            assert approved.approver_id!=stored.requester_id and approved.payload_hash==stored.payload_hash
        assert counts(store)==(1,1)
        replay=client.post('/v1/console/actions',headers={**requester,**key},json=payload)
        assert replay.status_code==202,replay.json()
        assert replay.json()['id']==action['id']
        changed={**payload,'request':{**payload['request'],'arguments':{**payload['request']['arguments'],'amount':'13000.00'}}}
        assert client.post('/v1/console/actions',headers={**requester,**key},json=changed).status_code==409
        assert not run_once(ctx['db'],settings,connector) and len(calls)==1
    # Reopen both persisted stores and recreate API/adapter components. This is
    # component restart evidence, not an OS-process crash/cutover claim.
    reopened=ReferenceBusinessStore.open(store.path.parent)
    recovered=create_app(settings)
    try:
        with TestClient(create_reference_gateway(reopened,grants)) as reopened_gateway:
            _,new_connector,new_calls=binding(ctx,reopened_gateway,monkeypatch,mode='normal')
            recovered.state.connector=new_connector
            assert not run_once(recovered.state.factory,settings,new_connector)
            with TestClient(recovered) as reopened_api:
                headers=login(reopened_api,'requester@test.invalid')
                response=reopened_api.post('/v1/actions/'+action['id']+'/reconcile',headers=headers)
                assert response.status_code==200 and response.json()['status']=='verified'
                assert response.json()['verification']['reconciled'] is True
                assert response.json()['verification']['result']['amount']=='12500.00'
            assert [m for m,_ in calls]==['POST'] and [m for m,_ in new_calls]==['GET']
            for _ in range(3):assert not run_once(recovered.state.factory,settings,new_connector)
            assert counts(reopened)==(1,1)
            with recovered.state.factory() as db:
                row=db.get(Action,action['id']);assert row.status=='verified' and row.attempts==1
                events=list(db.scalars(select(Audit).where(Audit.action_id==row.id)))
                names=[e.event for e in events]
                assert names.count('execution.started')==names.count('execution.outcome_unknown')==names.count('execution.reconciled')==1
                assert any(e.actor==approved.approver_id and e.event.startswith('approval.') for e in events)
                record_testsuite_property('flagship.reference_effect_count',counts(reopened)[1])
                record_testsuite_property('flagship.dispatch_attempts',row.attempts)
                record_testsuite_property('flagship.reference_transport_methods',','.join(m for m,_ in calls+new_calls))
                record_testsuite_property('flagship.audit_events',','.join(names))
                record_testsuite_property('flagship.scope','synthetic reference; component reopen; no external network')
    finally:recovered.state.engine.dispose()


@pytest.mark.parametrize('change',['expiry','payload','policy','grant','tool_status','tool_version','reviewer_inactive','reviewer_permission','reviewer_membership','reviewer_missing','self_review'])
def test_flagship_dispatch_revalidation_never_reaches_reference_effect(ctx,reference,monkeypatch,change):
    store,gateway,_=reference;settings,connector,calls=binding(ctx,gateway,monkeypatch,mode='normal')
    client=ctx['client'];owner=login(client,'owner@nexus.local')
    action=client.post('/v1/console/actions',headers={**owner,'Idempotency-Key':'flagship-revalidation-0001'},json=request_body(ctx)).json()
    with TestClient(ctx['app']) as reviewer:
        headers=login(reviewer,'reviewer@nexus.local');approval=reviewer.get('/v1/approvals').json()[0]
        assert decision(reviewer,headers,approval).status_code==200
    with ctx['db'].begin() as db:
        row=db.get(Action,action['id'])
        if change=='expiry':db.scalar(select(Approval).where(Approval.action_id==row.id)).expires=now()-1
        if change=='payload':row.envelope={**row.envelope,'arguments':{**row.envelope['arguments'],'amount':'1.00'}}
        if change=='policy':db.scalar(select(Policy).where(Policy.org_id==row.org_id,Policy.active==1)).version+=1
        if change=='grant':db.delete(db.scalar(select(Grant).where(Grant.agent_id==row.agent_id,Grant.tool_id==row.tool_id,Grant.scope=='purchase:create')))
        if change=='tool_status':db.get(Tool,row.tool_id).status='disabled'
        if change=='tool_version':db.get(Tool,row.tool_id).version='2.0'
        if change.startswith('reviewer_') or change=='self_review':
            approved=db.scalar(select(Approval).where(Approval.action_id==row.id))
            reviewer=db.get(User,approved.approver_id)
            if change=='reviewer_inactive':reviewer.active=0
            if change=='reviewer_permission':reviewer.role='auditor'
            if change=='reviewer_membership':db.delete(db.get(EnvironmentAssignment,(reviewer.id,row.org_id,row.env)))
            if change=='reviewer_missing':approved.approver_id='missing-synthetic-reviewer'
            if change=='self_review':approved.approver_id=row.requester_id
    assert run_once(ctx['db'],settings,connector)
    assert counts(store)==(0,0) and calls==[]
    with ctx['db']() as db:
        row=db.get(Action,action['id'])
        assert row.status=='blocked' and row.reason=='DISPATCH_AUTHORIZATION_CHANGED'
        assert row.attempts==1 and row.verification=={}
        events=list(db.scalars(select(Audit.event).where(Audit.action_id==action['id'])))
        assert events.count('execution.blocked')==1 and 'execution.started' not in events


def test_flagship_connection_loss_never_automatically_retries_or_fabricates_success(ctx,reference,monkeypatch):
    store,gateway,_=reference;settings,connector,calls=binding(ctx,gateway,monkeypatch,mode='connect_loss')
    client=ctx['client'];owner=login(client,'owner@nexus.local')
    action=client.post('/v1/console/actions',headers={**owner,'Idempotency-Key':'flagship-connection-0001'},json=request_body(ctx)).json()
    with TestClient(ctx['app']) as reviewer:
        headers=login(reviewer,'reviewer@nexus.local');assert decision(reviewer,headers,reviewer.get('/v1/approvals').json()[0]).status_code==200
    assert run_once(ctx['db'],settings,connector)
    for _ in range(3):assert not run_once(ctx['db'],settings,connector)
    assert counts(store)==(0,0) and len(calls)==1
    with ctx['db']() as db:assert db.get(Action,action['id']).status=='outcome_unknown'
    assert client.post('/v1/actions/'+action['id']+'/reconcile',headers=owner).status_code==503
    with ctx['db']() as db:assert db.get(Action,action['id']).status=='outcome_unknown'


def test_committed_purchase_with_ambiguous_json_waits_for_unambiguous_receipt(ctx,reference,monkeypatch):
    store,gateway,_=reference;settings,connector,calls=binding(ctx,gateway,monkeypatch,mode='normal')
    transport=connector.transport;ambiguous=True
    def send(request):
        response=transport.handle_request(request)
        raw=response.read()
        if ambiguous:raw=b'{"organization_id":"other",'+raw[1:]
        return httpx.Response(response.status_code,headers={'Content-Type':'application/json'},content=raw)
    connector.transport=httpx.MockTransport(send)
    client=ctx['client'];owner=login(client,'owner@nexus.local')
    action=client.post('/v1/console/actions',headers={**owner,'Idempotency-Key':'flagship-ambiguous-json-0001'},json=request_body(ctx)).json()
    with TestClient(ctx['app']) as reviewer:
        headers=login(reviewer,'reviewer@nexus.local')
        assert decision(reviewer,headers,reviewer.get('/v1/approvals').json()[0]).status_code==200
    assert run_once(ctx['db'],settings,connector)
    with ctx['db']() as db:assert db.get(Action,action['id']).status=='outcome_unknown'
    assert counts(store)==(1,1) and [m for m,_ in calls]==['POST']
    for _ in range(3):assert not run_once(ctx['db'],settings,connector)
    assert client.post('/v1/actions/'+action['id']+'/reconcile',headers=owner).status_code==503
    with ctx['db']() as db:assert db.get(Action,action['id']).status=='outcome_unknown'
    ambiguous=False
    recovered=client.post('/v1/actions/'+action['id']+'/reconcile',headers=owner)
    assert recovered.status_code==200 and recovered.json()['status']=='verified'
    assert counts(store)==(1,1) and [m for m,_ in calls]==['POST','GET','GET']
    with ctx['db']() as db:
        row=db.get(Action,action['id']);assert row.attempts==1
        events=list(db.scalars(select(Audit.event).where(Audit.action_id==row.id)))
        assert events.count('execution.outcome_unknown')==events.count('execution.reconciled')==1
        assert 'execution.verified' not in events
