"""Keyboard behavior in real quotation dialogs; no assistive-technology acceptance claim."""
import os
import time
import pytest
from playwright.sync_api import expect, sync_playwright
from test_governed_purchase import workspace, sign_in
from test_quotation_review import setup as single_setup
from test_quotation_comparison import setup as comparison_setup, CONFIRM

def browser_page(playwright,origin,password):
    browser=playwright.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
    page=browser.new_page();errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
    sign_in(page,origin,'owner@nexus.local',password)
    return browser,page,errors

def check_result_focus(page,heading):
    expect(heading).to_be_focused()
    description=heading.get_attribute('aria-describedby')
    assert description
    boundary=page.locator('[id="'+description+'"]')
    expect(boundary).to_be_visible()
    assert 'approval' in boundary.inner_text() and 'purchase' in boundary.inner_text()
    assert heading.evaluate("el => getComputedStyle(el).outlineStyle")!='none'
    assert heading.evaluate("el => getComputedStyle(el).outlineWidth")!='0px'
    page.keyboard.press('Tab')
    assert heading.evaluate("el => el.closest('dialog').contains(document.activeElement)")

@pytest.mark.parametrize('total,title',[('21','Arithmetic consistent'),('22','Differences found')])
def test_keyboard_submission_focuses_single_quote_outcome_and_boundary(workspace,total,title):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser,page,errors=browser_page(p,origin,password)
        _,dialog=single_setup(page,origin)
        dialog.get_by_label('Stated grand total',exact=True).fill(total)
        dialog.get_by_label('I compared these entered values with the quotation.',exact=True).check()
        submit=dialog.get_by_role('button',name='Check entered totals',exact=True)
        submit.focus();page.keyboard.press('Enter')
        check_result_focus(page,dialog.get_by_role('heading',name=title,exact=True))
        expect(dialog.get_by_role('region',name='Quotation arithmetic amounts',exact=True)).to_be_focused()
        page.keyboard.press('Tab')
        expect(dialog.get_by_role('button',name='Download private quotation evidence JSON',exact=True)).to_be_focused()
        assert ledger.count()==0 and errors==[]
        browser.close()

@pytest.mark.parametrize('currency,title',[
    ('AED','Price comparison ready'),('USD','Quotations need scope or arithmetic review')])
def test_keyboard_submission_focuses_comparison_outcome_and_boundary(workspace,currency,title):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser,page,errors=browser_page(p,origin,password)
        _,dialog=comparison_setup(page,origin)
        dialog.get_by_label('Second quotation currency',exact=True).select_option(currency)
        dialog.get_by_label(CONFIRM,exact=True).check()
        submit=dialog.get_by_role('button',name='Compare entered quotations',exact=True)
        submit.focus();page.keyboard.press('Enter')
        check_result_focus(page,dialog.get_by_role('heading',name=title,exact=True))
        assert ledger.count()==0 and errors==[]
        browser.close()

@pytest.mark.parametrize('kind',['single','comparison'])
def test_native_dialog_tab_boundaries_escape_and_return_to_trigger(workspace,kind):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser,page,errors=browser_page(p,origin,password)
        _,dialog=(single_setup if kind=='single' else comparison_setup)(page,origin)
        close=dialog.get_by_role('button',name='Close runtime dialog',exact=True)
        close.focus()
        page.keyboard.press('Shift+Tab')
        assert dialog.evaluate("el => el.contains(document.activeElement)")
        page.keyboard.press('Tab')
        expect(close).to_be_focused()
        page.keyboard.press('Tab')
        assert dialog.evaluate("el => el.contains(document.activeElement)")
        page.keyboard.press('Escape')
        expect(dialog).to_have_count(0)
        trigger='Check quotation arithmetic' if kind=='single' else 'Compare two quotations'
        expect(page.get_by_role('button',name=trigger,exact=True)).to_be_focused()
        assert ledger.count()==0 and errors==[]
        browser.close()

@pytest.mark.parametrize('kind',['single','comparison'])
def test_late_response_after_escape_cannot_steal_restored_focus(workspace,kind):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser,page,errors=browser_page(p,origin,password)
        _,dialog=(single_setup if kind=='single' else comparison_setup)(page,origin)
        held={}
        def hold(route):
            held['response']=route.fetch();held['route']=route
        route='**/quotation-review' if kind=='single' else '**/v1/quotation-comparisons'
        page.route(route,hold,times=1)
        submit='Check entered totals' if kind=='single' else 'Compare entered quotations'
        dialog.get_by_role('button',name=submit,exact=True).focus();page.keyboard.press('Enter')
        deadline=time.monotonic()+10
        while 'route' not in held and time.monotonic()<deadline:page.wait_for_timeout(25)
        assert 'route' in held and held['response'].status==200
        page.keyboard.press('Escape')
        expect(dialog).to_have_count(0)
        trigger=page.get_by_role('button',name='Check quotation arithmetic' if kind=='single' else 'Compare two quotations',exact=True)
        expect(trigger).to_be_focused()
        held['route'].fulfill(response=held['response'])
        page.wait_for_timeout(250)
        expect(trigger).to_be_focused()
        expect(page.get_by_role('dialog')).to_have_count(0)
        assert ledger.count()==0 and errors==[]
        browser.close()
