from pathlib import Path
import os,sys
root=Path(__file__).resolve().parents[2];repo=root/'outputs/nexus-procurement-candidate'
os.environ['PYTEST_DISABLE_PLUGIN_AUTOLOAD']='1'
for name in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[name]='1'
os.environ['NEXUS_TEST_CHROMIUM']=r'C:\Program Files\Google\Chrome\Application\chrome.exe'
os.environ['NEXUS_BROWSER_EVIDENCE_DIR']=str(root/'work/release-20261210/screenshots')
sys.path[:0]=[str(repo/'backend'),str(repo/'backend/browser_tests')]
import test_governed_purchase as workflow
capture=workflow.capture_evidence
selected={'approvals-normal.png','verified-action-normal.png','verified-action-timeout_after_commit.png','unknown-action.png','failed-action.png','candidate-keyboard-mobile.png','approval-history-mobile.png'}
def bounded_capture(target,name):
    if name in selected:capture(target,name)
workflow.capture_evidence=bounded_capture
import pytest
os.chdir(repo/'backend')
raise SystemExit(pytest.main(['browser_tests','-q','--tb=short','-o','tmp_path_retention_policy=failed','--basetemp',str(root/'work/release-20261210/final-browser-fixtures'),'--junitxml='+str(root/'work/release-20261210/final-browser.xml')]))
