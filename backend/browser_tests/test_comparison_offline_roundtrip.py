"""Actual React downloads interoperate with the isolated offline CLI; synthetic data only."""
import base64
import json
import os
from pathlib import Path
import subprocess
import sys
import pytest
from playwright.sync_api import expect, sync_playwright
from test_governed_purchase import workspace, sign_in
from test_reference_console import call
from test_quotation_comparison import setup
from test_comparison_evidence import calculate

ROOT=Path(__file__).resolve().parents[2]
SCRIPT=ROOT/'scripts'/'verify_comparison_evidence.py'
FIRST='مورد أول 🛠'
SECOND='Second quotation'
ITEM='حساس-1'
DESCRIPTION='مضخة 🛠 private-browser-input'

def prepare(page,origin):
    documents,dialog=setup(page,origin)
    me=page.request.get(origin+'/v1/me').json()
    dialog.get_by_label('First quotation label',exact=True).fill(FIRST)
    dialog.get_by_label('Item 1 reference',exact=True).fill(ITEM)
    dialog.get_by_label('First quotation item 1 description',exact=True).fill(DESCRIPTION)
    # Expected labels are captured from the setup/source records, never the downloaded packet.
    return documents,dialog,me['user']['id'],me['runtime_context']['environment']

def download(dialog,destination,page):
    with page.expect_download() as pending:
        dialog.get_by_role('button',name='Download private comparison evidence JSON',exact=True).click()
    pending.value.save_as(destination)
    data=destination.read_bytes()
    assert DESCRIPTION.encode('utf-8') in data and FIRST.encode('utf-8') in data
    expect(dialog.get_by_role('status')).to_contain_text('private unsigned comparison snapshot')

def verify_file(destination,documents,account,environment,expected_exit,extra=None):
    command=[sys.executable,'-I','-S','-B',str(SCRIPT),str(destination),
        '--expected-workspace','northstar','--expected-account',account,
        '--expected-environment',environment]
    for side,document,label in zip(('first','second'),documents,(FIRST,SECOND)):
        command.extend(['--expected-'+side+'-document',document['id'],
            '--expected-'+side+'-version',str(document['version']),
            '--expected-'+side+'-content-hash',document['content_hash'],
            '--expected-'+side+'-label',label])
    command.extend(['--expected-item-ref',ITEM,*(extra or [])])
    before=destination.read_bytes()
    process=subprocess.run(command,cwd=destination.parent,capture_output=True,text=True,timeout=20,check=False)
    assert process.returncode==expected_exit
    assert process.stderr==''
    for private in (FIRST,SECOND,ITEM,DESCRIPTION,account,*(d['id'] for d in documents),
                    *(d['content_hash'] for d in documents)):
        for marker in (private,json.dumps(private,ensure_ascii=True)[1:-1]):
            assert marker not in process.stdout+process.stderr
    assert destination.read_bytes()==before
    result=json.loads(process.stdout)
    for name in ('authenticated_signature','source_freshness_verified','values_verified_from_source',
                 'item_equivalence_verified','supplier_identity_verified','independent_review_verified',
                 'approval_granted','purchase_created','all_development_complete','customer_acceptance','production_ready'):
        assert result[name] is False
    return result

@pytest.mark.parametrize('outcome,expected_exit',[('comparable',0),('currency',1),('arithmetic',1)])
def test_real_bilingual_download_is_checkable_by_isolated_cli(workspace,tmp_path,outcome,expected_exit):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page();errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
        sign_in(page,origin,'owner@nexus.local',password)
        documents,dialog,account,environment=prepare(page,origin)
        if outcome=='currency':dialog.get_by_label('Second quotation currency',exact=True).select_option('USD')
        if outcome=='arithmetic':dialog.get_by_label('Second quotation stated grand total',exact=True).fill('19')
        calculate(dialog)
        destination=tmp_path/'private-comparison.json';download(dialog,destination,page)
        result=verify_file(destination,documents,account,environment,expected_exit)
        assert result['packet_consistent'] and result['expected_labels_matched'] and result['checksum_matches']
        assert result['comparable'] is (outcome=='comparable')
        assert result['arithmetic_consistent'] is (outcome!='arithmetic')
        assert result['source_count']==2 and result['item_count']==1
        # A different independently supplied second pin must fail on the identical saved file.
        invalid=verify_file(destination,documents,account,environment,2,['--expected-second-version','2'])
        assert invalid['packet_consistent'] is False
        assert invalid['failure']=='comparison_evidence_could_not_be_verified'
        assert errors==[] and ledger.count()==0
        browser.close()

def test_historical_download_stays_consistent_but_new_export_requires_fresh_sources(workspace,tmp_path):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page();errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
        sign_in(page,origin,'owner@nexus.local',password)
        documents,dialog,account,environment=prepare(page,origin);calculate(dialog)
        destination=tmp_path/'historical-comparison.json';download(dialog,destination,page)
        response=call(page,origin,'/v1/documents/'+documents[1]['id']+'/content','PUT',
            {'title':'Comparison source 2','filename':'comparison.txt',
             'content_base64':base64.b64encode(b'Replaced after download').decode(),
             'language':'English','expected_version':1,'note':'Replace synthetic source after the private download.'},
            'roundtrip-source-replacement')
        assert response.status==200,response.text()
        historical=verify_file(destination,documents,account,environment,0)
        assert historical['packet_consistent'] and historical['source_freshness_verified'] is False
        downloads=[];page.on('download',lambda event:downloads.append(event))
        with page.expect_response(lambda r:r.url.endswith('/v1/quotation-comparisons/evidence')) as denied:
            dialog.get_by_role('button',name='Download private comparison evidence JSON',exact=True).click()
        assert denied.value.status==409
        expect(dialog.get_by_role('alert')).to_contain_text('Refresh both sources')
        expect(dialog.get_by_role('region',name='Quotation comparison result',exact=True)).to_have_count(0)
        assert downloads==[] and errors==[] and ledger.count()==0
        browser.close()
