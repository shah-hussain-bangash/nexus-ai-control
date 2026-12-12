"""Default procurement checkbox reflow/keyboard regression, not full accessibility."""
import json
import os
import pytest
from playwright.sync_api import expect,sync_playwright
from test_governed_purchase import workspace,sign_in,capture_evidence


@pytest.mark.parametrize('theme',['light','dark'])
@pytest.mark.parametrize('width',[320,390])
def test_supplier_condition_checkbox_reflows_and_toggles_by_keyboard(workspace,width,theme,record_testsuite_property):
    origin,password,ledger,stop_worker,_=workspace;stop_worker()
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page(viewport={'width':width,'height':800});page.add_init_script("localStorage.setItem('nexus.appearance','"+theme+"')")
        errors=[];admissions=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda request:admissions.append(request.url) if request.method=='POST' and request.url==origin+'/v1/agent-runs' else None)
        sign_in(page,origin,'owner@nexus.local',password)
        menu=page.get_by_role('button',name='Open navigation',exact=True)
        if menu.is_visible():menu.click()
        page.get_by_role('link',name='Agent execution',exact=True).click();expect(page.locator('#workspace-content')).to_be_focused()
        trigger=page.get_by_role('button',name='Start durable run',exact=True);trigger.focus();page.keyboard.press('Enter')
        dialog=page.get_by_role('dialog',name='Start a persisted agent run',exact=True);dialog.get_by_role('combobox',name='Workflow',exact=True).select_option('procurement')
        checkbox=dialog.get_by_role('checkbox',name='Continue only for listed suppliers',exact=True);expect(checkbox).not_to_be_checked()
        def reflow():
            result=dialog.locator('form').evaluate("""el=>({clientWidth:el.clientWidth,scrollWidth:el.scrollWidth,documentWidth:document.documentElement.scrollWidth,viewport:innerWidth})""")
            assert result['scrollWidth']<=result['clientWidth']+1 and result['documentWidth']<=result['viewport']+1,result
            return result
        unchecked=reflow();checkbox.focus();page.keyboard.press('Space');expect(checkbox).to_be_checked()
        allowlist=dialog.get_by_label('Allowed supplier references (comma separated)',exact=True);expect(allowlist).to_be_visible();checked=reflow()
        expect(checkbox).to_be_focused();page.keyboard.press('Space');expect(checkbox).not_to_be_checked();expect(allowlist).to_have_count(0)
        final=reflow();capture_evidence(page,f'condition-checkbox-{width}-{theme}.png')
        page.keyboard.press('Escape');expect(dialog).to_have_count(0);expect(trigger).to_be_focused()
        assert not errors and not admissions and ledger.count()==0
        record_testsuite_property('procurement.condition_checkbox.'+str(width)+'.'+theme,json.dumps({'width':width,'theme':theme,'unchecked':unchecked,'checked':checked,'final':final,'keyboard_space_toggled_both_states':True,'escape_restored_trigger':True,'new_run_admissions':0,'business_calls':0,'page_errors':errors,'scope':'Default condition checkbox at320/390 CSS px, native role/name and keyboard toggle plus bounded form reflow. No actual zoom/device/screen-reader/full accessibility acceptance.'},sort_keys=True))
        browser.close()
