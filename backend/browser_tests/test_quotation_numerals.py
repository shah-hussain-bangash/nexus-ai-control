"""Explicit typed-digit preview/apply preserves manual review and source pins."""
import json
from pathlib import Path
import pytest
from playwright.sync_api import expect, sync_playwright
from quotation_browser import launch_quotation_browser
from test_governed_purchase import workspace, sign_in
from test_quotation_review import setup as single_setup
from test_quotation_comparison import setup as comparison_setup, CONFIRM

SINGLE_CONFIRM='I compared these entered values with the quotation.'

def start(playwright,origin,password,kind):
    browser=launch_quotation_browser(playwright);page=browser.new_page()
    errors=[];requests=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.on('request',lambda request:requests.append(request.url) if request.method=='POST' and
        ('/quotation-review' in request.url or '/quotation-comparisons' in request.url) else None)
    sign_in(page,origin,'owner@nexus.local',password)
    documents,dialog=(single_setup if kind=='single' else comparison_setup)(page,origin)
    return browser,page,documents,dialog,errors,requests

def enter_single(dialog,digits):
    western='0123456789'
    def typed(value):return ''.join(digits[western.index(c)] if c in western else '٫' if c=='.' else c for c in value)
    for label,value in [('Line 1 quantity','2'),('Line 1 unit price','10'),('Line 1 stated total','20'),
        ('Stated subtotal','20'),('Entered tax percent','5'),('Stated tax','1'),('Stated grand total','21.00')]:
        dialog.get_by_label(label,exact=True).fill(typed(value))

@pytest.mark.parametrize('digits',['٠١٢٣٤٥٦٧٨٩','۰۱۲۳۴۵۶۷۸۹'])
def test_single_preview_is_explicit_resets_confirmation_and_exports_current_converted_values(workspace,digits):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser,page,document,dialog,errors,requests=start(p,origin,password,'single')
        enter_single(dialog,digits);dialog.get_by_label(SINGLE_CONFIRM,exact=True).check()
        original=dialog.get_by_label('Stated grand total',exact=True).input_value()
        dialog.get_by_label('Quotation preview numeral conversions',exact=True).click()
        expect(dialog.get_by_role('heading',name='Quotation numeral conversion preview',exact=True)).to_be_focused()
        expect(dialog.get_by_label('Stated grand total',exact=True)).to_have_value(original)
        assert requests==[] and ledger.count()==0
        dialog.get_by_label('Quotation apply numeral conversions',exact=True).click()
        expect(dialog.get_by_label('Stated grand total',exact=True)).to_have_value('21.00')
        expect(dialog.get_by_label('Line 1 quantity',exact=True)).to_have_value('2')
        expect(dialog.get_by_label(SINGLE_CONFIRM,exact=True)).not_to_be_checked()
        expect(dialog.get_by_role('button',name='Check entered totals',exact=True)).to_be_disabled()
        dialog.get_by_label(SINGLE_CONFIRM,exact=True).check()
        dialog.get_by_role('button',name='Check entered totals',exact=True).click()
        expect(dialog.get_by_role('heading',name='Arithmetic consistent',exact=True)).to_be_focused()
        with page.expect_download() as pending:
            dialog.get_by_role('button',name='Download private quotation evidence JSON',exact=True).click()
        packet=json.loads(Path(pending.value.path()).read_text(encoding='utf-8'))['payload']
        assert packet['entered_values']['stated_total']=='21.00'
        assert packet['review']['source']['content_hash']==document['content_hash']
        assert packet['review']['values_verified_from_source'] is False and packet['review']['approval_granted'] is False
        assert errors==[] and ledger.count()==0
        browser.close()

def test_conversion_of_first_quote_requires_renewed_common_review_and_preserves_second_quote(workspace):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser,page,documents,dialog,errors,requests=start(p,origin,password,'comparison')
        dialog.get_by_label('First quotation item 1 quantity',exact=True).fill('٢')
        dialog.get_by_label('First quotation stated grand total',exact=True).fill('٢١')
        dialog.get_by_label(CONFIRM,exact=True).check()
        dialog.get_by_label('First quotation preview numeral conversions',exact=True).click()
        expect(dialog.get_by_label('First quotation stated grand total',exact=True)).to_have_value('٢١')
        dialog.get_by_label('First quotation apply numeral conversions',exact=True).click()
        expect(dialog.get_by_label('First quotation stated grand total',exact=True)).to_have_value('21')
        expect(dialog.get_by_label('Second quotation stated grand total',exact=True)).to_have_value('18.90')
        expect(dialog.get_by_label('First quotation source',exact=True)).to_have_value(documents[0]['id'])
        expect(dialog.get_by_label('Second quotation source',exact=True)).to_have_value(documents[1]['id'])
        expect(dialog.get_by_label(CONFIRM,exact=True)).not_to_be_checked()
        expect(dialog.get_by_role('button',name='Compare entered quotations',exact=True)).to_be_disabled()
        assert requests==[]
        dialog.get_by_label(CONFIRM,exact=True).check()
        dialog.get_by_role('button',name='Compare entered quotations',exact=True).click()
        expect(dialog.get_by_role('heading',name='Price comparison ready',exact=True)).to_be_focused()
        expect(dialog.get_by_role('cell',name='-2.10',exact=True)).to_be_visible()
        assert errors==[] and ledger.count()==0
        browser.close()

@pytest.mark.parametrize('kind',['single','comparison'])
def test_grouped_value_refuses_preview_without_partial_conversion_or_requests(workspace,kind):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser,page,_,dialog,errors,requests=start(p,origin,password,kind)
        prefix='Line 1' if kind=='single' else 'First quotation item 1'
        label='Quotation' if kind=='single' else 'First quotation'
        dialog.get_by_label(prefix+' quantity',exact=True).fill('٢')
        dialog.get_by_label(prefix+' unit price',exact=True).fill('١٬٠٠٠')
        dialog.get_by_label(label+' preview numeral conversions',exact=True).click()
        expect(dialog.get_by_role('alert')).to_contain_text('Line 1 unit price needs manual editing')
        expect(dialog.get_by_label(prefix+' quantity',exact=True)).to_have_value('٢')
        expect(dialog.get_by_label(prefix+' unit price',exact=True)).to_have_value('١٬٠٠٠')
        expect(dialog.get_by_label(label+' apply numeral conversions',exact=True)).to_have_count(0)
        assert requests==[] and errors==[] and ledger.count()==0
        browser.close()

def test_editing_or_reopening_comparison_discards_the_numeral_preview_at_narrow_width(workspace):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser,page,documents,dialog,errors,requests=start(p,origin,password,'comparison')
        dialog.get_by_label('First quotation item 1 quantity',exact=True).fill('٢')
        page.set_viewport_size({'width':320,'height':900})
        dialog.get_by_label('First quotation preview numeral conversions',exact=True).click()
        expect(dialog.get_by_label('First quotation apply numeral conversions',exact=True)).to_be_visible()
        assert dialog.evaluate('el => el.scrollWidth <= el.clientWidth + 1')
        dialog.get_by_label('First quotation item 1 quantity',exact=True).fill('٣')
        expect(dialog.get_by_label('First quotation apply numeral conversions',exact=True)).to_have_count(0)
        page.keyboard.press('Escape')
        page.get_by_role('button',name='Compare two quotations',exact=True).click()
        fresh=page.get_by_role('dialog',name='Compare two quotation sources',exact=True)
        expect(fresh.get_by_label('First quotation source',exact=True)).to_have_value(documents[0]['id'])
        expect(fresh.get_by_label('First quotation item 1 quantity',exact=True)).to_have_value('')
        expect(fresh.get_by_label('First quotation apply numeral conversions',exact=True)).to_have_count(0)
        assert requests==[] and errors==[] and ledger.count()==0
        browser.close()
