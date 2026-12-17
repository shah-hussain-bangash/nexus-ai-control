from pathlib import Path
from datetime import datetime,timezone
import hashlib,importlib.metadata as md,json,platform,re,sqlite3,subprocess,sys
root=Path(__file__).resolve().parents[2];repo=root/'outputs/nexus-procurement-candidate';work=Path(__file__).resolve().parent
git=lambda *a,**kw:subprocess.check_output(['git',*a],cwd=repo,**kw)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert not git('status','--porcelain').strip()
source=git('rev-parse','HEAD').decode().strip();assert source.startswith('1b8ea07')
manifest={};paths=[p for p in git('ls-files').decode().splitlines() if not p.startswith('docs/') and p!='README.md']
batch=git('cat-file','--batch',input=('\n'.join(source+':'+p for p in paths)+'\n').encode());offset=0
for p in paths:
    split=batch.index(b'\n',offset);header=batch[offset:split].split();size=int(header[2]);blob=batch[split+1:split+1+size];offset=split+size+2
    current=(repo/p).read_bytes()
    if b'\0' in current[:8000] or b'\0' in blob[:8000]:assert current==blob,p
    else:assert current.replace(b'\r\n',b'\n')==blob.replace(b'\r\n',b'\n'),p
    manifest[p]={'checkout_sha256':sha(current),'git_sha256':sha(blob),'canonical_equal':True}
pins={}
for line in (repo/'backend/requirements.txt').read_text().splitlines():
    match=re.fullmatch(r'([\w.-]+)(?:\[[^]]+\])?==(.+)',line)
    if match:pins[match[1]]={'pinned':match[2],'installed':md.version(match[1])}
assert all(p['pinned']==p['installed'] for p in pins.values())
remote=json.loads((work/'remote-observations.json').read_text(encoding='utf-8'))
for pr in [115,116,118]:subprocess.run(['git','merge-base','--is-ancestor',remote['prs'][str(pr)]['pr']['head_sha'],source],cwd=repo,check=True)
assert (repo/'backend/tests/test_approval_dispatch_membership.py').read_bytes().replace(b'\r\n',b'\n')==(work/'pr119-test_approval_dispatch_membership.py').read_bytes().replace(b'\r\n',b'\n')
addition=[line for line in (repo/'backend/nexus/worker.py').read_text().splitlines() if 'reviewer = db.get' in line or 'valid = valid and reviewer' in line]
assert len(addition)==2 and all(line in (work/'pr119-worker.py').read_text().splitlines() for line in addition)
r={'captured_at_utc':datetime.now(timezone.utc).isoformat(),'candidate_source':source,'candidate_tree':git('rev-parse',source+'^{tree}').decode().strip(),'main_observed':remote['main'],'schema':12,'release':'0.16.2','clean_tracked_source':True,
   'scope':'Canonical snapshot before evidence-document edits; full backend and production-built browser checks use this committed candidate. Earlier focused tests were precommit on the same runtime/test bytes. Node dependencies reused through a junction after clean offline install was denied by cache permissions; not a clean dependency-install pass. Historical docs/evidence files are sparse-excluded only in this disposable clone to save duplicate storage. Git objects use a local alternate pointing at the preserved source checkout; final patches are standalone against the recorded base.',
   'source_files':manifest,'pins':pins,'environment':{'python':platform.python_version(),'sqlite':sqlite3.sqlite_version,'platform':platform.platform(),'pytest':md.version('pytest'),'playwright':md.version('playwright'),'node':subprocess.check_output(['node','--version']).decode().strip()},
   'pr119_integration':{'original_commit':remote['prs']['119']['pr']['head_sha'],'original_test_canonically_equal':True,'two_worker_guard_lines_equal':True,'import_method':'GitHub connector exact file/patch port; original119 commit not locally fetched/merged. Preserves earlier hardening and extends receiver/audit tests.'},
   'images':{'current_candidate_image_id':None,'reason':'Docker engine access denied; final image gate cannot verify a fresh owned tag, so no current image/scan pass or digest exists. Old image results remain historical.','recipes':{p:{'checkout_sha256':sha((repo/p).read_bytes()),'git_sha256':sha(git('show',source+':'+p))} for p in ['Dockerfile','infra/candidates/ubuntu2604.Dockerfile'] if (repo/p).exists()}},
   'publication':'No primary change, push/PR/merge/deployment or cloud write. User disk-cleanup question remains pending; no older fixture directory removed by this task.'}
(work/'candidate-snapshot.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'source':source,'source_files':len(manifest),'pins_checked':len(pins),'node':r['environment']['node']}))
