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
def timeline_capture(target,name):
    if name=='unknown-action.png':
        target.locator('.timeline-event.evidence-uncertain').scroll_into_view_if_needed()
        capture(target,'candidate-unknown-timeline.png')
    elif name=='verified-action-timeout_after_commit.png':
        target.get_by_text('Execution Reconciled',exact=True).scroll_into_view_if_needed()
        capture(target,'candidate-reconciled-timeline.png')
workflow.capture_evidence=timeline_capture
import pytest
os.chdir(repo/'backend')
raise SystemExit(pytest.main(['browser_tests/test_governed_purchase.py::test_independently_approved_purchase_reaches_verified_execution[timeout_after_commit-Outcome Unknown]','-q','--tb=short','-o','tmp_path_retention_policy=failed','--basetemp',str(root/'work/release-20261210/timeline-capture-fixtures'),'--junitxml='+str(root/'work/release-20261210/timeline-capture.xml')]))
