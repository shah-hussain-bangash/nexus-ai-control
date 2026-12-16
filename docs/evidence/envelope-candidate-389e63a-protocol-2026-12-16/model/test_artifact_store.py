"""No model/network/API calls; controlled child-process loss and malformed-file checks."""
from pathlib import Path
import json,os,subprocess,sys
import pytest
from artifact_store import ArtifactStore,encode,inspect

def test_complete_then_reopen_and_refuse_overwrite(tmp_path):
 root=tmp_path/'run';store=ArtifactStore(root);store.publish('request.json',encode({'synthetic':True}));assert store.finish()['status']=='COMPLETE'
 assert inspect(root)['status']=='COMPLETE'
 with pytest.raises(ValueError):store.publish('later.json',encode({}))
 with pytest.raises(FileExistsError):ArtifactStore(root)

@pytest.mark.parametrize('name',['../escape.json','a/b.json','C:escape.json','.pending-escape','state.txt'])
def test_reject_path_and_name_escape(tmp_path,name):
 store=ArtifactStore(tmp_path/'run')
 with pytest.raises(ValueError):store.publish(name,encode({}))
 assert inspect(store.root)['status']=='INCOMPLETE'

@pytest.mark.parametrize('raw',[b'\0'*64,b'{"not_finished":',b'{"x":NaN}',b' '*(1048577)])
def test_reject_invalid_or_oversized_payload_before_publication(tmp_path,raw):
 store=ArtifactStore(tmp_path/'run')
 with pytest.raises(ValueError):store.publish('response.json',raw)
 assert not (store.root/'response.json').exists()

def test_corruption_after_completion_is_invalid(tmp_path):
 store=ArtifactStore(tmp_path/'run');store.publish('response.json',encode({'synthetic':True}));store.finish();p=store.root/'response.json';p.write_bytes(b'\0'*p.stat().st_size)
 assert inspect(store.root)['status']=='INVALID'

def test_valid_json_tamper_is_invalid(tmp_path):
 store=ArtifactStore(tmp_path/'run');store.publish('response.json',encode({'value':1}));store.finish();(store.root/'response.json').write_bytes(encode({'value':2}));assert inspect(store.root)['status']=='INVALID'

def test_unreceipted_payload_cannot_finalize(tmp_path):
 store=ArtifactStore(tmp_path/'run');(store.root/'request.json').write_bytes(encode({'intent':'prepared_not_proof_of_dispatch'}))
 assert inspect(store.root)['status']=='INCOMPLETE'
 with pytest.raises(ValueError):store.finish()

def test_extra_or_missing_file_rejects_final_manifest(tmp_path):
 store=ArtifactStore(tmp_path/'run');store.publish('response.json',encode({}));store.finish();(store.root/'response.json').unlink();assert inspect(store.root)['status']=='INVALID'

def test_duplicate_publish_does_not_clobber_prior_bytes(tmp_path):
 store=ArtifactStore(tmp_path/'run');raw=encode({'first':True});store.publish('request.json',raw)
 with pytest.raises(FileExistsError):store.publish('request.json',encode({'first':False}))
 assert (store.root/'request.json').read_bytes()==raw

@pytest.mark.parametrize('checkpoint',['after_request_receipt','during_staged_response','after_response_before_receipt'])
def test_exact_owned_child_loss_preserves_honest_incomplete_state(tmp_path,checkpoint,record_testsuite_property):
 root=tmp_path/'run';module=Path(__file__).resolve().parent
 code='''import os,sys,time\nfrom pathlib import Path\nsys.path.insert(0,sys.argv[1])\nfrom artifact_store import ArtifactStore,encode\ns=ArtifactStore(Path(sys.argv[2]));s.publish('request.json',encode({'intent':'fixture_only','dispatch_proven':False}))\npoint=sys.argv[3]\nif point=='during_staged_response':\n f=open(s.root/'.pending-response','wb');f.write(encode({'partial':'fixture_only'}));f.flush();os.fsync(f.fileno())\nif point=='after_response_before_receipt':\n from artifact_store import atomic_create\n atomic_create(s.root/'response.json',encode({'fixture_only':True}))\nprint('CHECKPOINT',flush=True)\ntime.sleep(60)\n'''
 child=subprocess.Popen([sys.executable,'-B','-c',code,str(module),str(root),checkpoint],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 try:
  # The child only performs bounded local writes before its checkpoint; no port/process discovery.
  import threading
  lines=[];reader=threading.Thread(target=lambda:lines.append(child.stdout.readline()),daemon=True);reader.start();reader.join(15);assert not reader.is_alive() and lines==['CHECKPOINT\n']
  child.terminate();child.wait(timeout=15);assert child.poll() is not None
 finally:
  if child.poll() is None:child.terminate();child.wait(timeout=15)
  child.stdout.close();child.stderr.close()
 observed=inspect(root);assert observed['status']=='INCOMPLETE' and 'request.json' in observed['artifacts'] and not (root/'final.json').exists()
 record_testsuite_property('owned_loss.'+checkpoint,json.dumps(dict(checkpoint=checkpoint,status=observed['status'],intent_preserved=True,process_reaped=True,model_calls=0,scope='Exact held child termination after signalled local-file checkpoint;not host power loss,directory durability,storage/controller failure or remote execution.'),sort_keys=True))
