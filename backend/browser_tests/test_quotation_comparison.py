"""Connected two-quote UI comparison is source-bound and creates no business effects."""
import base64
import os
import re
import time
from playwright.sync_api import expect, sync_playwright
from test_governed_purchase import workspace, sign_in
from test_reference_console import call

CONFIRM='I compared both sources and mapped equivalent items, quantities and tax assumptions.'


def setup(page,origin):
    documents=[]
    for index in (1,2):
        response=call(page,origin,'/v1/documents','POST',
            {'title':'Comparison source '+str(index),'filename':'comparison.txt',
             'content_base64':base64.b64encode(('Synthetic source quotation '+str(index)).encode()).decode()},
            'comparison-browser-source-'+str(index))
        assert response.status==201,response.text()
        documents.append(response.json())
    page.get_by_role('link',name='Document library',exact=True).click()
    page.get_by_role('button',name=re.compile('^Comparison source 1')).click()
    page.get_by_role('button',name='Compare two quotations',exact=True).click()
    dialog=page.get_by_role('dialog',name='Compare two quotation sources',exact=True)
    expect(dialog.get_by_label('First quotation source',exact=True)).to_have_value(documents[0]['id'])
    dialog.get_by_label('Second quotation source',exact=True).select_option(documents[1]['id'])
    dialog.get_by_label('Item 1 reference',exact=True).fill('sensor-1')
    for side,price,line,tax,total in [('First quotation','10','20','1','21'),
                                     ('Second quotation','9','18','0.90','18.90')]:
        for suffix,value in [('item 1 description','Mapped sensor'),('item 1 quantity','2'),
            ('item 1 unit price',price),('item 1 stated line total',line),('stated subtotal',line),
            ('entered tax percent','5'),('stated tax',tax),('stated grand total',total)]:
            dialog.get_by_label(side+' '+suffix,exact=True).fill(value)
    dialog.get_by_label(CONFIRM,exact=True).check()
    return documents,dialog


def test_user_compares_current_quotes_then_currency_edit_withholds_ranking(workspace):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page();errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
        sign_in(page,origin,'owner@nexus.local',password)
        _,dialog=setup(page,origin)
        with page.expect_response(lambda response:response.url.endswith('/v1/quotation-comparisons')) as compared:
            dialog.get_by_role('button',name='Compare entered quotations',exact=True).click()
        assert compared.value.status==200,compared.value.text()
        expect(dialog.get_by_role('heading',name='Price comparison ready',exact=True)).to_be_visible()
        expect(dialog.get_by_text('Lower entered total: Second quotation.',exact=True)).to_be_visible()
        expect(dialog.get_by_role('cell',name='-2.10',exact=True)).to_be_visible()
        assert ledger.count()==0
        dialog.get_by_label('Second quotation currency',exact=True).select_option('USD')
        expect(dialog.get_by_role('region',name='Quotation comparison result',exact=True)).to_have_count(0)
        expect(dialog.get_by_role('button',name='Compare entered quotations',exact=True)).to_be_disabled()
        dialog.get_by_label(CONFIRM,exact=True).check()
        dialog.get_by_role('button',name='Compare entered quotations',exact=True).click()
        expect(dialog.get_by_role('heading',name='Quotations need scope or arithmetic review',exact=True)).to_be_visible()
        expect(dialog.get_by_text('Currencies differ.',exact=True)).to_be_visible()
        expect(dialog.get_by_role('table')).to_have_count(0)
        assert ledger.count()==0 and errors==[]
        browser.close()


def test_a_changed_second_source_blocks_comparison_without_disclosing_partial_results(workspace):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page();sign_in(page,origin,'owner@nexus.local',password)
        documents,dialog=setup(page,origin)
        response=call(page,origin,'/v1/documents/'+documents[1]['id']+'/content','PUT',
            {'title':'Comparison source 2','filename':'comparison.txt','content_base64':base64.b64encode(b'Updated synthetic quote').decode(),
             'language':'English','expected_version':1,'note':'Change the second quotation before comparison.'},
            'comparison-browser-replacement')
        assert response.status==200,response.text()
        with page.expect_response(lambda response:response.url.endswith('/v1/quotation-comparisons')) as compared:
            dialog.get_by_role('button',name='Compare entered quotations',exact=True).click()
        assert compared.value.status==409
        expect(dialog.get_by_role('alert')).to_contain_text('Refresh both sources')
        expect(dialog.get_by_role('region',name='Quotation comparison result',exact=True)).to_have_count(0)
        assert ledger.count()==0
        browser.close()


def test_late_comparison_reply_is_discarded_after_the_dialog_closes(workspace):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page();sign_in(page,origin,'owner@nexus.local',password)
        _,dialog=setup(page,origin)
        held={}
        def hold(route):
            held['response']=route.fetch();held['route']=route
        page.route('**/v1/quotation-comparisons',hold,times=1)
        dialog.get_by_role('button',name='Compare entered quotations',exact=True).click()
        deadline=time.monotonic()+10
        while 'route' not in held and time.monotonic()<deadline:page.wait_for_timeout(25)
        assert 'route' in held and held['response'].status==200
        dialog.get_by_role('button',name='Close runtime dialog',exact=True).click()
        held['route'].fulfill(response=held['response'])
        page.get_by_role('button',name='Compare two quotations',exact=True).click()
        fresh=page.get_by_role('dialog',name='Compare two quotation sources',exact=True)
        expect(fresh.get_by_label('Item 1 reference',exact=True)).to_have_value('')
        expect(fresh.get_by_role('region',name='Quotation comparison result',exact=True)).to_have_count(0)
        assert ledger.count()==0
        browser.close()
