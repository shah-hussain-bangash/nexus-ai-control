"""Built console version and correctly scoped overview snapshot metadata."""
import json
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from test_governed_purchase import workspace, sign_in, capture_evidence


def test_footer_uses_build_version_and_scoped_valid_snapshot(workspace, record_testsuite_property):
    origin, password, ledger, stop_worker, _ = workspace
    stop_worker()
    version = json.loads((Path(__file__).resolve().parents[2]/'frontend/package.json').read_text())['version']
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page(viewport={'width':1440,'height':1000});errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        fixed=1796644800
        state={'updated':fixed}
        def overview(route):
            response=route.fetch();data=response.json()
            if state['updated'] is None:data.pop('updated')
            else:data['updated']=state['updated']
            route.fulfill(response=response,body=json.dumps(data))
        page.route('**/v1/overview',overview)
        sign_in(page,origin,'owner@nexus.local',password)
        footer=page.locator('.content-footer')
        expect(footer.get_by_text('Console v'+version,exact=True)).to_be_visible()
        expect(footer.locator('time')).to_have_attribute('datetime','2026-12-07T12:00:00.000Z')
        expected=page.evaluate('(value)=>new Date(value*1000).toLocaleString()',fixed)
        expect(footer.locator('time')).to_have_text(expected)
        expect(footer).to_contain_text('Overview snapshot')
        expect(footer).not_to_contain_text('Engineering workspace v0.16.0')
        footer.scroll_into_view_if_needed();capture_evidence(page,'footer-version-snapshot.png')
        page.get_by_role('link',name='Execution ledger',exact=True).click()
        expect(footer).to_contain_text('Overview snapshot')
        expect(footer.locator('time')).to_have_text(expected)
        page.set_viewport_size({'width':390,'height':844})
        expect(page.locator('.sidebar')).not_to_be_in_viewport()
        footer.scroll_into_view_if_needed()
        expect(footer.get_by_text('Console v'+version,exact=True)).to_be_visible()
        expect(footer.locator('time')).to_be_visible()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        capture_evidence(page,'footer-mobile.png')
        page.set_viewport_size({'width':1440,'height':1000})
        for invalid in [None,'not-a-timestamp',1e100]:
            state['updated']=invalid
            with page.expect_response(lambda response:response.url.endswith('/v1/overview')) as unavailable:
                page.get_by_role('button',name='Refresh workspace',exact=True).click()
            body=unavailable.value.json()
            if invalid is None:assert 'updated' not in body
            else:assert body['updated']==invalid
            expect(footer).to_contain_text('Overview snapshot unavailable')
            expect(footer.locator('time')).to_have_count(0)
            footer.scroll_into_view_if_needed();capture_evidence(page,'footer-unavailable.png')
            # Each invalid payload must cause its own visible valid -> unavailable
            # transition, rather than passing against the previous error state.
            state['updated']=fixed
            with page.expect_response(lambda response:response.url.endswith('/v1/overview')):
                page.get_by_role('button',name='Refresh workspace',exact=True).click()
            expect(footer.locator('time')).to_have_attribute('datetime','2026-12-07T12:00:00.000Z')
        state['updated']=None
        with page.expect_response(lambda response:response.url.endswith('/v1/overview')):
            page.get_by_role('button',name='Refresh workspace',exact=True).click()
        expect(footer.locator('time')).to_have_count(0)
        page.unroute('**/v1/overview',overview)
        with page.expect_response(lambda response:response.url.endswith('/v1/overview')) as recovered:
            page.get_by_role('button',name='Refresh workspace',exact=True).click()
        assert isinstance(recovered.value.json()['updated'],(int,float))
        expect(footer.locator('time')).to_have_count(1)
        assert not errors and ledger.count()==0
        record_testsuite_property('footer.version',version)
        record_testsuite_property('footer.snapshot_scope','overview response, not every view')
        record_testsuite_property('footer.synthetic_downstream_effects',ledger.count())
        browser.close()
