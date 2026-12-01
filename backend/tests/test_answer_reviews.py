"""Human review of disposable saved answers; no inference provider is invoked."""
import pytest
from sqlalchemy import select, func
from conftest import auth
from test_inference_retention import call
from test_documents import upload
from nexus.db import InferenceCall, WorkbenchRun, Audit, KnowledgeDocument, DocumentChunk
from nexus.answer_reviews import KIND

BASE = '/v1/inference-answer-reviews'
LABELS = {'correctness':'uncertain','grounding':'uncertain','expected_behavior':'answer',
    'observed_behavior':'answer','language':'Bilingual','language_quality':'acceptable'}


def preview(ctx,id,role='approver'):
    h,_ = auth(ctx,role)
    return h,ctx['client'].post(BASE+'/source',headers=h,json={'call_id':id})


def save(ctx,h,source,key='answer-review-key-0001',**updates):
    return ctx['client'].post(BASE,headers={**h,'Idempotency-Key':key},json={
        'call_id':source['call_id'],'expected_source_digest':source['source_digest'],
        'labels':LABELS,'reviewed':True,**updates})


def test_independent_saved_answer_review_is_read_only_until_confirmed_and_idempotent(ctx):
    id = call(ctx,marker='PRIVATE-ANSWER دليل')
    h,previewed = preview(ctx,id)
    assert previewed.status_code == 200,previewed.text
    source = previewed.json()
    assert source['independent_account'] and source['answer']=='PRIVATE-ANSWER دليل'
    with ctx['db']() as db:assert db.scalar(select(func.count()).select_from(WorkbenchRun)) == 0
    recorded = save(ctx,h,source)
    assert recorded.status_code == 201,recorded.text
    review = recorded.json()
    assert review['status']=='recorded' and review['source_current'] and review['labels']==LABELS
    assert save(ctx,h,source).json()['id'] == review['id']
    assert save(ctx,h,source,labels={**LABELS,'correctness':'correct'}).status_code == 409
    recovered = ctx['client'].post(BASE+'/recover',headers=h,json={'key':'answer-review-key-0001'})
    assert recovered.json()['id']==review['id']
    assert ctx['client'].get(BASE).json()['items'][0]['id']==review['id']
    assert save(ctx,h,source,key='answer-review-key-0002',labels={**LABELS,'correctness':'incorrect'}).status_code==201
    with ctx['db']() as db:
        records = db.scalars(select(WorkbenchRun).where(WorkbenchRun.kind==KIND)).all()
        assert len(records)==2 and all('PRIVATE-ANSWER' not in str(r.result) for r in records)
        events = db.scalars(select(Audit).where(Audit.event=='inference.answer_reviewed')).all()
        assert len(events)==2 and 'PRIVATE-ANSWER' not in str([e.detail for e in events])
    auth(ctx)
    assert not any(r['id']==review['id'] for r in ctx['client'].get('/v1/workbench').json()['runs'])
    assert ctx['client'].get(BASE).json()['items']==[]  # Reviewer-private history, including for owners.
    assert ctx['connector'].count()==0


def test_author_role_csrf_and_tenant_boundaries(ctx):
    id = call(ctx)
    h,own = preview(ctx,id,'owner')
    assert not own.json()['independent_account']
    assert save(ctx,h,own.json()).status_code==403
    assert ctx['client'].post(BASE+'/source',json={'call_id':id}).status_code==403
    _,auditor = preview(ctx,id,'auditor')
    assert auditor.status_code==403
    foreign,_ = auth(ctx,org='other')
    assert ctx['client'].post(BASE+'/source',headers=foreign,json={'call_id':id}).status_code==404


@pytest.mark.parametrize('mutation',['answer','citations','model','retention','pending','environment'])
def test_review_rechecks_source_at_record_time(ctx,mutation):
    id = call(ctx)
    h,response = preview(ctx,id)
    source = response.json()
    with ctx['db'].begin() as db:
        row = db.get(InferenceCall,id)
        if mutation=='answer':row.result={**row.result,'answer':'changed answer'}
        if mutation=='citations':row.result={**row.result,'citations':[]}
        if mutation=='model':row.asset_version+=1
        if mutation=='retention':row.result={**row.result,'answer_retention':{'removed':True}}
        if mutation=='pending':row.status='pending'
        if mutation=='environment':row.env='development'
    result = save(ctx,h,source)
    assert result.status_code==409,result.text
    with ctx['db']() as db:assert db.scalar(select(func.count()).select_from(WorkbenchRun))==0


def test_retention_or_lost_source_does_not_leave_labels_current(ctx):
    id=call(ctx)
    h,response=preview(ctx,id)
    source=response.json()
    review=save(ctx,h,source).json()
    with ctx['db'].begin() as db:
        row=db.get(InferenceCall,id);row.result={**row.result,'answer_retention':{'removed':True}}
    history=ctx['client'].get(BASE).json()['items'][0]
    assert history['id']==review['id'] and not history['source_current'] and not history['source_available']
    assert history['labels'] is None and 'PRIVATE-ANSWER' not in str(history)
    assert save(ctx,h,source).json()['id']==review['id']
    assert not ctx['client'].post(BASE+'/recover',headers=h,json={'key':'answer-review-key-0001'}).json()['source_current']


def test_document_acl_revocation_withholds_source_and_review_labels(ctx):
    doc=upload(ctx,text='PRIVATE-DOCUMENT دليل',allowed_roles=['approver'])
    id=call(ctx,marker='PRIVATE-DOCUMENT answer')
    with ctx['db'].begin() as db:
        chunk=db.scalar(select(DocumentChunk).where(DocumentChunk.document_id==doc['id']))
        citation={'source_kind':'document_library','document_id':doc['id'],'document_version':doc['version'],
            'chunk':chunk.position+1,'text':chunk.text,'excerpt':chunk.text,'sha256':chunk.content_hash}
        db.get(InferenceCall,id).result={'answer':'PRIVATE-DOCUMENT answer','evidence_source':'document_library','citations':[citation]}
    h,response=preview(ctx,id)
    assert response.status_code==200,response.text
    source=response.json()
    assert save(ctx,h,source).status_code==201
    with ctx['db'].begin() as db:db.get(KnowledgeDocument,doc['id']).allowed_roles=[]
    assert ctx['client'].post(BASE+'/source',headers=h,json={'call_id':id}).status_code==404
    item=ctx['client'].get(BASE).json()['items'][0]
    assert item['labels'] is None and not item['source_current'] and 'PRIVATE-DOCUMENT' not in str(item)
    assert save(ctx,h,source,key='answer-review-key-0002').status_code==409


@pytest.mark.parametrize('field,value',[
    ('correctness','certified'),('grounding','trusted'),('language','French'),
    ('language_quality',True),('expected_behavior','automatic'),('observed_behavior','success'),
])
def test_review_labels_use_explicit_bounded_values(ctx,field,value):
    id=call(ctx)
    h,response=preview(ctx,id)
    labels={**LABELS,field:value}
    assert save(ctx,h,response.json(),labels=labels).status_code==422


def test_review_requires_confirmation_and_valid_intent_key(ctx):
    id=call(ctx)
    h,response=preview(ctx,id)
    assert save(ctx,h,response.json(),reviewed=False).status_code==422
    assert save(ctx,h,response.json(),key='short').status_code==422


def test_changed_answer_marks_recorded_assessment_stale_without_rewriting_labels(ctx):
    id=call(ctx)
    h,response=preview(ctx,id)
    assert save(ctx,h,response.json()).status_code==201
    with ctx['db'].begin() as db:
        row=db.get(InferenceCall,id);row.result={**row.result,'answer':'New saved answer'}
    item=ctx['client'].get(BASE).json()['items'][0]
    assert item['source_available'] and not item['source_current'] and item['labels']==LABELS


def test_capacity_does_not_block_recovery_of_existing_assessment(ctx):
    id=call(ctx)
    h,response=preview(ctx,id)
    source=response.json()
    first=save(ctx,h,source).json()
    with ctx['db'].begin() as db:
        db.add_all([WorkbenchRun(org_id='northstar',env='staging',author_id='other-test-author',kind=KIND,
            status='recorded',duration_ms=0,result={}) for _ in range(999)])
    assert save(ctx,h,source).json()['id']==first['id']
    assert save(ctx,h,source,key='answer-review-key-0002').status_code==429


def test_cancel_unrecorded_intent_fences_late_submission_and_is_recoverable(ctx):
    id=call(ctx)
    h,response=preview(ctx,id)
    cancelled=ctx['client'].post(BASE+'/cancel-intent',headers=h,json={'key':'answer-review-key-0001'})
    assert cancelled.status_code==200 and cancelled.json()['status']=='cancelled'
    assert save(ctx,h,response.json()).json()['error']['code']=='ANSWER_REVIEW_INTENT_CANCELLED'
    assert ctx['client'].post(BASE+'/recover',headers=h,json={'key':'answer-review-key-0001'}).json()['id']==cancelled.json()['id']
    assert ctx['client'].get(BASE).json()['items']==[]


def test_cancelling_an_already_recorded_intent_recovers_without_deleting_review(ctx):
    id=call(ctx)
    h,response=preview(ctx,id)
    recorded=save(ctx,h,response.json()).json()
    resolved=ctx['client'].post(BASE+'/cancel-intent',headers=h,json={'key':'answer-review-key-0001'})
    assert resolved.json()['id']==recorded['id'] and resolved.json()['status']=='recorded'
    assert len(ctx['client'].get(BASE).json()['items'])==1


def test_completion_state_change_invalidates_saved_review(ctx):
    id = call(ctx)
    with ctx['db'].begin() as db:
        row = db.get(InferenceCall,id)
        row.result = {**row.result, 'response_state':'answer'}
    h, response = preview(ctx,id)
    source = response.json()
    assert save(ctx,h,source).status_code == 201
    with ctx['db'].begin() as db:
        row = db.get(InferenceCall,id)
        row.result = {**row.result, 'response_state':'truncated'}
    history = ctx['client'].get(BASE).json()['items'][0]
    assert history['source_available'] and not history['source_current']
    assert save(ctx,h,source,key='answer-review-key-0002').status_code == 409
