"""Lost admission acknowledgement recovers the same persisted request, not a new purchase."""
import os
import httpx
import pytest
from playwright.sync_api import expect, sync_playwright
from test_governed_purchase import workspace, sign_in, capture_evidence


@pytest.mark.parametrize('width',[1440,390])
def test_unchanged_purchase_retry_recovers_after_response_loss(workspace,width,record_testsuite_property):
    origin,password,ledger,stop_worker,_=workspace;stop_worker()
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page(viewport={'width':width,'height':900});errors=[];sent=[];saved=[];held=[]
        hold_refresh=False
        page.on('pageerror',lambda error:errors.append(str(error)))
        def admission(route):
            nonlocal hold_refresh
            sent.append({'key':route.request.headers['idempotency-key'],'body':route.request.post_data_json})
            response=route.fetch();assert response.status==202
            saved.append(response.json())
            if len(sent)==1:route.abort('connectionfailed')
            else:
                hold_refresh=True
                route.fulfill(response=response)
        def overview(route):
            # Capture before any Playwright call can yield to other browser events.
            # Fetching inside append allowed assertions to race response completion.
            if hold_refresh:held.append(route)
            else:route.continue_()
        page.route('**/v1/console/actions',admission)
        page.route('**/v1/overview',overview)
        sign_in(page,origin,'owner@nexus.local',password)
        page.get_by_role('button',name='Run governed action',exact=True).click()
        dialog=page.get_by_role('dialog',name='Run a governed action',exact=True)
        dialog.locator('select[name="agent"]').select_option(label='Procurement Atlas')
        dialog.locator('select[name="tool"]').select_option(label='Purchase requests')
        purpose='Synthetic retained form after admission response loss'
        dialog.locator('input[name="purpose"]').fill(purpose)
        amount=dialog.locator('input[name="amount"]');amount.fill('0')
        dialog.get_by_role('button',name='Submit for policy evaluation',exact=True).click()
        assert amount.evaluate('(el)=>el.validity.rangeUnderflow') and not sent
        amount.fill('12500.00')
        dialog.get_by_role('button',name='Submit for policy evaluation',exact=True).click()
        expect(dialog.get_by_role('alert')).to_be_visible()
        expect(amount).to_have_value('12500.00')
        expect(dialog.locator('input[name="purpose"]')).to_have_value(purpose)
        recovery=dialog.get_by_role('status')
        expect(recovery).to_contain_text('retry this form unchanged')
        expect(recovery).to_contain_text('Edited values start a separate request')
        expect(recovery).to_contain_text('page reload')
        recovery.scroll_into_view_if_needed()
        assert dialog.evaluate('(el)=>el.scrollWidth <= el.clientWidth+1')
        capture_evidence(page,f'submission-recovery-{width}.png')
        assert len(sent)==len(saved)==1 and saved[0]['status']=='awaiting_approval'
        with page.expect_request(lambda request:request.url.endswith('/v1/overview')):
            dialog.get_by_role('button',name='Submit for policy evaluation',exact=True).click()
        expect(dialog).to_have_count(0)
        assert len(sent)==len(saved)==2 and sent[0]==sent[1]
        assert saved[0]['id']==saved[1]['id']
        reference='ACT-'+saved[0]['id'][:8].upper()
        expect(page.locator('.toast')).to_contain_text(reference)
        if width==390:page.get_by_role('button',name='Open navigation',exact=True).click()
        page.get_by_role('link',name='Execution ledger',exact=True).click()
        expect(page.get_by_role('heading',name='Execution ledger',exact=True)).to_be_visible()
        assert len(held)==1
        hold_refresh=False
        route=held.pop();route.fulfill(response=route.fetch())
        page.wait_for_load_state('networkidle')
        expect(page.get_by_role('heading',name='Execution ledger',exact=True)).to_be_visible()
        expect(page.get_by_role('row').filter(has_text=reference)).to_be_visible()
        with httpx.Client(base_url=origin,trust_env=False,timeout=10) as client:
            assert client.post('/auth/local/login',json={'email':'owner@nexus.local','password':password}).status_code==200
            actions=client.get('/v1/actions').json();approvals=client.get('/v1/approvals').json()
            assert len(actions)==len(approvals)==1 and actions[0]['id']==saved[0]['id']
            events=client.get('/v1/actions/'+saved[0]['id']).json()['events']
            assert [e['event'] for e in events].count('policy.require_approval')==1
            assert [e['event'] for e in events].count('approval.required')==1
        assert not errors and ledger.count()==0
        record_testsuite_property(f'submission_recovery.{width}.same_request_key_body_id',True)
        record_testsuite_property(f'submission_recovery.{width}.actions_approvals_effects','1/1/0')
        browser.close()
