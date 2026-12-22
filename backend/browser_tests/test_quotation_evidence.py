"""Actual private evidence downloads are fresh read-only, unsigned snapshots."""
import base64
import json
import os
import time
from pathlib import Path
import pytest
from playwright.sync_api import expect, sync_playwright
from test_governed_purchase import workspace, sign_in
from test_reference_console import call
from test_quotation_review import setup, TITLE
from nexus.security import digest
from nexus.service import canonical


def calculate(dialog):
    dialog.get_by_label('I compared these entered values with the quotation.', exact=True).check()
    dialog.get_by_role('button',name='Check entered totals',exact=True).click()
    expect(dialog.get_by_role('region',name='Quotation arithmetic result',exact=True)).to_be_visible()


@pytest.mark.parametrize('stated_total', ['21', '22'])
def test_private_download_contains_entered_values_unsigned_integrity_and_visible_outcome(workspace, stated_total):
    origin,password,ledger = workspace
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page = browser.new_page()
        errors=[]; page.on('pageerror',lambda error: errors.append(str(error)))
        sign_in(page,origin,'owner@nexus.local',password)
        document,dialog = setup(page,origin)
        dialog.get_by_label('Line 1 description',exact=True).fill('مضخة 🛠 sensor')
        dialog.get_by_label('Stated grand total',exact=True).fill(stated_total)
        calculate(dialog)
        with page.expect_download() as download:
            dialog.get_by_role('button',name='Download private quotation evidence JSON',exact=True).click()
        artifact=download.value
        assert artifact.suggested_filename=='nexus-quotation-evidence-'+document['id']+'-v1.json'
        packet=json.loads(Path(artifact.path()).read_text(encoding='utf-8'))
        assert packet['payload']['entered_values']['lines'][0]['description']=='مضخة 🛠 sensor'
        assert packet['payload']['entered_values']['stated_total']==stated_total
        assert packet['payload']['review']['arithmetic_consistent'] is (stated_total=='21')
        assert packet['payload']['review']['source']['content_hash']==document['content_hash']
        assert packet['payload']['review']['approval_granted'] is False
        assert packet['payload']['review']['purchase_created'] is False
        assert packet['integrity']['authenticated_signature'] is False
        assert packet['integrity']['digest']==digest(canonical(packet['payload']))
        assert 'source_text' not in packet['payload']
        expect(dialog.get_by_role('status')).to_contain_text('private unsigned quotation snapshot')
        assert page.evaluate("Object.keys(sessionStorage).filter(k=>k.includes('quotation')).length")==0
        assert ledger.count()==0 and errors==[]
        browser.close()


def test_source_change_between_calculation_and_export_blocks_download_and_clears_the_result(workspace):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page(); downloads=[];page.on('download',lambda event:downloads.append(event))
        sign_in(page,origin,'owner@nexus.local',password)
        document,dialog=setup(page,origin)
        calculate(dialog)
        replaced=call(page,origin,'/v1/documents/'+document['id']+'/content','PUT',
            {'title':TITLE,'filename':'quotation.txt','content_base64':base64.b64encode(b'Changed quotation').decode(),
             'language':'English','expected_version':1,'note':'Replace source before quotation export.'},
            'quotation-evidence-replacement')
        assert replaced.status==200,replaced.text()
        with page.expect_response(lambda r:r.url.endswith('/quotation-review/evidence')) as response:
            dialog.get_by_role('button',name='Download private quotation evidence JSON',exact=True).click()
        assert response.value.status==409
        expect(dialog.get_by_role('alert')).to_contain_text('Refresh the document')
        expect(dialog.get_by_role('region',name='Quotation arithmetic result',exact=True)).to_have_count(0)
        assert downloads==[] and ledger.count()==0
        browser.close()


def test_export_reply_after_closing_the_form_does_not_trigger_a_private_download(workspace):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page(); downloads=[];page.on('download',lambda event:downloads.append(event))
        sign_in(page,origin,'owner@nexus.local',password)
        _,dialog=setup(page,origin);calculate(dialog)
        held={}
        def hold(route):
            held['response']=route.fetch();held['route']=route
        page.route('**/quotation-review/evidence',hold,times=1)
        dialog.get_by_role('button',name='Download private quotation evidence JSON',exact=True).click()
        deadline=time.monotonic()+10
        while 'route' not in held and time.monotonic()<deadline:page.wait_for_timeout(25)
        assert 'route' in held and held['response'].status==200
        dialog.get_by_role('button',name='Close runtime dialog',exact=True).click()
        held['route'].fulfill(response=held['response'])
        page.get_by_role('button',name='Check quotation arithmetic',exact=True).click()
        fresh=page.get_by_role('dialog',name='Review quotation arithmetic',exact=True)
        expect(fresh.get_by_label('Line 1 quantity',exact=True)).to_have_value('')
        page.wait_for_timeout(250)
        expect(fresh.get_by_role('status')).to_have_count(0)
        assert downloads==[] and ledger.count()==0
        browser.close()
