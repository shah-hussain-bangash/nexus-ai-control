"""Sticky evidence headers remain opaque and readable over scrolled content."""
import os
import httpx
import pytest
from playwright.sync_api import expect, sync_playwright
from test_governed_purchase import workspace, sign_in, capture_evidence


@pytest.mark.parametrize('appearance',['light','dark'])
@pytest.mark.parametrize('width',[1440,390])
def test_scrolled_evidence_header_is_opaque_readable_and_keyboard_closable(workspace,appearance,width,record_testsuite_property):
    origin,password,ledger,stop_worker,_=workspace;stop_worker()
    with httpx.Client(base_url=origin,trust_env=False,timeout=10) as client:
        assert client.post('/auth/local/login',json={'email':'owner@nexus.local','password':password}).status_code==200
        csrf=client.get('/v1/me').json()['csrf']
        agent=next(r for r in client.get('/v1/agents').json() if r['name']=='Procurement Atlas')
        tool=next(r for r in client.get('/v1/tools').json() if r['kind']=='purchase')
        action=client.post('/v1/console/actions',headers={'X-CSRF-Token':csrf,'Idempotency-Key':'dialog-header-source'},json={
            'agent_id':agent['id'],'tool_id':tool['id'],'request':{'action':'purchase:create','resource':'purchase_requests',
            'arguments':{'supplier_id':'SUP-DEMO-104','amount':'50000.00','currency':'USD','purpose':'Synthetic evidence header check'},'simulation':'normal'}})
        assert action.status_code==202 and action.json()['status']=='denied'
        reference='ACT-'+action.json()['id'][:8].upper()
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page(viewport={'width':width,'height':650});errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.add_init_script(f"localStorage.setItem('nexus.appearance', '{appearance}')")
        sign_in(page,origin,'owner@nexus.local',password)
        # Use actual navigation and persisted history; no fabricated dialog DOM.
        if width==390:page.get_by_role('button',name='Open navigation',exact=True).click()
        page.get_by_role('link',name='Execution ledger',exact=True).click()
        expect(page.locator('#workspace-content')).to_be_focused()
        row=page.get_by_role('row').filter(has_text=reference)
        expect(row).to_be_visible();row.focus();page.keyboard.press('Enter')
        dialog=page.get_by_role('dialog',name='Action evidence',exact=True)
        expect(dialog).to_be_visible()
        header=dialog.locator('.dialog-head');initial=header.bounding_box()
        assert dialog.evaluate('(el)=>el.scrollHeight > el.clientHeight')
        dialog.evaluate('(el)=>{el.scrollTop=el.scrollHeight}')
        expect(header.get_by_role('heading',name='Action evidence',exact=True)).to_be_visible()
        metrics=header.evaluate("""el => {
          const rgb = value => value.match(/[\\d.]+/g).map(Number);
          const lum = color => {
            const c = rgb(color).slice(0,3).map(v => {v/=255;return v<=0.04045?v/12.92:((v+0.055)/1.055)**2.4});
            return .2126*c[0]+.7152*c[1]+.0722*c[2];
          };
          const background=getComputedStyle(el).backgroundColor;
          const ratio = node => {const a=lum(background),b=lum(getComputedStyle(node).color);return (Math.max(a,b)+.05)/(Math.min(a,b)+.05)};
          const color=rgb(background);
          return {alpha:color.length===4?color[3]:1,title:ratio(el.querySelector('h2')),eyebrow:ratio(el.querySelector('.eyebrow')),close:ratio(el.querySelector('button'))};
        }""")
        assert metrics['alpha']==1,'Sticky header must cover the content scrolling beneath it'
        assert min(metrics['title'],metrics['eyebrow'])>=4.5
        assert metrics['close']>=3
        assert abs(header.bounding_box()['y']-initial['y'])<2
        assert dialog.evaluate('(el)=>el.scrollTop > 0')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        capture_evidence(page,f'dialog-header-{appearance}-{width}.png')
        close=header.get_by_role('button',name='Close dialog',exact=True)
        close.focus();page.keyboard.press('Enter')
        expect(dialog).to_have_count(0);expect(row).to_be_focused()
        assert not errors and ledger.count()==0
        record_testsuite_property(f'dialog_header.{appearance}.{width}',str(metrics))
        browser.close()
