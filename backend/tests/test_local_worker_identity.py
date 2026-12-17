"""Worker interpreter selection and real Windows venv handle identity."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import pytest
from nexus import local


@pytest.mark.parametrize('platform,venv,base,frozen,expected', [
    ('win32', True, 'base-python', False, 'base-python'),
    ('win32', False, 'base-python', False, 'active-python'),
    ('linux', True, 'base-python', False, 'active-python'),
    ('win32', True, None, False, 'active-python'),
    ('win32', True, 'active-python', False, 'active-python'),
    ('win32', True, 'base-python', True, 'active-python'),
])
def test_worker_interpreter_keeps_environment_and_only_bypasses_standard_windows_venv(monkeypatch, platform, venv, base, frozen, expected):
    monkeypatch.setattr(sys, 'platform', platform)
    monkeypatch.setattr(sys, 'executable', 'active-python')
    monkeypatch.setattr(sys, 'prefix', 'active-env')
    monkeypatch.setattr(sys, 'base_prefix', 'base-env' if venv else 'active-env')
    monkeypatch.setattr(sys, '_base_executable', base, raising=False)
    monkeypatch.setattr(sys, 'frozen', frozen, raising=False)
    monkeypatch.setenv('NEXUS_TEST_IDENTITY_SENTINEL', 'synthetic-only')
    monkeypatch.delenv('__PYVENV_LAUNCHER__', raising=False)
    before = dict(os.environ)
    executable, environment = local.worker_python()
    assert executable == expected and environment is not os.environ
    assert environment['NEXUS_TEST_IDENTITY_SENTINEL'] == 'synthetic-only'
    assert dict(os.environ) == before
    if expected == 'base-python': assert environment['__PYVENV_LAUNCHER__'] == 'active-python'
    else: assert '__PYVENV_LAUNCHER__' not in environment


@pytest.mark.skipif(sys.platform != 'win32' or sys.prefix == sys.base_prefix, reason='Real Windows CPython virtual environment required')
def test_real_venv_interpreter_is_the_owned_process_and_keeps_packages(tmp_path, record_testsuite_property):
    import fastapi
    from test_windows_local_shutdown import kernel, descendants, hold_owned, alive
    executable, environment = local.worker_python()
    target = tmp_path/'identity.json'
    code = ('import os,sys,json,time;from pathlib import Path;import fastapi;'
        'Path(sys.argv[1]).write_text(json.dumps({"pid":os.getpid(),"prefix":sys.prefix,"base_prefix":sys.base_prefix,'
        '"executable":sys.executable,"fastapi":fastapi.__version__}),encoding="utf-8");time.sleep(60)')
    k=kernel();proc=None;handles=[]
    try:
        proc=subprocess.Popen([executable,'-c',code,str(target)],env=environment,
            stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW)
        deadline=time.monotonic()+10
        while not target.exists():
            assert proc.poll() is None and time.monotonic()<deadline,'Owned child identity deadline'
            time.sleep(.02)
        data=json.loads(target.read_text(encoding='utf-8'))
        scope=descendants(k,proc.pid);assert data['pid'] in scope
        handles=hold_owned(k,{data['pid']:scope[data['pid']]});assert len(handles)==1
        assert data['pid']==proc.pid,'Supervision handle must identify the interpreter, not a redirector'
        assert Path(data['prefix']).resolve()==Path(sys.prefix).resolve()
        assert Path(data['executable']).resolve()==Path(sys.executable).resolve()
        assert data['base_prefix']==sys.base_prefix and data['fastapi']==fastapi.__version__
        local.stop_worker(proc)
        assert proc.poll() is not None and not alive(k,handles[0])
        record_testsuite_property('local_worker.direct_interpreter_handle', True)
        record_testsuite_property('local_worker.venv_preserved', True)
        record_testsuite_property('local_worker.stopped', True)
    finally:
        for handle in handles:
            if alive(k,handle):assert k.TerminateProcess(handle,1)
            k.CloseHandle(handle)
        if proc is not None and proc.poll() is None:proc.terminate();proc.wait(timeout=5)
