"""Configuration summaries distinguish unavailable, cached and loaded observations."""
import json
import os

from playwright.sync_api import expect, sync_playwright
from test_governed_purchase import workspace, sign_in, capture_evidence


def test_configuration_and_pending_summary_do_not_invent_unread_values(workspace, record_testsuite_property):
    origin,password,ledger,stop_worker,_=workspace;stop_worker()
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page(viewport={'width':1440,'height':1000});errors=[];observed={}
        page.on('pageerror',lambda error:errors.append(str(error)))
        fail=True;omit_optional=False
        def source(route):
            key=route.request.url.rsplit('/',1)[-1]
            if fail:
                route.fulfill(status=503,content_type='application/json',body='{"error":{"code":"SYNTHETIC_READ_OUTAGE"}}')
                return
            response=route.fetch();data=response.json();observed[key]=data
            if key=='settings' and omit_optional:data={'policy_engine':data['policy_engine']}
            if key=='operations':data={**data,'expired_sessions':7,'expired_exports':9}
            route.fulfill(response=response,body=json.dumps(data))
        for key in ['settings','operations','overview']:page.route('**/v1/'+key,source)
        sign_in(page,origin,'owner@nexus.local',password)
        expect(page.get_by_role('alert')).to_contain_text('Workspace settings')
        expect(page.locator('.protected')).to_contain_text('Policy configuration unavailable')
        expect(page.locator('.protected .status-dot')).to_have_count(0)
        expect(page.get_by_role('button',name='Pending approvals count unavailable',exact=True)).to_be_visible()
        page.get_by_role('link',name='Workspace settings',exact=True).click()
        controls=page.locator('.settings-card').filter(has=page.get_by_role('heading',name='Environment & controls',exact=True))
        expect(controls.locator('dl')).to_have_count(0)
        expect(controls).to_contain_text('Configuration values have not loaded.')
        expect(page.get_by_text('Workspace settings unavailable. Refresh workspace to retry.',exact=True)).to_be_visible()
        capture_evidence(page,'configuration-unavailable.png')
        capture_evidence(page.locator('.settings-grid'),'configuration-summary-unavailable.png')
        page.get_by_role('link',name='Release readiness',exact=True).click()
        page.get_by_role('tab',name='Runtime signals',exact=True).click()
        expect(page.get_by_text('Operations summary unavailable. Refresh workspace to retry.',exact=True)).to_be_visible()
        expect(page.locator('.maintenance-card')).to_have_count(0)
        fail=False
        page.get_by_role('button',name='Refresh workspace',exact=True).click()
        expect(page.get_by_role('alert')).to_have_count(0)
        expect(page.locator('.maintenance-card')).to_contain_text('7 expired sessions')
        expect(page.locator('.maintenance-card')).to_contain_text('9 expired exports')
        page.get_by_role('link',name='Workspace settings',exact=True).click()
        expect(controls.locator('dl')).to_have_count(1)
        schema=controls.locator('dl > div').filter(has=page.get_by_text('Schema version',exact=True)).locator('dd')
        sso=controls.locator('dl > div').filter(has=page.get_by_text('SSO',exact=True)).locator('dd')
        expect(schema).to_have_text(str(observed['settings']['identity']['schema_version']))
        expect(sso).to_have_text('Configured' if observed['settings']['identity']['sso_configured'] else 'Not configured')
        fail=True
        page.get_by_role('button',name='Refresh workspace',exact=True).click()
        expect(page.get_by_text('Last loaded workspace settings; refresh failed.',exact=True)).to_be_visible()
        expect(page.locator('.protected')).to_contain_text('Policy configuration cached')
        pending=observed['overview']['pending']
        expect(page.get_by_role('button',name=f'{pending} pending approvals (last loaded; refresh failed)',exact=True)).to_be_visible()
        expect(schema).to_have_text(str(observed['settings']['identity']['schema_version']))
        capture_evidence(page,'configuration-cached.png')
        page.get_by_role('link',name='Release readiness',exact=True).click()
        expect(page.get_by_text('Last loaded operations summary; refresh failed.',exact=True)).to_be_visible()
        expect(page.locator('.maintenance-card')).to_contain_text('7 expired sessions')
        capture_evidence(page,'operations-cached.png')
        capture_evidence(page.locator('.maintenance-card'),'operations-cached-counts.png')
        fail=False;omit_optional=True
        page.get_by_role('button',name='Refresh workspace',exact=True).click()
        expect(page.get_by_role('alert')).to_have_count(0)
        page.get_by_role('link',name='Workspace settings',exact=True).click()
        for name in ['Runtime','Database','SSO','Schema version']:
            row=controls.locator('dl > div').filter(has=page.get_by_text(name,exact=True))
            expect(row.locator('dd')).to_have_text('Unavailable')
        expect(page.get_by_text('Last loaded workspace settings; refresh failed.',exact=True)).to_have_count(0)
        expect(page.get_by_role('button',name=f'{pending} pending approvals',exact=True)).to_be_visible()
        capture_evidence(page,'configuration-missing-fields.png')
        capture_evidence(page.locator('.settings-grid'),'configuration-summary-missing-fields.png')
        assert not errors and ledger.count()==0
        record_testsuite_property('configuration.unread_cached_recovery_and_missing_fields',True)
        record_testsuite_property('configuration.actual_fixture_schema',observed['settings']['identity']['schema_version'])
        record_testsuite_property('configuration.synthetic_downstream_effects',ledger.count())
        browser.close()
