"""Selected supplier references stay readable without opening the native select."""
import os
import pytest
from playwright.sync_api import expect, sync_playwright
from test_governed_purchase import workspace, sign_in, capture_evidence
from test_governed_purchase import test_independently_approved_purchase_reaches_verified_execution as exercise_purchase


@pytest.mark.parametrize('appearance',['light','dark'])
@pytest.mark.parametrize('width',[320,390,650,1440])
def test_purchase_supplier_value_fits_and_keyboard_selection_is_preserved(workspace,appearance,width,record_testsuite_property):
    origin,password,ledger,stop_worker,_=workspace;stop_worker()
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page(viewport={'width':width,'height':900});errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.add_init_script(f"localStorage.setItem('nexus.appearance', '{appearance}')")
        sign_in(page,origin,'owner@nexus.local',password)
        page.get_by_role('button',name='Run governed action',exact=True).click()
        dialog=page.get_by_role('dialog',name='Run a governed action',exact=True)
        dialog.locator('select[name="tool"]').select_option(label='Purchase requests')
        supplier=dialog.get_by_role('combobox',name='Synthetic supplier',exact=True)
        expect(supplier).to_have_value('SUP-DEMO-104')
        supplier.focus();page.keyboard.press('ArrowDown')
        expect(supplier).to_have_value('SUP-DEMO-205')
        page.keyboard.press('ArrowUp')
        expect(supplier).to_have_value('SUP-DEMO-104')
        metrics=supplier.evaluate(r"""el => {
          const style=getComputedStyle(el), canvas=document.createElement('canvas');
          const context=canvas.getContext('2d');context.font=style.font;
          const padding=parseFloat(style.paddingLeft)+parseFloat(style.paddingRight);
          // Native arrow sizing is platform-dependent; reserve two em beyond CSS padding.
          const arrowAllowance=2*parseFloat(style.fontSize);
          const options=[...el.options].map(option=>({text:option.text,textWidth:context.measureText(option.text).width}));
          return {controlWidth:el.clientWidth,padding,arrowAllowance,
            availableTextWidth:el.clientWidth-padding-arrowAllowance,options};
        }""")
        record_testsuite_property(f'purchase_supplier_value.{appearance}.{width}',str(metrics))
        assert all(option['textWidth']<=metrics['availableTextWidth'] for option in metrics['options']),metrics
        assert dialog.evaluate('el=>el.scrollWidth<=el.clientWidth+1')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        capture_evidence(page,f'purchase-value-{appearance}-{width}.png')
        assert not errors and ledger.count()==0
        browser.close()


def test_narrow_purchase_preserves_independent_review_and_execution(workspace,record_testsuite_property):
    exercise_purchase(workspace,record_testsuite_property,'normal','Verified',
                      viewport_width=390,evidence_prefix='narrow-')
    record_testsuite_property('flagship.narrow_requester_and_reviewer_width',390)
