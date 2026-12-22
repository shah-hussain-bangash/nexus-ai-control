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
from test_quotation_comparison import setup, CONFIRM
from nexus.security import digest
from nexus.service import canonical


def calculate(dialog):
    dialog.get_by_label(CONFIRM,exact=True).check()
    dialog.get_by_role('button',name='Compare entered quotations',exact=True).click()
    expect(dialog.get_by_role('region',name='Quotation comparison result',exact=True)).to_be_visible()


@pytest.mark.parametrize('currency',['AED','USD'])
def test_private_pair_download_preserves_both_outcomes(workspace,currency):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page();errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
        sign_in(page,origin,'owner@nexus.local',password)
        documents,dialog=setup(page,origin)
        dialog.get_by_label('First quotation item 1 description',exact=True).fill('مضخة 🛠 sensor')
        dialog.get_by_label('Second quotation currency',exact=True).select_option(currency)
        calculate(dialog)
        with page.expect_download() as download:
            dialog.get_by_role('button',name='Download private comparison evidence JSON',exact=True).click()
        artifact=download.value
        assert artifact.suggested_filename=='nexus-comparison-'+documents[0]['id']+'-v1--'+documents[1]['id']+'-v1.json'
        packet=json.loads(Path(artifact.path()).read_text(encoding='utf-8'));payload=packet['payload']
        assert payload['comparison_input']['quotes'][0]['values']['lines'][0]['description']=='مضخة 🛠 sensor'
        assert payload['comparison']['comparable'] is (currency=='AED')
        for index,document in enumerate(documents):
            assert payload['comparison']['quotes'][index]['review']['source']['content_hash']==document['content_hash']
        assert payload['comparison']['approval_granted'] is False
        assert payload['comparison']['purchase_created'] is False
        assert packet['integrity']['authenticated_signature'] is False
        assert packet['integrity']['digest']==digest(canonical(payload))
        assert 'source_text' not in payload
        expect(dialog.get_by_role('status')).to_contain_text('private unsigned comparison snapshot')
        assert ledger.count()==0 and errors==[]
        browser.close()


def test_source_change_between_calculation_and_export_blocks_download_and_clears_the_result(workspace):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page(); downloads=[];page.on('download',lambda event:downloads.append(event))
        sign_in(page,origin,'owner@nexus.local',password)
        documents,dialog=setup(page,origin)
        calculate(dialog)
        replaced=call(page,origin,'/v1/documents/'+documents[1]['id']+'/content','PUT',
            {'title':'Comparison source 2','filename':'quotation.txt','content_base64':base64.b64encode(b'Changed quotation').decode(),
             'language':'English','expected_version':1,'note':'Replace source before quotation export.'},
            'quotation-evidence-replacement')
        assert replaced.status==200,replaced.text()
        with page.expect_response(lambda r:r.url.endswith('/v1/quotation-comparisons/evidence')) as response:
            dialog.get_by_role('button',name='Download private comparison evidence JSON',exact=True).click()
        assert response.value.status==409
        expect(dialog.get_by_role('alert')).to_contain_text('Refresh both sources')
        expect(dialog.get_by_role('region',name='Quotation comparison result',exact=True)).to_have_count(0)
        dialog.get_by_role('button',name='Reread second quotation source',exact=True).click()
        expect(dialog.get_by_label('Second quotation item 1 quantity',exact=True)).to_have_value('')
        expect(dialog.get_by_label('First quotation item 1 quantity',exact=True)).to_have_value('2')
        expect(dialog.get_by_label(CONFIRM,exact=True)).not_to_be_checked()
        expect(dialog.get_by_text('Read second quotation source text · version 2',exact=True)).to_be_visible()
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
        page.route('**/v1/quotation-comparisons/evidence',hold,times=1)
        dialog.get_by_role('button',name='Download private comparison evidence JSON',exact=True).click()
        deadline=time.monotonic()+10
        while 'route' not in held and time.monotonic()<deadline:page.wait_for_timeout(25)
        assert 'route' in held and held['response'].status==200
        dialog.get_by_role('button',name='Close runtime dialog',exact=True).click()
        held['route'].fulfill(response=held['response'])
        page.get_by_role('button',name='Compare two quotations',exact=True).click()
        fresh=page.get_by_role('dialog',name='Compare two quotation sources',exact=True)
        expect(fresh.get_by_label('Item 1 reference',exact=True)).to_have_value('')
        page.wait_for_timeout(250)
        expect(fresh.get_by_role('status')).to_have_count(0)
        assert downloads==[] and ledger.count()==0
        browser.close()
