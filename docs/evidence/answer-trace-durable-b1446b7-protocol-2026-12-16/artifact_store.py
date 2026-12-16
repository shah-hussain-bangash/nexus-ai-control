"""Bounded local evidence files; process-interruption consistency, not power-loss durability."""
from pathlib import Path
import hashlib,json,os,re,tempfile

LIMIT=1048576
def digest(raw):return hashlib.sha256(raw).hexdigest()
def encode(value):return (json.dumps(value,ensure_ascii=False,sort_keys=True,allow_nan=False,indent=2)+'\n').encode()
def decode(raw):
 return json.loads(raw,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('Nonfinite JSON')))
def safe_name(name):
 if not isinstance(name,str) or not re.fullmatch(r'[a-z0-9][a-z0-9_.-]{0,120}\.json',name):raise ValueError('Invalid artifact name')
def atomic_create(path,raw):
 """Flush/fsync/read back before same-directory atomic no-clobber hard-link publication."""
 if len(raw)>LIMIT:raise ValueError('Artifact size bound exceeded')
 decode(raw)
 fd,tmp=tempfile.mkstemp(prefix='.pending-',dir=path.parent);stage=Path(tmp)
 try:
  with os.fdopen(fd,'wb') as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
  if stage.read_bytes()!=raw:raise ValueError('Staged artifact readback mismatch')
  os.link(stage,path,follow_symlinks=False)
  if path.read_bytes()!=raw:raise ValueError('Published artifact readback mismatch')
 finally:stage.unlink(missing_ok=True)

class ArtifactStore:
 def __init__(self,root):
  self.root=Path(root);self.root.mkdir(parents=True,exist_ok=False);self.root=self.root.resolve();(self.root/'.receipts').mkdir()
 def publish(self,name,raw):
  safe_name(name)
  if name=='final.json':raise ValueError('Final marker reserved')
  self._publish(name,raw)
 def _publish(self,name,raw):
  if (self.root/'final.json').exists():raise ValueError('Completed store is immutable')
  atomic_create(self.root/name,raw)
  atomic_create(self.root/'.receipts'/name,encode(dict(name=name,size=len(raw),sha256=digest(raw))))
 def finish(self):
  before=inspect(self.root)
  if before['invalid'] or before['unreceipted'] or before['pending']:raise ValueError('Cannot finalize inconsistent evidence')
  self._publish('final.json',encode(dict(format='nexus-answer-trace-artifact-set-v1',artifacts=before['artifacts'],scope='Byte completeness only;not pipeline/model quality or independent acceptance.')))
  after=inspect(self.root)
  if after['status']!='COMPLETE':raise ValueError('Final readback rejected')
  return after

def inspect(root):
 """Read-only; never reconstruct, retry, resume, dispatch or repair an incomplete operation."""
 root=Path(root);invalid=[];unreceipted=[];pending=[];artifacts={}
 if root.is_symlink() or not root.is_dir() or not (root/'.receipts').is_dir() or (root/'.receipts').is_symlink():
  return dict(status='INVALID',invalid=['invalid_root'],unreceipted=[],pending=[],artifacts={})
 def read(path):
  if path.is_symlink() or not path.is_file() or path.stat().st_size>LIMIT:raise ValueError('Unsafe/big artifact')
  raw=path.read_bytes();decode(raw);return raw
 for p in root.iterdir():
  if p.name=='.receipts':continue
  if p.name.startswith('.pending-'):pending.append('artifact_stage');continue
  try:
   safe_name(p.name);raw=read(p);artifacts[p.name]=digest(raw);receipt=root/'.receipts'/p.name
   if not receipt.exists():unreceipted.append(p.name);continue
   meta=decode(read(receipt))
   if meta!=dict(name=p.name,size=len(raw),sha256=digest(raw)):invalid.append('receipt_mismatch:'+p.name)
  except (ValueError,OSError,UnicodeError):invalid.append('invalid_artifact:'+p.name)
 for p in (root/'.receipts').iterdir():
  if p.name.startswith('.pending-'):pending.append('receipt_stage')
  elif p.is_symlink() or not p.is_file() or not (root/p.name).is_file():invalid.append('orphan_or_unsafe_receipt')
 final=root/'final.json'
 if final.exists():
  try:
   value=decode(read(final));expected={k:v for k,v in artifacts.items() if k!='final.json'}
   if value.get('format')!='nexus-answer-trace-artifact-set-v1' or value.get('artifacts')!=expected:invalid.append('final_manifest_mismatch')
  except (ValueError,OSError,UnicodeError,AttributeError):invalid.append('invalid_final')
 status='INVALID' if invalid else ('COMPLETE' if final.exists() and not unreceipted and not pending else 'INCOMPLETE')
 return dict(status=status,invalid=invalid,unreceipted=unreceipted,pending=pending,artifacts=artifacts)
