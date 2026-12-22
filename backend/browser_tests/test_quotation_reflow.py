"""Narrow quotation dialogs keep wide amounts inside named keyboard-scroll regions."""
import os
import pytest
from playwright.sync_api import expect, sync_playwright
from test_governed_purchase import workspace, sign_in
from test_quotation_review import setup as single_setup
from test_quotation_comparison import setup as comparison_setup, CONFIRM

FIRST='Quotation '+'عرض'*22

def assert_dialog_width(dialog):
    assert dialog.evaluate('el => el.scrollWidth <= el.clientWidth + 1')
    assert dialog.evaluate("""el => {
        const bounds=el.getBoundingClientRect();
        return Array.from(el.querySelectorAll('input,select,button')).filter(control => control.getClientRects().length)
            .every(control => { const r=control.getBoundingClientRect();
                return r.left >= bounds.left-1 && r.right <= bounds.right+1; });
    }""")

@pytest.mark.parametrize('width',[320,640])
@pytest.mark.parametrize('kind',['single','comparison','incompatible'])
def test_narrow_dialog_keeps_controls_inside_and_amounts_keyboard_scrollable(workspace,width,kind):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page(viewport={'width':1280,'height':900})
        errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
        sign_in(page,origin,'owner@nexus.local',password)
        _,dialog=(single_setup if kind=='single' else comparison_setup)(page,origin)
        if kind=='single':
            dialog.get_by_label('Line 1 description',exact=True).fill('مضخة'*24)
            dialog.get_by_label('I compared these entered values with the quotation.',exact=True).check()
        else:
            dialog.get_by_label('First quotation label',exact=True).fill(FIRST)
            dialog.get_by_label('Item 1 reference',exact=True).fill('حساس'*16)
            if kind=='incompatible':dialog.get_by_label('Second quotation currency',exact=True).select_option('USD')
            dialog.get_by_label(CONFIRM,exact=True).check()
        dialog.locator('summary').first.click()
        page.set_viewport_size({'width':width,'height':900})
        assert_dialog_width(dialog)
        submit='Check entered totals' if kind=='single' else 'Compare entered quotations'
        dialog.get_by_role('button',name=submit,exact=True).click()
        title=('Arithmetic consistent' if kind=='single' else
               'Quotations need scope or arithmetic review' if kind=='incompatible' else 'Price comparison ready')
        expect(dialog.get_by_role('heading',name=title,exact=True)).to_be_focused()
        if kind=='incompatible':
            dialog.get_by_text(FIRST+' arithmetic · AED',exact=True).click()
        name=('Quotation arithmetic amounts' if kind=='single' else
              FIRST+' arithmetic amounts' if kind=='incompatible' else 'Quotation comparison amounts')
        region=dialog.get_by_role('region',name=name,exact=True)
        expect(region).to_be_visible()
        assert_dialog_width(dialog)
        region.focus()
        expect(region).to_be_focused()
        assert region.evaluate("el => getComputedStyle(el).outlineStyle")!='none'
        assert region.evaluate("el => getComputedStyle(el).outlineWidth")!='0px'
        assert region.get_by_role('columnheader').count()==4
        assert region.get_by_role('rowheader').count()>=4
        if width==320:
            assert region.evaluate('el => el.scrollWidth > el.clientWidth')
            page.keyboard.press('ArrowRight')
            page.wait_for_function('el => el.scrollLeft > 0',arg=region.element_handle(),timeout=3000)
        page.keyboard.press('Tab')
        assert dialog.evaluate('el => el.contains(document.activeElement)')
        page.keyboard.press('Escape')
        expect(dialog).to_have_count(0)
        trigger='Check quotation arithmetic' if kind=='single' else 'Compare two quotations'
        expect(page.get_by_role('button',name=trigger,exact=True)).to_be_focused()
        assert errors==[] and ledger.count()==0
        browser.close()
