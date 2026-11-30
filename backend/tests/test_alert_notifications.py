"""Disposable alert deliveries through HTTP mocks only; never a real receiver."""
import hashlib
import hmac
import json
from types import SimpleNamespace
import time as real_time
from concurrent.futures import ThreadPoolExecutor
import httpx
import pytest
from sqlalchemy import select, func
from conftest import auth
from test_operational_alerts import save as alert_save, sample as alert_sample, call, rule, operating_roles
from nexus import alert_notifications as notices
from nexus import alert_webhook as webhook
from nexus import operational_alerts as alerts
from nexus.db import WorkbenchRun, User

BASE='/v1/alert-notifications'
NOTE='Reviewed synthetic webhook delivery.'
KEY='synthetic-webhook-signing-input-only-'+'x'*32


def receiver(ctx, monkeypatch, handler=None):
    s=ctx['settings'];s.alert_webhook_enabled=1;s.alert_webhook_url='https://alerts.synthetic.invalid/nexus'
    s.alert_webhook_host='alerts.synthetic.invalid';s.alert_webhook_workspace='northstar';s.alert_webhook_environment='staging'
    monkeypatch.setenv('NEXUS_ALERT_WEBHOOK_KEY',KEY)
    sent=[]
    def respond(request):
        sent.append(request)
        if handler:return handler(request)
        body=json.loads(request.content)
        return httpx.Response(202,json={**{key:body[key] for key in ('notification_id','workspace_id','environment')},'status':'accepted'})
    ctx['app'].state.alert_notification_transport=httpx.MockTransport(respond)
    return sent


def configure(ctx,version=0,enabled=True,key='notice-policy-intent-0001',role='owner'):
    headers,_=auth(ctx,role);headers['Idempotency-Key']=key
    profile=ctx['client'].get(BASE).json()['receiver']
    return ctx['client'].put(BASE+'/policy',headers=headers,json={'expected_version':version,'enabled':enabled,
        'expected_destination_binding':profile['destination_binding'] if enabled else '', 'note':NOTE})


def firing(ctx):
    assert alert_save(ctx).status_code==201
    call(ctx,'unknown',0)
    result=alert_sample(ctx);assert result.status_code==201,result.text
    return result.json()


def send(ctx,sample,version=1,key='notice-send-intent-0001',role='owner'):
    headers,_=auth(ctx,role);headers['Idempotency-Key']=key
    return ctx['client'].post(BASE+'/send',headers=headers,json={'expected_version':version,'sample_id':sample['id'],'note':NOTE})


def test_disabled_by_default_and_reads_do_not_contact_receiver(ctx):
    auth(ctx);data=ctx['client'].get(BASE).json()
    assert data['policy']['version']==0 and not data['policy']['enabled'] and not data['receiver']['available']
    assert configure(ctx).status_code==409
    assert configure(ctx,enabled=False).status_code==201
    assert ctx['client'].get(BASE+'/history').json()['items']==[]


def test_signed_scoped_payload_acknowledgement_and_no_duplicate_delivery(ctx,monkeypatch):
    sent=receiver(ctx,monkeypatch);sample=firing(ctx)
    assert configure(ctx).status_code==201
    response=send(ctx,sample)
    assert response.status_code==201 and response.json()['status']=='accepted',response.text
    result=response.json();request=sent[0];payload=json.loads(request.content)
    signature=hmac.new(KEY.encode(),request.headers['X-Nexus-Timestamp'].encode()+b'.'+request.content,hashlib.sha256).hexdigest()
    assert request.headers['X-Nexus-Signature']=='sha256='+signature
    assert request.headers['Idempotency-Key']==result['id']
    assert request.url==httpx.URL('https://alerts.synthetic.invalid/nexus')
    assert payload['workspace_id']=='northstar' and payload['environment']=='staging'
    assert payload['rules']==[{'metric':'unknown_inference_count','value':1,'threshold':1,'severity':'critical'}]
    assert set(payload)=={'contract','notification_id','workspace_id','environment','sampled_at','alert_policy_version','status','rules'}
    assert NOTE not in str(payload) and KEY not in response.text and 'DO NOT EXPORT' not in response.text
    assert send(ctx,sample).json()['id']==result['id'] and len(sent)==1
    assert send(ctx,sample,key='notice-send-different-key').json()['error']['code']=='NOTIFICATION_SAMPLE_ALREADY_SENT'
    assert len(sent)==1
    headers,_=auth(ctx)
    assert ctx['client'].post(BASE+'/notification/recover',headers=headers,json={'key':'notice-send-intent-0001'}).json()['id']==result['id']
    assert len(sent)==1
    assert result['id'] not in str(ctx['client'].get('/v1/workbench').json()['runs'])


@pytest.mark.parametrize('mode',['timeout','redirect','scope','malformed','oversize','compressed','late'])
def test_uncertain_receiver_outcomes_are_durable_and_never_retried(ctx,monkeypatch,mode):
    def handler(request):
        payload=json.loads(request.content)
        if mode=='timeout':raise httpx.ReadTimeout('PRIVATE-RECEIVER-ERROR',request=request)
        if mode=='redirect':return httpx.Response(302,headers={'location':'https://other.invalid'})
        if mode=='scope':return httpx.Response(200,json={'notification_id':payload['notification_id'],'workspace_id':'other','environment':'staging','status':'accepted'})
        if mode=='malformed':return httpx.Response(200,content=b'PRIVATE-RECEIVER-ERROR',headers={'content-type':'application/json'})
        if mode=='oversize':return httpx.Response(200,content=b'x'*16385,headers={'content-type':'application/json'})
        if mode=='compressed':return httpx.Response(200,content=b'',headers={'content-type':'application/json','content-encoding':'br'})
        if mode=='late':monkeypatch.setattr(webhook.time,'monotonic',lambda:100)
        return httpx.Response(202,json={**{key:payload[key] for key in ('notification_id','workspace_id','environment')},'status':'accepted'})
    sent=receiver(ctx,monkeypatch,handler);sample=firing(ctx);configure(ctx)
    if mode=='late':monkeypatch.setattr(webhook,'time',SimpleNamespace(time=real_time.time,monotonic=lambda:0))
    result=send(ctx,sample)
    assert result.status_code==201 and result.json()['status']=='unknown',result.text
    assert 'PRIVATE-RECEIVER-ERROR' not in result.text and KEY not in result.text
    assert send(ctx,sample).json()['id']==result.json()['id'] and len(sent)==1
    assert send(ctx,sample,key='notice-send-again-0002').status_code==409 and len(sent)==1


def test_unavailable_secret_admits_nothing_and_does_not_send(ctx,monkeypatch):
    sent=receiver(ctx,monkeypatch);sample=firing(ctx);configure(ctx)
    monkeypatch.delenv('NEXUS_ALERT_WEBHOOK_KEY')
    response=send(ctx,sample)
    assert response.status_code==503 and response.json()['error']['code']=='NOTIFICATION_SIGNING_UNAVAILABLE' and not sent
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(WorkbenchRun).where(WorkbenchRun.kind==notices.NOTICE))==0


def test_destination_binding_and_owner_revocation_are_rechecked(ctx,monkeypatch):
    sent=receiver(ctx,monkeypatch);sample=firing(ctx);configure(ctx)
    ctx['settings'].alert_webhook_url='https://alerts.synthetic.invalid/changed'
    assert send(ctx,sample).json()['error']['code']=='NOTIFICATION_DESTINATION_CHANGED' and not sent
    ctx['settings'].alert_webhook_url='https://alerts.synthetic.invalid/nexus'
    _,owner=auth(ctx)
    with ctx['db'].begin() as db:db.get(User,owner).role='auditor'
    assert send(ctx,sample,role='engineer').status_code==403 and not sent


def test_saved_sample_must_be_firing_fresh_current_and_same_scope(ctx,monkeypatch):
    sent=receiver(ctx,monkeypatch);sample=firing(ctx);configure(ctx)
    with ctx['db'].begin() as db:
        row=db.get(WorkbenchRun,sample['id']);row.result={**row.result,'sampled_at':alerts.now()-901}
    assert send(ctx,sample).json()['error']['code']=='NOTIFICATION_SAMPLE_STALE' and not sent
    assert alert_save(ctx,[rule(threshold=2)],1,'alert-policy-intent-0002').status_code==201
    assert send(ctx,sample).status_code==409 and not sent
    headers,_=auth(ctx,org='other');headers['Idempotency-Key']='notice-foreign-send-0001'
    assert ctx['client'].post(BASE+'/send',headers=headers,json={'expected_version':1,'sample_id':sample['id'],'note':NOTE}).status_code==409
    assert ctx['client'].get(BASE+'/history').json()['items']==[]


@pytest.mark.parametrize('role',['engineer','security','approver','auditor'])
def test_owner_alone_enables_delivery(ctx,monkeypatch,role):
    receiver(ctx,monkeypatch)
    assert configure(ctx,role=role).status_code==403


@pytest.mark.parametrize('role',['engineer','security'])
def test_authorized_operators_can_send_owner_enabled_samples(ctx,monkeypatch,role):
    sent=receiver(ctx,monkeypatch);sample=firing(ctx);configure(ctx)
    assert send(ctx,sample,role=role).json()['status']=='accepted' and len(sent)==1


def test_policy_receipt_recovery_never_reactivates_and_send_replay_does_not_require_active_channel(ctx,monkeypatch):
    sent=receiver(ctx,monkeypatch);sample=firing(ctx);first=configure(ctx).json();notice=send(ctx,sample).json()
    assert configure(ctx,version=1,enabled=False,key='notice-policy-intent-0002').status_code==201
    assert send(ctx,sample).json()['id']==notice['id'] and len(sent)==1
    headers,_=auth(ctx)
    old=ctx['client'].post(BASE+'/policy/recover',headers=headers,json={'key':'notice-policy-intent-0001'}).json()
    assert old['id']==first['id'] and old['status']=='superseded'
    assert ctx['client'].get(BASE).json()['policy']['enabled'] is False
    headers,_=auth(ctx,'security')
    assert ctx['client'].post(BASE+'/notification/recover',headers=headers,json={'key':'notice-send-intent-0001'}).status_code==404


def test_persisted_pending_after_interrupted_settlement_never_resends(ctx,monkeypatch):
    sent=receiver(ctx,monkeypatch);sample=firing(ctx);configure(ctx)
    first=send(ctx,sample).json()
    assert first['status']=='accepted' and len(sent)==1
    # Simulate the durable state left if the process stopped before settlement.
    with ctx['db'].begin() as db:
        row=db.get(WorkbenchRun,first['id']);row.status='pending'
        row.result={key:value for key,value in row.result.items() if key!='settled_at'}
    replay=send(ctx,sample)
    assert replay.status_code==201 and replay.json()['status']=='pending'
    assert send(ctx,sample,key='notice-new-key-after-crash').status_code==409 and len(sent)==1


def test_concurrent_distinct_intents_for_same_sample_send_only_once(ctx,monkeypatch):
    sent=receiver(ctx,monkeypatch);sample=firing(ctx);configure(ctx)
    # Reuse one authenticated session; avoid racing the test client's cookie jar.
    headers,_=auth(ctx)
    body={'expected_version':1,'sample_id':sample['id'],'note':NOTE}
    def invoke(index):
        return ctx['client'].post(BASE+'/send',headers={**headers,'Idempotency-Key':'notice-concurrent-key-'+str(index)},json=body).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(invoke,range(2)))
    assert sorted(results)==[201,409] and len(sent)==1


@pytest.mark.parametrize('field,value',[
    ('alert_webhook_url','http://alerts.synthetic.invalid/nexus'),
    ('alert_webhook_url','https://user:password@alerts.synthetic.invalid/nexus'),
    ('alert_webhook_url','https://alerts.synthetic.invalid/nexus?q=private'),
    ('alert_webhook_url','https://alerts.synthetic.invalid/%2fsecret'),
    ('alert_webhook_url','https://other.invalid/nexus'),
    ('alert_webhook_environment','../other'),
    ('alert_webhook_secret_env','NEXUS_ALERT_WEBHOOK_KEY_FILE'),
])
def test_receiver_settings_reject_unreviewed_destinations(ctx,monkeypatch,field,value):
    receiver(ctx,monkeypatch);setattr(ctx['settings'],field,value)
    with pytest.raises(RuntimeError):webhook.validate_webhook(ctx['settings'])


def test_admission_is_committed_before_transport_and_uses_pinned_destination(ctx,monkeypatch):
    original=notices.signing_key
    def key_with_config_change(settings):
        ctx['settings'].alert_webhook_url='https://alerts.synthetic.invalid/changed'
        return original(settings)
    def handler(request):
        with ctx['db']() as db:
            row=db.scalar(select(WorkbenchRun).where(WorkbenchRun.kind==notices.NOTICE))
            assert row.status=='pending'
        assert request.url.path=='/nexus'
        payload=json.loads(request.content)
        return httpx.Response(202,json={**{key:payload[key] for key in ('notification_id','workspace_id','environment')},'status':'accepted'})
    sent=receiver(ctx,monkeypatch,handler);sample=firing(ctx);configure(ctx)
    monkeypatch.setattr(notices,'signing_key',key_with_config_change)
    assert send(ctx,sample).json()['status']=='accepted' and len(sent)==1


def test_csrf_send_permission_and_revoked_environment_prevent_transport(ctx,monkeypatch):
    from test_runtime_context import revoke
    sent=receiver(ctx,monkeypatch);sample=firing(ctx);configure(ctx)
    for role in ('auditor','approver'):
        assert send(ctx,sample,role=role).status_code==403
    headers,owner=auth(ctx)
    body={'expected_version':1,'sample_id':sample['id'],'note':NOTE}
    assert ctx['client'].post(BASE+'/send',json=body,headers={'Idempotency-Key':'notice-no-csrf-key-001'}).status_code==403
    revoke(ctx,owner)
    assert ctx['client'].post(BASE+'/send',json=body,headers={**headers,'Idempotency-Key':'notice-revoked-key-001'}).status_code==403
    assert not sent


def test_full_notification_history_blocks_new_send_but_not_policy_disable(ctx,monkeypatch):
    sent=receiver(ctx,monkeypatch);sample=firing(ctx);configure(ctx)
    with ctx['db'].begin() as db:
        for _ in range(200):
            db.add(WorkbenchRun(org_id='northstar',env='staging',author_id='synthetic',kind=notices.NOTICE,status='unknown',duration_ms=0,result={}))
    assert send(ctx,sample).status_code==429 and not sent
    assert configure(ctx,version=1,enabled=False,key='notice-full-history-disable').status_code==201


def test_equivalent_host_case_and_default_port_keep_destination_binding(ctx,monkeypatch):
    receiver(ctx,monkeypatch)
    first=webhook.profile(ctx['settings'],'northstar','staging')['destination_binding']
    assert webhook.profile(ctx['settings'],'northstar','staging')['configured_host']=='alerts.synthetic.invalid'
    assert webhook.profile(ctx['settings'],'other','staging')['configured_host']==''
    assert not webhook.profile(ctx['settings'],'northstar','development')['available']
    ctx['settings'].alert_webhook_url='https://ALERTS.SYNTHETIC.INVALID:443/nexus'
    assert webhook.profile(ctx['settings'],'northstar','staging')['destination_binding']==first
    ctx['settings'].alert_webhook_url='\nhttps://alerts.synthetic.invalid/nexus'
    with pytest.raises(RuntimeError):webhook.validate_webhook(ctx['settings'])


def test_dripping_response_checks_elapsed_time_before_buffer_aggregation(ctx,monkeypatch):
    clock=[0];emitted=[]
    class Drip(httpx.SyncByteStream):
        def __iter__(self):
            for _ in range(10):
                clock[0]+=3;emitted.append(clock[0]);yield b' '
    def handler(request):
        return httpx.Response(202,headers={'content-type':'application/json'},stream=Drip())
    sent=receiver(ctx,monkeypatch,handler);sample=firing(ctx);configure(ctx)
    monkeypatch.setattr(webhook,'time',SimpleNamespace(time=real_time.time,monotonic=lambda:clock[0]))
    assert send(ctx,sample).json()['status']=='unknown' and len(sent)==1
    assert emitted==[3,6]
