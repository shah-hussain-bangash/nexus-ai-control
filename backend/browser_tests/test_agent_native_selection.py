"""Native agent selection must preserve deliberate empty/keyboard choices."""
import json
import os

import pytest
from playwright.sync_api import expect,sync_playwright
from test_governed_purchase import workspace,sign_in,capture_evidence


@pytest.mark.parametrize('theme',['light','dark'])
@pytest.mark.parametrize('width',[320,1440])
def test_agent_default_does_not_replace_keyboard_placeholder(workspace,width,theme,record_testsuite_property):
    origin,password,ledger,stop_worker,_=workspace;stop_worker()
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page(viewport={'width':width,'height':1000});page.add_init_script("localStorage.setItem('nexus.appearance','"+theme+"')")
        admissions=[];errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda q:admissions.append(q.url) if q.method=='POST' and q.url==origin+'/v1/agent-runs' else None)
        sign_in(page,origin,'owner@nexus.local',password)
        menu=page.get_by_role('button',name='Open navigation',exact=True)
        if menu.is_visible():menu.click()
        page.get_by_role('link',name='Agent execution',exact=True).click();page.get_by_role('button',name='Start durable run',exact=True).click()
        dialog=page.get_by_role('dialog',name='Start a persisted agent run',exact=True);agent=dialog.get_by_role('combobox',name='Active requesting agent',exact=True)
        expect(agent.get_by_role('option',name='Procurement Atlas',exact=True)).to_have_count(1);expect(agent).not_to_have_value('')
        options=agent.locator('option').evaluate_all('xs=>xs.map(x=>({label:x.textContent,value:x.value}))');assert len(options)>=3 and options[0]['value']==''
        def frames():agent.evaluate('el=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true))))')
        agent.focus();page.keyboard.press('Home');frames();expect(agent).to_have_value('');assert agent.evaluate('el=>el.validity.valueMissing')
        page.keyboard.press('ArrowDown');frames();expect(agent).to_have_value(options[1]['value'])
        page.keyboard.press('End');frames();expect(agent).to_have_value(options[-1]['value'])
        page.keyboard.press('Home');frames();expect(agent).to_have_value('');page.keyboard.press('ArrowUp');frames();expect(agent).to_have_value('')
        submit=dialog.get_by_role('button',name='Create and queue run',exact=True)
        for _ in range(40):
            if submit.evaluate('el=>el===document.activeElement'):break
            page.keyboard.press('Tab')
        else:raise AssertionError('Keyboard did not reach submit')
        page.keyboard.press('Enter');expect(agent).to_be_focused();expect(agent).to_have_value('');assert agent.evaluate('el=>el.validity.valueMissing')
        capture_evidence(page,f'agent-selection-{width}-{theme}.png');assert not admissions and not errors and ledger.count()==0
        record_testsuite_property(f'agent_native_selection.{width}.{theme}',json.dumps({'width':width,'height':1000,'theme':theme,'initial_default_present':True,'home_preserves_empty':True,'arrow_down_selects_first_option':True,'end_selects_last_option':True,'arrow_up_preserves_empty_at_start':True,'required_validation_blocks_empty_submission':True,'new_run_admissions':0,'business_calls':0,'page_errors':errors,'browser_version':browser.version,'scope':'Control regression with existing sign-in/navigation/initial-focus helpers, native keyboard selection and two-frame observations; not a fully keyboard-only route, human/screen-reader/native-picker or independent accessibility acceptance.'},sort_keys=True));browser.close()
