"""Bounded keyboard/semantic checks; not an actual screen-reader acceptance run."""
import os
from playwright.sync_api import expect, sync_playwright
from test_governed_purchase import workspace, sign_in, capture_evidence


def test_keyboard_navigation_dialog_focus_and_narrow_review_entry(workspace, record_testsuite_property):
    origin,password,ledger,stop_worker,_=workspace;stop_worker()
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page(viewport={'width':1440,'height':1000});errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        sign_in(page,origin,'owner@nexus.local',password)
        page.reload()
        expect(page.get_by_role('button',name='Search workspace navigation',exact=True)).to_be_visible()
        page.keyboard.press('Tab')
        expect(page.get_by_role('link',name='Skip to workspace content',exact=True)).to_be_focused()
        page.keyboard.press('Enter')
        expect(page.locator('#workspace-content')).to_be_focused()
        jump=page.get_by_role('button',name='Search workspace navigation',exact=True)
        jump.focus();page.keyboard.press('Enter')
        dialog=page.get_by_role('dialog',name='Jump to a workspace view',exact=True)
        expect(dialog).to_be_visible()
        expect(page.get_by_role('textbox',name='Find a workspace view',exact=True)).to_be_focused()
        page.keyboard.press('Shift+Tab')
        expect(dialog.get_by_role('button',name='Close dialog',exact=True)).to_be_focused()
        page.keyboard.press('Escape')
        expect(dialog).to_have_count(0)
        expect(jump).to_be_focused()
        page.set_viewport_size({'width':390,'height':844})
        menu=page.get_by_role('button',name='Open navigation',exact=True)
        menu.focus();page.keyboard.press('Enter')
        expect(page.locator('.sidebar')).to_have_class('sidebar open')
        review=page.get_by_role('link',name='Human approvals',exact=True)
        review.focus();page.keyboard.press('Enter')
        expect(page.get_by_role('heading',name='Human approvals',exact=True)).to_be_visible()
        expect(page.locator('.sidebar')).to_have_class('sidebar ')
        expect(page.locator('#workspace-content')).to_be_focused()
        expect(page.locator('.sidebar')).not_to_be_in_viewport()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        capture_evidence(page,'candidate-keyboard-mobile.png')
        assert not errors and ledger.count()==0
        record_testsuite_property('candidate.keyboard_skip_dialog_escape_and_narrow_nav',True)
        record_testsuite_property('candidate.actual_screen_reader_run',False)
        browser.close()
