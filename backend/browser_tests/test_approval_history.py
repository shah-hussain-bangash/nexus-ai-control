"""Bounded approval browsing and independent review against a real disposable API."""
import os
import re
import secrets

import httpx
from playwright.sync_api import expect, sync_playwright

from test_governed_purchase import workspace, sign_in, capture_evidence


def test_paged_approval_search_keeps_independent_review_and_no_full_list_download(workspace, record_testsuite_property):
    origin, password, ledger, stop_worker, _ = workspace
    stop_worker()
    with httpx.Client(base_url=origin, trust_env=False, timeout=10) as client:
        assert client.post('/auth/local/login', json={'email': 'owner@nexus.local', 'password': password}).status_code == 200
        csrf = client.get('/v1/me').json()['csrf']
        agent = next(r for r in client.get('/v1/agents').json() if r['name'] == 'Procurement Atlas')
        tool = next(r for r in client.get('/v1/tools').json() if r['kind'] == 'purchase')
        for i in range(60):
            response = client.post('/v1/console/actions', headers={'X-CSRF-Token': csrf, 'Idempotency-Key': secrets.token_hex(16)}, json={
                'agent_id': agent['id'], 'tool_id': tool['id'], 'request': {'action': 'purchase:create', 'resource': 'purchase_requests',
                    'arguments': {'supplier_id': 'SUP-DEMO-104', 'amount': '12500.00', 'currency': 'USD',
                    'purpose': 'Archive مراجعة شراء' if i == 0 else f'Synthetic paged review {i}'}, 'simulation': 'normal'}})
            assert response.status_code == 202 and response.json()['status'] == 'awaiting_approval'
        original = client.get('/v1/approval-history', params={'q': 'Archive'}).json()['items'][0]
        assert original['self_review'] is True
        assert len(client.get('/v1/approval-history').json()['items']) == 25
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page = browser.new_page(viewport={'width': 1440, 'height': 1000})
        errors = []; legacy_lists = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.on('request', lambda request: legacy_lists.append(request.url) if request.url == origin + '/v1/approvals' else None)
        sign_in(page, origin, 'reviewer@nexus.local', password)
        expect(page.locator('a[href="#approvals"] .nav-count')).to_have_text('60')
        page.get_by_role('link', name=re.compile(r'^Human approvals')).click()
        expect(page.get_by_text('Page 1 · 25 requests · More available', exact=True)).to_be_visible()
        expect(page.get_by_role('button', name='Review request', exact=True)).to_have_count(25)
        page.get_by_label('Review status', exact=True).select_option('pending')
        expect(page.get_by_text('Page 1 · 25 requests · More available', exact=True)).to_be_visible()
        for number in (2, 3):
            page.get_by_role('button', name='Next page', exact=True).click()
            expect(page.get_by_text(f'Page {number} ·', exact=False)).to_be_visible()
        reference = 'APR-' + original['id'][:8].upper()
        card = page.locator('.approval-card').filter(has_text=reference)
        expect(card).to_have_count(1)
        expect(page.get_by_role('button', name='Next page', exact=True)).to_be_disabled()
        capture_evidence(page, 'approval-page-three.png')
        page.get_by_role('button', name='Previous page', exact=True).click()
        expect(page.get_by_text('Page 2 ·', exact=False)).to_be_visible()
        search = page.get_by_role('searchbox', name='Search approvals')
        search.fill('مراجعة شراء')
        page.get_by_role('button', name='Search history', exact=True).click()
        expect(card).to_be_visible()
        expect(page.get_by_role('button', name='Previous page', exact=True)).to_be_disabled()
        capture_evidence(page, 'approval-older-search.png')
        amount_contrast = card.evaluate("""el => {
            const luminance = color => {
                const rgb = color.match(/[\\d.]+/g).slice(0, 3).map(Number).map(v => v / 255);
                const values = rgb.map(v => v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
                return values[0] * .2126 + values[1] * .7152 + values[2] * .0722;
            };
            const fg = luminance(getComputedStyle(el.querySelector('h2 span')).color);
            const bg = luminance(getComputedStyle(el).backgroundColor);
            return (Math.max(fg, bg) + .05) / (Math.min(fg, bg) + .05);
        }""")
        assert amount_contrast >= 4.5, f'Purchase amount contrast is {amount_contrast:.3f}; review amounts must be readable.'
        review_button = card.get_by_role('button', name='Review request', exact=True)
        review_button.focus()
        with page.expect_response(lambda response: '/v1/approval-history?' in response.url, timeout=15000):
            pass  # Observe the next automatic refresh of this same page.
        page.wait_for_timeout(100)
        expect(review_button).to_be_focused()
        card.get_by_role('button', name='Review request', exact=True).click()
        expect(page.get_by_role('button', name='Approve action', exact=True)).to_be_enabled()
        page.locator('textarea[name="comment"]').fill('Independently reviewed the exact older synthetic request.')
        with page.expect_response(lambda response: response.url.endswith('/decision')) as decided:
            page.get_by_role('button', name='Approve action', exact=True).click()
        assert decided.value.status == 200
        expect(page.get_by_text('No approvals match these filters', exact=True)).to_be_visible()
        expect(page.locator('a[href="#approvals"] .nav-count')).to_have_text('59')
        page.get_by_label('Review status', exact=True).select_option('approved')
        expect(card).to_contain_text('Approved')
        assert ledger.count() == 0  # Review is not execution; owned worker remains stopped.
        capture_evidence(page, 'approval-recorded-decision.png')
        page.set_viewport_size({'width': 390, 'height': 844})
        expect(page.locator('.sidebar')).not_to_be_in_viewport()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        capture_evidence(page, 'approval-history-mobile.png')
        page.set_viewport_size({'width': 1440, 'height': 1000})
        page.route('**/v1/approval-history?q=unavailable*', lambda route: route.fulfill(status=503,
            content_type='application/json', body='{"error":{"code":"REVIEW_UNAVAILABLE","message":"Synthetic review history interruption."}}'), times=1)
        search.fill('unavailable')
        page.get_by_role('button', name='Search history', exact=True).click()
        expect(page.get_by_role('alert')).to_contain_text('Synthetic review history interruption.')
        capture_evidence(page, 'approval-history-recovery.png')
        page.get_by_role('button', name='Start at latest requests', exact=True).click()
        expect(page.get_by_text('No approvals match these filters', exact=True)).to_be_visible()
        search.fill('مراجعة شراء')
        page.get_by_role('button', name='Search history', exact=True).click()
        expect(card).to_contain_text('Approved')
        # Count-based entries open pending reviews; the sidebar keeps full history.
        page.get_by_role('link', name='AI command center', exact=True).click()
        page.get_by_role('button', name='Open review queue', exact=True).click()
        expect(page.get_by_label('Review status', exact=True)).to_have_value('pending')
        assert page.url.endswith('#approvals?status=pending')
        page.get_by_role('searchbox', name='Search approvals').fill('مراجعة شراء')
        page.get_by_role('button', name='Search history', exact=True).click()
        expect(page.get_by_text('No approvals match these filters', exact=True)).to_be_visible()
        page.reload()
        expect(page.get_by_label('Review status', exact=True)).to_have_value('pending')
        expect(page.locator('.approval-card')).to_have_count(25)
        page.go_back()
        expect(page.locator('.overview-work')).to_be_visible()
        page.go_forward()
        expect(page.get_by_label('Review status', exact=True)).to_have_value('pending')
        page.get_by_role('link', name='AI command center', exact=True).click()
        page.get_by_role('button', name='59 approvals pending', exact=False).click()
        expect(page.get_by_label('Review status', exact=True)).to_have_value('pending')
        page.get_by_role('link', name=re.compile(r'^Human approvals')).click()
        expect(page.get_by_label('Review status', exact=True)).to_have_value('all')
        search.fill('مراجعة شراء')
        page.get_by_role('button', name='Search history', exact=True).click()
        expect(card).to_contain_text('Approved')
        page.get_by_role('button', name='59 pending approvals', exact=True).click()
        expect(page.get_by_label('Review status', exact=True)).to_have_value('pending')
        expect(page.locator('.approval-card')).to_have_count(25)
        page.get_by_label('Review status', exact=True).select_option('approved')
        expect(card).to_contain_text('Approved')
        # Repeating the bell on the same shortcut URL reapplies the pending filter.
        page.get_by_role('button', name='59 pending approvals', exact=True).click()
        expect(page.get_by_label('Review status', exact=True)).to_have_value('pending')
        expect(page.locator('.approval-card')).to_have_count(25)
        capture_evidence(page, 'pending-review-shortcut.png')
        assert ledger.count() == 0
        assert not legacy_lists and not errors
        record_testsuite_property('approval_history.synthetic_requests', 60)
        record_testsuite_property('approval_history.amount_contrast', round(amount_contrast, 3))
        record_testsuite_property('approval_history.focus_survives_automatic_refresh', True)
        record_testsuite_property('approval_history.legacy_full_list_downloads', len(legacy_lists))
        record_testsuite_property('approval_history.downstream_effects_with_stopped_worker', ledger.count())
        browser.close()
