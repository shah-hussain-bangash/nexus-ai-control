"""Read-only Git/document checks. No tests, application, database, network or acceptance."""
from pathlib import Path
from collections import Counter
import hashlib,json,subprocess
a=Path(__file__).resolve().parents[2];r=Path(__file__).resolve().parent;manifest=json.loads((r/'PROCUREMENT_REVIEW_SCOPE_2026_12_17.json').read_bytes());banners=json.loads((r/'HISTORICAL_BANNER_RECEIPT_2026_12_17.json').read_bytes());sha=lambda x:hashlib.sha256(x).hexdigest()
def git(*x):return subprocess.check_output(['git','-c','safe.directory='+a.as_posix(),*x],cwd=a)
def raw_entries(base,target):
 data=git('diff','--raw','--no-abbrev','--no-renames','-z',base,target).split(b'\0');out=[]
 for i in range(0,len(data)-1,2):
  m=data[i].decode().split();n=data[i+1].decode();assert len(m)==5;out.append(dict(path=n,old_mode=m[0][1:],new_mode=m[1],old_blob=m[2],new_blob=m[3],status=m[4]))
 return out
def category(n):
 if n.startswith('docs/evidence/'):return 'retained-evidence'
 if n.startswith('docs/') or n.endswith('.md'):return 'documentation'
 for prefix,c in [('backend/nexus/','backend-runtime'),('frontend/src/','frontend-runtime'),('backend/tests/','backend-tests'),('backend/browser_tests/','browser-tests'),('frontend/tests/','frontend-tests'),('scripts/','build-operations'),('infra/','build-operations'),('.github/','build-operations'),('contracts/','contracts')]:
  if n.startswith(prefix):return c
 if n=='Dockerfile':return 'build-operations'
 if n.startswith('backend/requirements') or n in ['package.json','package-lock.json','frontend/package.json','frontend/package-lock.json']:return 'dependencies'
 if n=='.gitattributes':return 'repository-config'
 raise AssertionError('Unclassified path '+n)
assert manifest['application_source']=='389e63ae15800f92ec19ced5c36a725ebc5514cb' and manifest['comparison_base']=='1497dbc58aa9e571400b753679ba149e14e9ec54'
assert git('rev-parse',manifest['application_source']+'^{tree}').decode().strip()==manifest['source_tree']
base=manifest['comparison_base'];source=manifest['application_source'];raw=raw_entries(base,source);entries=manifest['entries'];assert len(raw)==len(entries)==manifest['path_count']==1521
stats={}
for row in git('diff','--numstat','--no-renames','-z',base,source).split(b'\0'):
 if row:
  plus,minus,n=row.decode().split('\t',2);stats[n]=(None if plus=='-' else int(plus),None if minus=='-' else int(minus),plus=='-')
for expected,observed in zip(entries,raw):
 assert all(expected[k]==v for k,v in observed.items());assert expected['category']==category(expected['path']) and (expected['added_lines'],expected['deleted_lines'],expected['binary'])==stats[expected['path']]
assert dict(Counter(x['category'] for x in entries))==manifest['counts'] and sum(v for k,v in manifest['counts'].items() if k not in ['documentation','retained-evidence'])==90
publication=manifest['publication_delta'];pubraw=raw_entries(publication['base'],publication['target']);assert len(pubraw)==publication['path_count']==len(publication['entries'])
for expected,observed in zip(publication['entries'],pubraw):assert all(expected[k]==v for k,v in observed.items()) and expected['category']==category(expected['path']) and expected['category'] in ['documentation','retained-evidence']
assert dict(Counter(x['category'] for x in publication['entries']))==publication['counts']
for n,h in banners['source_binding']['runtime_subtrees'].items():assert git('rev-parse','HEAD:'+n).decode().strip()==h
for n,h in banners['source_binding']['files_sha256_lf'].items():assert sha(git('show','HEAD:'+n).replace(b'\r\n',b'\n'))==h
prefix=banners['banner_utf8'].encode();assert prefix.startswith(b'> **Historical release snapshot.**') and len(banners['documents'])==16
for x in banners['documents']:
 body=git('show',banners['original_documentation_revision']+':'+x['path']);assert sha(body)==x['original_body_sha256'] and git('rev-parse',banners['original_documentation_revision']+':'+x['path']).decode().strip()==x['original_git_blob']
 current=(a/x['path']).read_bytes().replace(b'\r\n',b'\n');assert current==prefix+body.replace(b'\r\n',b'\n')
ledger=json.loads((a/'docs/release/PROCUREMENT_RELEASE_GATES_2026_12_16.json').read_bytes());assert len(ledger['gates'])==14 and not any(x['accepted'] or x['reviewer'] or x['reviewed_at_utc'] for x in ledger['gates'])
print(json.dumps(dict(application_source=source,pinned_base=base,product_diff_paths=1521,non_documentation_or_evidence_paths=90,publication_snapshot_paths=publication['path_count'],historical_bodies_preserved=16,runtime_trees_unchanged=8,selected_inputs_unchanged=12,gates_unaccepted=14,scope='Static Git/document checks only;no new test,CI,build,scan,model or acceptance.')))
