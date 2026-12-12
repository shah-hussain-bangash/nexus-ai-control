"""Search and page past the legacy 100-row cap against the real disposable API."""
import secrets

import httpx
from playwright.sync_api import expect, sync_playwright

from test_governed_purchase import workspace, sign_in, capture_evidence


def test_full_request_history_search_paging_and_recovery(workspace, record_testsuite_property):
    origin, password, ledger, stop_worker, _ = workspace
    stop_worker()
    with httpx.Client(base_url=origin, trust_env=False, timeout=10) as client:
        login = client.post('/auth/local/login', json={'email': 'owner@nexus.local', 'password': password})
        assert login.status_code == 200
        csrf = client.get('/v1/me').json()['csrf']
        agent = next(r for r in client.get('/v1/agents').json() if r['name'] == 'Procurement Atlas')
        tool = next(r for r in client.get('/v1/tools').json() if r['kind'] == 'purchase')
        for i in range(110):
            response = client.post('/v1/console/actions', headers={'X-CSRF-Token': csrf, 'Idempotency-Key': secrets.token_hex(16)}, json={
                'agent_id': agent['id'], 'tool_id': tool['id'], 'request': {'action': 'purchase:create',
                    'resource': 'purchase_requests', 'arguments': {'supplier_id': 'SUP-DEMO-104',
                    'amount': '50000.00', 'currency': 'USD',
                    'purpose': 'Archive شراء جهاز' if i == 0 else f'Synthetic history filler {i}'}, 'simulation': 'normal'}})
            assert response.status_code == 202 and response.json()['status'] == 'denied'
            if i == 0: old = response.json()['id']
        assert old not in {r['id'] for r in client.get('/v1/actions').json()}
    assert ledger.count() == 0
    with sync_playwright() as p:
        import os
        browser = p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page = browser.new_page(viewport={'width': 1440, 'height': 1000})
        exceptions = []; page.on('pageerror', lambda e: exceptions.append(str(e)))
        sign_in(page, origin, 'owner@nexus.local', password)
        page.get_by_role('link', name='Execution ledger', exact=True).click()
        expect(page.get_by_text('Page 1 · 25 requests · More available', exact=True)).to_be_visible()
        for number in range(2, 6):
            page.get_by_role('button', name='Next page', exact=True).click()
            expect(page.get_by_text(f'Page {number} ·', exact=False)).to_be_visible()
        reference = 'ACT-' + old[:8].upper()
        expect(page.get_by_role('row').filter(has_text=reference)).to_be_visible()
        expect(page.get_by_role('button', name='Next page', exact=True)).to_be_disabled()
        capture_evidence(page, 'history-page-five.png')
        page.get_by_role('button', name='Previous page', exact=True).click()
        expect(page.get_by_text('Page 4 ·', exact=False)).to_be_visible()
        search = page.get_by_role('searchbox', name='Search actions')
        search.fill('شراء جهاز')
        page.get_by_role('button', name='Search history', exact=True).click()
        expect(page.get_by_role('row').filter(has_text=reference)).to_be_visible()
        expect(page.get_by_role('button', name='Previous page', exact=True)).to_be_disabled()
        capture_evidence(page, 'history-older-search.png')
        page.get_by_label('Outcome', exact=True).select_option('verified')
        expect(page.get_by_text('No actions match these filters', exact=True)).to_be_visible()
        page.get_by_label('Outcome', exact=True).select_option('denied')
        expect(page.get_by_role('row').filter(has_text=reference)).to_be_visible()
        held = []
        def delay_old_search(route):
            if 'q=delayed' in route.request.url: held.append(route)
            else: route.continue_()
        page.route('**/v1/action-history?*', delay_old_search)
        search.fill('delayed')
        with page.expect_request(lambda request: '/v1/action-history?q=delayed' in request.url):
            page.get_by_role('button', name='Search history', exact=True).click()
        search.fill('شراء جهاز')
        page.get_by_role('button', name='Search history', exact=True).click()
        expect(page.get_by_role('row').filter(has_text=reference)).to_be_visible()
        assert len(held) == 1
        with page.expect_response(lambda response: '/v1/action-history?q=delayed' in response.url):
            held[0].fulfill(status=200, content_type='application/json', body='{"items":[],"has_more":false,"next_cursor":null}')
        # Give the older response a rendering opportunity; it must not erase the newer result.
        page.wait_for_timeout(100)
        expect(page.get_by_role('row').filter(has_text=reference)).to_be_visible()
        page.unroute('**/v1/action-history?*', delay_old_search)
        page.set_viewport_size({'width': 390, 'height': 844})
        expect(page.locator('.sidebar')).not_to_be_in_viewport()
        expect(search).to_be_visible()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        capture_evidence(page, 'history-mobile.png')
        page.set_viewport_size({'width': 1440, 'height': 1000})
        def unavailable(route):
            route.fulfill(status=503, content_type='application/json', body='{"error":{"code":"HISTORY_UNAVAILABLE","message":"Synthetic history service interruption."}}')
        page.route('**/v1/action-history?*', unavailable, times=1)
        page.get_by_role('button', name='Refresh action history').click()
        expect(page.get_by_role('alert')).to_contain_text('Synthetic history service interruption.')
        capture_evidence(page, 'history-recovery.png')
        page.get_by_role('button', name='Start at latest requests', exact=True).click()
        expect(page.get_by_role('row').filter(has_text=reference)).to_be_visible()
        assert not exceptions
        record_testsuite_property('history.disposable_denied_requests', 110)
        record_testsuite_property('history.synthetic_business_effects', ledger.count())
        browser.close()
