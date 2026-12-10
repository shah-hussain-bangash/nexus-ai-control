"""Measure the existing real-model drill without changing application behavior."""
from pathlib import Path
import hashlib,json,statistics,sys,tempfile,time
from unittest.mock import patch
root=Path(__file__).resolve().parents[2];repo=root/'outputs/nexus-procurement-candidate'
sys.path.insert(0,str(repo/'backend'))
import httpx
from nexus.answer_drill import CASES,run_drill
model='qwen2.5:3b';directory=root/'work/release-20261210'/(sys.argv[1] if len(sys.argv)>1 else 'answer-measured');directory.mkdir(exist_ok=False)
with httpx.Client(trust_env=False,timeout=5) as client:
    tags=client.get('http://127.0.0.1:11434/api/tags').json()
    version=client.get('http://127.0.0.1:11434/api/version').json()
    installed=next(m for m in tags['models'] if m['name']==model)
calls=[];original=httpx.HTTPTransport.handle_request
def measured(transport,request):
    started=time.perf_counter();response=original(transport,request)
    if request.url.host=='127.0.0.1' and request.url.port==11434 and request.url.path=='/api/chat':
        response.read();data=response.json()
        calls.append({'case':CASES[len(calls)]['id'],'http_status':response.status_code,
            'client_seconds':round(time.perf_counter()-started,4),
            'provider_usage':{k:data.get(k) for k in ['prompt_eval_count','eval_count','total_duration','load_duration','prompt_eval_duration','eval_duration']}})
    return response
with tempfile.TemporaryDirectory(prefix='measured-answers-',dir=directory) as scratch:
    with patch.object(httpx.HTTPTransport,'handle_request',measured):report=run_drill(Path(scratch)/'fixture',local_ollama=True,model=model)
assert report['passed'] and len(calls)==4
report['cleanup_passed']=True
report['measurement']={'tool_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'ollama_version':version,'installed_model':{k:installed.get(k) for k in ['name','digest','size','details']},
    'frozen_cases_sha256':hashlib.sha256(json.dumps(CASES,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest(),
    'reference_labels':'Public developer-authored fixtures; no independent qualified labels or quality acceptance.',
    'calls':calls,'prompt_tokens':sum(c['provider_usage']['prompt_eval_count'] for c in calls),
    'output_tokens':sum(c['provider_usage']['eval_count'] for c in calls),
    'client_seconds_mean':round(statistics.mean(c['client_seconds'] for c in calls),4),
    'client_seconds_max':max(c['client_seconds'] for c in calls),
    'scope':'Four sequential local Ollama calls through the actual NEXUS retrieval/inference pipeline. Client duration covers provider HTTP/body completion, not the full user journey; provider token/duration counts are self-reported. No hosted billing or energy cost measured. Missing-source refusals are server gates, not model refusals. Fact/citation-token controls do not establish entailment or independent citation correctness.'}
(directory/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(directory/'frozen-cases.json').write_text(json.dumps(CASES,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'passed':report['passed'],'checks':len(report['steps']),'calls':len(calls),'measurement':report['measurement']},ensure_ascii=False))
