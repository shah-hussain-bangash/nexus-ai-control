"""Purchase form labels remain readable on the actual dialog background."""
import os
import pytest
from playwright.sync_api import expect, sync_playwright
from test_governed_purchase import workspace, sign_in, capture_evidence


@pytest.mark.parametrize('appearance',['light','dark'])
@pytest.mark.parametrize('width',[1440,390])
def test_purchase_field_labels_have_text_contrast(workspace,appearance,width,record_testsuite_property):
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
        expect(dialog.locator('input[name="purpose"]')).to_be_visible()
        metrics=dialog.evaluate(r"""el => {
          const rgb=value=>value.match(/[\d.]+/g).map(Number);
          const lum=color=>{const c=rgb(color).slice(0,3).map(v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4});return .2126*c[0]+.7152*c[1]+.0722*c[2]};
          const a=lum(getComputedStyle(el).backgroundColor);
          return [...el.querySelectorAll('.field > span, details.simulation > summary')].map(node=>{
            const b=lum(getComputedStyle(node).color);
            return {label:node.textContent,ratio:(Math.max(a,b)+.05)/(Math.min(a,b)+.05)};
          });
        }""")
        assert len(metrics)>=6
        assert any('Synthetic failure scenario' in m['label'] for m in metrics)
        record_testsuite_property(f'purchase_labels.{appearance}.{width}',str(metrics))
        assert min(m['ratio'] for m in metrics)>=4.5,metrics
        assert dialog.evaluate('(el)=>el.scrollWidth<=el.clientWidth+1')
        capture_evidence(page,f'purchase-labels-{appearance}-{width}.png')
        assert not errors and ledger.count()==0
        browser.close()
