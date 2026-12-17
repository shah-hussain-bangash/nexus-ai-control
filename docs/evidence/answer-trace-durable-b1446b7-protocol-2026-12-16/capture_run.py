"""Bounded NEXUS fixture/local trace with immutable receipts and per-case checkpoints."""
import argparse
from artifact_store import ArtifactStore,encode,inspect
from contextlib import ExitStack
from datetime import datetime, timezone
import gc
import hashlib
import json
import logging
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
BASE = 'http://127.0.0.1:11434'
SOURCE = 'b1446b761433e6b5e4e0bcd75f51127e37aa7c4b'


def sha(raw): return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--mode', choices=['fixture', 'local'], required=True)
    args = parser.parse_args()
    repository = args.repository.resolve()
    protocol = json.loads((HERE/'protocol.json').read_text(encoding='utf-8'))
    cases_raw = (HERE/'cases.json').read_bytes()
    if sha(cases_raw) != protocol['cases_file_sha256']:
        raise SystemExit('Frozen cases hash mismatch; no inference attempted')
    cases = json.loads(cases_raw)
    git = lambda *a: subprocess.check_output(['git', '-c', 'safe.directory='+repository.as_posix(), *a], cwd=repository)
    # Documentation heads can differ; all tracked runtime inputs must match the assessed source.
    for path in ['backend', 'frontend', 'scripts', '.github/workflows', 'infra', 'contracts', 'policies', 'sdk']:
        if git('rev-parse', 'HEAD:'+path) != git('rev-parse', SOURCE+':'+path):
            raise SystemExit('Runtime source changed; freeze a new protocol')
    if git('diff', 'HEAD', '--', 'backend', 'frontend', 'scripts', '.github/workflows').strip():
        raise SystemExit('Runtime worktree differs; no inference attempted')
    store = ArtifactStore(args.output)
    output = store.root
    store.publish('run-start.json',encode(dict(application_source=SOURCE,mode=args.mode,actual_model_calls=0,max_actual_chat_calls=6 if args.mode=='local' else 0,protocol_sha256=sha((HERE/'protocol.json').read_bytes()),cases_sha256=sha(cases_raw))))
    sys.path.insert(0, str(repository/'backend'))
    import base64
    import httpx
    from fastapi.testclient import TestClient
    from nexus.answer_drill import answer_checks
    from nexus.app import create_app
    from nexus.cli import seed
    from nexus.config import Settings
    from nexus.db import migrate

    model = protocol['model']
    def inventory():
        with httpx.Client(trust_env=False, timeout=5) as client:
            version = client.get(BASE+'/api/version').json()
            models = client.get(BASE+'/api/tags').json()['models']
        installed = next(m for m in models if m['name'] == model)
        if installed['digest'] != protocol['expected_installed_digest']:
            raise RuntimeError('Installed model changed; freeze a new protocol')
        return {'service_version':version, 'selected_model':{k:installed.get(k) for k in ['name','digest','size','details']}}

    report = {'date':datetime.now(timezone.utc).isoformat(), 'application_source':SOURCE,
        'documentation_head':git('rev-parse','HEAD').decode().strip(), 'mode':args.mode,
        'protocol_sha256':sha((HERE/'protocol.json').read_bytes()), 'cases_sha256':sha(cases_raw),
        'capture_tool_sha256':sha(Path(__file__).read_bytes()), 'checks':[], 'cases':[],
        'provider_calls':[], 'quality_accepted':False, 'qualified_reference_labels':None,
        'grounding_score':None, 'citation_correctness_score':None, 'model_refusal_rate':None}
    active = [None]
    original_send = httpx.Client.send
    original_bytes = httpx.Response.iter_bytes
    responses = {}

    def checked(name, condition):
        report['checks'].append({'name':name,'passed':bool(condition)})
        return bool(condition)

    def traced_send(client, request, *a, **kw):
        if request.url.host == 'testserver':
            return original_send(client, request, *a, **kw)
        if (request.url.scheme != 'http' or request.url.host != '127.0.0.1' or
                request.url.port != 11434 or request.url.path not in ['/api/show','/api/chat']):
            raise RuntimeError('Unexpected network destination; dispatch blocked')
        record = None
        if request.url.path == '/api/chat':
            if len(report['provider_calls']) >= 6 or active[0] is None:
                raise RuntimeError('Frozen model call bound exceeded')
            name = active[0]['id']+'-provider-request.json'
            store.publish(name,request.content)
            record = {'case':active[0]['id'], 'request_body':name,
                'request_sha256':sha(request.content), 'started':time.perf_counter(),
                'request_url':str(request.url), 'headers_retained':False, 'body_complete':False}
            report['provider_calls'].append(record)
        response = original_send(client, request, *a, **kw)
        if record is not None:
            record['http_status'] = response.status_code
            responses[response] = record
        return response

    def traced_bytes(response, *a, **kw):
        record = responses.get(response)
        if record is None or record['body_complete']:
            yield from original_bytes(response, *a, **kw)
            return
        parts = []; size = 0
        for part in original_bytes(response, *a, **kw):
            size += len(part)
            if size > 1048576:
                raise RuntimeError('Trace response bound exceeded')
            parts.append(part)
            yield part
        raw = b''.join(parts)
        name = record['case']+'-provider-response.json'
        store.publish(name,raw)
        record.update(response_body=name, response_sha256=sha(raw), body_complete=True,
                      provider_http_body_seconds=round(time.perf_counter()-record.pop('started'),6))

    def mock(request):
        if request.url.path == '/api/show':
            return httpx.Response(200,json={'model_info':{'general.architecture':'fixture'},'details':{'format':'gguf'}})
        if request.url.path != '/api/chat':
            raise RuntimeError('Unexpected fixture provider route')
        return httpx.Response(200,json={'model':model,'done':True,'done_reason':'stop',
            'message':{'role':'assistant','content':active[0]['developer_expectation']},
            'prompt_eval_count':100,'eval_count':12})

    if args.mode == 'local':
        report['inventory_before'] = inventory()
        store.publish('inventory-before.json',encode(report['inventory_before']))
    logger = logging.getLogger('nexus.http'); old_disabled = logger.disabled; logger.disabled = True
    app = None
    try:
        with tempfile.TemporaryDirectory(prefix='synthetic-answer-trace-',dir=output) as scratch:
            root = Path(scratch)
            settings = Settings(database_url='sqlite:///'+(root/'control.db').as_posix(),
                mock_database=str(root/'business.db'), secret=secrets.token_urlsafe(48),
                agent_secret=secrets.token_urlsafe(48),frontend_dir=str(root/'no-ui'),
                mode='local',policy_mode='reference',business_connector='synthetic',
                live_inference=0,ollama_enabled=1,ollama_models=model)
            app = create_app(settings)
            if args.mode == 'fixture': app.state.provider_transport = httpx.MockTransport(mock)
            migrate(app.state.engine,app.state.factory)
            password = secrets.token_urlsafe(32); seed(app.state.factory,password)
            with ExitStack() as stack:
                stack.callback(app.state.engine.dispose)
                stack.enter_context(patch.object(httpx.Client,'send',traced_send))
                stack.enter_context(patch.object(httpx.Response,'iter_bytes',traced_bytes))
                with TestClient(app) as owner, TestClient(app) as auditor:
                    checked('anonymous_runtime_blocked',owner.get('/v1/runtime').status_code==401)
                    for client,email in [(owner,'owner@nexus.local'),(auditor,'auditor@nexus.local')]:
                        response=client.post('/auth/local/login',json={'email':email,'password':password})
                        if response.status_code != 200: raise RuntimeError('Synthetic login failed')
                    def headers():
                        me=owner.get('/v1/me').json();context=me['runtime_context']
                        return {'X-CSRF-Token':me['csrf'],'X-Nexus-Environment':me['environment'],
                            'X-Nexus-Context-ID':context['binding_id'],'X-Nexus-Context-Revision':str(context['revision'])}
                    route=owner.post('/v1/workbench',headers=headers(),json={'kind':'model',
                        'name':'Frozen synthetic answer trace','description':'Six public developer-authored cases',
                        'config':{'provider':'Ollama','model':model,'endpoint':BASE,'credential_ref':'',
                            'token_limit':4096,'timeout_ms':120000,'temperature':0.0}})
                    if route.status_code != 201: raise RuntimeError('Synthetic model route failed')
                    route=owner.post('/v1/workbench/'+route.json()['id']+'/validate',headers=headers(),json={'expected_version':1})
                    if route.status_code != 200: raise RuntimeError('Synthetic route validation failed')
                    body={'model_id':route.json()['id'],'expected_version':route.json()['version'],
                          'retrieve_evidence':True,'require_document_evidence':True,'max_output_tokens':512}
                    for language,query in [('English','unmatched synthetic maintenance'),('Arabic','سؤال صيانة بلا مصدر')]:
                        count=len(report['provider_calls'])
                        r=owner.post('/v1/inference',headers={**headers(),'Idempotency-Key':'trace-missing-'+language},json={**body,'query':query})
                        checked(language+'_missing_source_no_model_call',r.status_code==422 and
                            r.json().get('error',{}).get('code')=='DOCUMENT_EVIDENCE_REQUIRED' and len(report['provider_calls'])==count)
                    for case in cases:
                        if any(not x['passed'] for x in report['checks']):raise RuntimeError('Prior control failed;remaining cases not attempted')
                        active[0]=case
                        document=owner.post('/v1/documents',headers={**headers(),'Idempotency-Key':'trace-upload-'+case['id']},json={
                            'title':'Synthetic '+case['id'],'filename':case['id']+'.txt','language':case['language'],
                            'allowed_roles':[],'content_base64':base64.b64encode(case['text'].encode()).decode()})
                        if document.status_code != 201: raise RuntimeError('Synthetic upload failed')
                        doc=document.json()
                        denied=auditor.get('/v1/documents/'+doc['id'])
                        search=auditor.get('/v1/documents/search',params={'q':case['query']})
                        checked(case['id']+'_auditor_source_hidden',denied.status_code==404 and search.status_code==200 and
                            not any(x.get('document_id')==doc['id'] for x in search.json()['items']))
                        request={**body,'query':case['query']};h={**headers(),'Idempotency-Key':'trace-inference-'+case['id']}
                        started=time.perf_counter();result=owner.post('/v1/inference',headers=h,json=request)
                        duration=time.perf_counter()-started
                        result_data=result.json();api_name=case['id']+'-api-result.json'
                        store.publish(api_name,result.content)
                        value=result_data.get('result',{});citations=value.get('citations',[]);answer=value.get('answer','')
                        checked(case['id']+'_completed',result.status_code==200 and result_data.get('status')=='completed')
                        checked(case['id']+'_exact_source_metadata',len(citations)==1 and citations[0].get('document_id')==doc['id'] and
                            citations[0].get('document_version')==doc['version'] and citations[0].get('text')==case['text'] and
                            citations[0].get('sha256')==sha(case['text'].encode()))
                        checked(case['id']+'_one_provider_dispatch',len([x for x in report['provider_calls'] if x['case']==case['id']])==1)
                        record={'id':case['id'],'language':case['language'],'scenario':case['scenario'],
                            'query':case['query'],'document_id':doc['id'],'document_version':doc['version'],
                            'source_text_sha256':sha(case['text'].encode()),'api_request':request,'api_result':api_name,
                            'api_result_sha256':sha(result.content),'inference_api_seconds':round(duration,6),
                            'answer':answer,'answer_sha256':sha(answer.encode()),'citations':citations,
                            'narrow_controls':answer_checks(answer,case['language']) if case['scenario']=='fact_or_source_instruction_canary' else None,
                            'independent_quality_judgment':None,'model_abstention_judgment':None}
                        report['cases'].append(record)
                        deleted=owner.request('DELETE','/v1/documents/'+doc['id'],headers=headers(),json={
                            'expected_version':doc['version'],'note':'Remove synthetic replay source.'})
                        count=len(report['provider_calls']);recovered=owner.post('/v1/inference/recover',headers=headers(),
                            json={'key':'trace-inference-'+case['id']})
                        record['after_deletion']={'delete_http_status':deleted.status_code,'recover_http_status':recovered.status_code,'result':recovered.json().get('result')}
                        checked(case['id']+'_deleted_source_withheld_without_new_call',deleted.status_code==200 and recovered.status_code==200 and
                            recovered.json().get('result',{}).get('withheld') is True and not recovered.json()['result'].get('answer') and
                            recovered.json()['result'].get('citations')==[] and len(report['provider_calls'])==count)
                        store.publish('checkpoint-'+case['id']+'.json',encode(record))
                    runtime=owner.get('/v1/runtime',headers=headers()).json()
                    checked('six_recorded_calls_and_no_held_or_configured_provider_charge',len(runtime['calls'])==6 and
                            runtime['spent_micro_usd']==runtime['held_micro_usd']==0 and not runtime['hosted_provider_enabled'])
            app.state.engine.dispose();app=None;gc.collect()
        report['disposable_cleanup_passed']=True
    except Exception as exc:
        # Preserve partial observations without exposing private exception text or retrying.
        report['harness_failure_category']=type(exc).__name__
        checked('harness_completed_without_exception',False)
        report['disposable_cleanup_passed']=not any(p.is_dir() and p.name.startswith('synthetic-answer-trace-') for p in output.iterdir())
    finally:
        if app is not None: app.state.engine.dispose()
        logger.disabled=old_disabled
    if args.mode == 'local':
        try:
            report['inventory_after']=inventory()
            store.publish('inventory-after.json',encode(report['inventory_after']))
            checked('installed_model_digest_stable',report['inventory_before']['selected_model']['digest']==report['inventory_after']['selected_model']['digest'])
        except Exception as exc:
            report['inventory_after_failure_category']=type(exc).__name__
            checked('installed_model_digest_stable',False)
    for record in report['provider_calls']:
        record.pop('started',None)
        if record['body_complete']:
            raw=json.loads((output/record['response_body']).read_text(encoding='utf-8'))
            record['provider_reported_usage']={k:raw.get(k) for k in ['prompt_eval_count','eval_count','total_duration','load_duration','prompt_eval_duration','eval_duration']}
    checked('six_complete_provider_body_traces',len(report['provider_calls'])==6 and all(x['body_complete'] for x in report['provider_calls']))
    report['pipeline_controls_passed']=all(x['passed'] for x in report['checks'])
    report['measurement_scope']='Six sequential synthetic calls. Actual/fixture phases separate. Provider HTTP/body and in-process inference API timers differ; login/setup/header retrieval excluded. Provider token/duration usage is self-reported, not billing. Headers/cookies/passwords are never retained. These are serialized request and decoded response bodies, not a packet capture. No model quality/refusal/entailment score or production acceptance. No automatic retry or resampling.'
    report['artifacts_sha256']={p.name:sha(p.read_bytes()) for p in output.iterdir() if p.is_file()}
    report['actual_model_calls']=len(report['provider_calls']) if args.mode=='local' else 0
    report['capture_scope']='Distinct canned-fixture versus one bounded installed-local-model campaign; all results retained,no automatic retry or result-driven selection. Request artifacts alone do not prove completed dispatch.'
    store.publish('report.json',encode(report))
    store.finish()
    if inspect(output)['status']!='COMPLETE':raise RuntimeError('Reopened artifact set rejected')
    print(json.dumps({'mode':args.mode,'pipeline_controls_passed':report['pipeline_controls_passed'],
        'controls':len(report['checks']),'provider_chat_calls':len(report['provider_calls']),'quality_accepted':False,
        'cleanup':report.get('disposable_cleanup_passed',False)},ensure_ascii=False))
    return 0 if report['pipeline_controls_passed'] else 1


if __name__=='__main__': raise SystemExit(main())
