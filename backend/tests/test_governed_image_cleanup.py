"""Verify CLI timeout/failure ownership and evidence behavior without a daemon."""
import importlib.util,json,subprocess,sys
from pathlib import Path
import pytest

@pytest.mark.parametrize('scenario',['timeout','failure','success','foreign','daemon_unavailable'])
def test_image_probe_cleans_only_its_owned_container_before_receipt(tmp_path,monkeypatch,scenario):
    script=Path(__file__).resolve().parents[2]/'scripts/verify_governed_image.py'
    spec=importlib.util.spec_from_file_location('image_probe',script);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    output=tmp_path/'new-directory/receipt.json';token='a'*32;calls=[]
    monkeypatch.setattr(sys,'argv',['probe','--image','synthetic-image','--output',str(output)])
    monkeypatch.setattr(module.secrets,'token_hex',lambda n:token)
    monkeypatch.setattr(module.subprocess,'check_output',lambda *a,**kw:'sha256:'+'b'*64)
    def run(command,**kwargs):
        calls.append(command)
        if command[1]=='run':
            if scenario=='timeout':raise subprocess.TimeoutExpired(command,120)
            return subprocess.CompletedProcess(command,1 if scenario=='failure' else 0,
                json.dumps({'passed':True,'checks':[],'python':'fixture','openssl':'fixture'}),'Synthetic probe error')
        if command[2]=='inspect':
            if scenario=='daemon_unavailable':return subprocess.CompletedProcess(command,1,'','Cannot connect to Docker daemon')
            return subprocess.CompletedProcess(command,0,json.dumps({'io.nexus.verification':'foreign' if scenario=='foreign' else token}),'')
        assert command[2]=='rm';return subprocess.CompletedProcess(command,0,'','')
    monkeypatch.setattr(module.subprocess,'run',run)
    if scenario=='success':
        module.main();assert json.loads(output.read_text())['owned_container_cleanup_verified']
    else:
        with pytest.raises(SystemExit):module.main()
        assert not output.exists()
    removals=[c for c in calls if c[1:3]==['container','rm']]
    assert bool(removals)==(scenario not in ('foreign','daemon_unavailable'))
    if removals:assert removals[0][-1]=='nexus-governed-probe-'+token
    assert bool(list(output.parent.glob('*.private.log')))==(scenario=='failure')
