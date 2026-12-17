"""Real reference filtering, collision disclosure and stable full IDs in disposable UI."""
import copy
import json
import os

import httpx
from playwright.sync_api import expect, sync_playwright
from sqlalchemy import select

from nexus.db import Action, Approval
from test_governed_purchase import workspace, sign_in, capture_evidence


def test_explicit_reference_filter_and_collision_disambiguation(workspace, record_testsuite_property):
    origin, password, ledger, stop_worker, _ = workspace
    stop_worker()
    with httpx.Client(base_url=origin, trust_env=False, timeout=10) as client:
        assert client.post('/auth/local/login', json={'email': 'owner@nexus.local', 'password': password}).status_code == 200
        csrf = client.get('/v1/me').json()['csrf']
        agent = next(r for r in client.get('/v1/agents').json() if r['name'] == 'Procurement Atlas')
        tool = next(r for r in client.get('/v1/tools').json() if r['kind'] == 'purchase')
        response = client.post('/v1/console/actions', headers={'X-CSRF-Token': csrf, 'Idempotency-Key': 'reference-browser-original'}, json={
            'agent_id': agent['id'], 'tool_id': tool['id'], 'request': {'action': 'purchase:create', 'resource': 'purchase_requests',
            'arguments': {'supplier_id': 'SUP-DEMO-104', 'amount': '12500.00', 'currency': 'USD', 'purpose': 'Synthetic reference lookup'}, 'simulation': 'normal'}})
        assert response.status_code == 202
        original_action = response.json()['id']
        review = client.get('/v1/approval-history', params={'reference': 'ACT-' + original_action}).json()['items'][0]
        original_approval = review['id']
    # Two storage-only synthetic proposals deliberately share displayed prefixes.
    # They are never decided or dispatched; the API-created request keeps its ID.
    with workspace.factory.begin() as db:
        action = db.get(Action, original_action); approval = db.get(Approval, original_approval)
        for i in (1, 2):
            values = {c.name: copy.deepcopy(getattr(action, c.name)) for c in Action.__table__.columns}
            values.update(id=f'abcdef12-0000-4000-8000-{i:012d}', idem_key=f'collision-browser-{i}', created=2000)
            db.add(Action(**values))
            values = {c.name: copy.deepcopy(getattr(approval, c.name)) for c in Approval.__table__.columns}
            values.update(id=f'baadf00d-0000-4000-8000-{i:012d}', action_id=f'abcdef12-0000-4000-8000-{i:012d}', created=2000)
            db.add(Approval(**values))
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page = browser.new_page(viewport={'width': 1440, 'height': 1000}); errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        sign_in(page, origin, 'owner@nexus.local', password)
        page.get_by_role('link', name='Execution ledger', exact=True).click()
        page.get_by_text('Find by request reference', exact=True).click()
        reference = page.get_by_label('Request reference', exact=True)
        reference.fill('ACT-' + original_action.upper())
        page.get_by_role('button', name='Search history', exact=True).click()
        expect(page.locator('tbody tr')).to_have_count(1)
        capture_evidence(page, 'reference-exact-action.png')
        text = page.get_by_role('searchbox', name='Search actions')
        text.fill('never-present-text')
        page.get_by_role('button', name='Search history', exact=True).click()
        expect(page.get_by_text('No actions match these filters', exact=True)).to_be_visible()
        text.fill(''); page.get_by_role('button', name='Search history', exact=True).click()
        expect(page.locator('tbody tr')).to_have_count(1)
        page.locator('tbody tr').press('Enter')
        page.get_by_text('Full request references', exact=True).click()
        expect(page.get_by_label('Full action reference', exact=True)).to_have_value('ACT-' + original_action)
        page.get_by_role('button', name='Close dialog').click()
        reference.fill('ACT-ABCDEF12')
        page.get_by_role('button', name='Search history', exact=True).click()
        expect(page.locator('tbody tr')).to_have_count(2)
        expect(page.get_by_text('More than one request matches this reference.', exact=False)).to_be_visible()
        capture_evidence(page, 'reference-action-collisions.png')
        for position, number in [(0, 2), (1, 1)]:
            page.locator('tbody tr').nth(position).press('Enter')
            page.get_by_text('Full request references', exact=True).click()
            expect(page.get_by_label('Full action reference', exact=True)).to_have_value(f'ACT-abcdef12-0000-4000-8000-{number:012d}')
            if position == 0: capture_evidence(page, 'reference-full-action.png')
            page.get_by_role('button', name='Close dialog').click()
        page.set_viewport_size({'width': 390, 'height': 844})
        expect(page.locator('.sidebar')).not_to_be_in_viewport()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        capture_evidence(page, 'reference-mobile.png')
        page.set_viewport_size({'width': 1440, 'height': 1000})
        page.get_by_role('link', name='Human approvals', exact=False).click()
        page.get_by_text('Find by request reference', exact=True).click()
        reference = page.get_by_label('Request reference', exact=True)
        reference.fill('ACT-' + original_action)
        page.get_by_role('button', name='Search history', exact=True).click()
        expect(page.locator('.approval-card')).to_have_count(1)
        page.get_by_role('button', name='Review request', exact=True).click()
        page.get_by_text('Full request references', exact=True).click()
        expect(page.get_by_label('Full approval reference', exact=True)).to_have_value('APR-' + original_approval)
        expect(page.get_by_label('Full action reference', exact=True)).to_have_value('ACT-' + original_action)
        expect(page.get_by_role('button', name='Approve action', exact=True)).to_be_disabled()
        capture_evidence(page, 'reference-full-review.png')
        page.get_by_role('button', name='Close dialog').click()
        reference.fill('APR-BAADF00D')
        page.get_by_role('button', name='Search history', exact=True).click()
        expect(page.locator('.approval-card')).to_have_count(2)
        expect(page.get_by_text('More than one request matches this reference.', exact=False)).to_be_visible()
        reference.fill('APR-%')
        page.get_by_role('button', name='Search history', exact=True).click()
        expect(page.get_by_role('alert')).to_contain_text('Enter a full request ID')
        reference.fill('APR-' + original_approval)
        # An older/mixed server must not silently present an unconfirmed lookup.
        page.route('**/v1/approval-history?*reference=APR-' + original_approval + '*', lambda route: route.fulfill(status=200, content_type='application/json',
            body=json.dumps({'items': [review], 'has_more': False, 'next_cursor': None, 'limit': 25})), times=1)
        page.get_by_role('button', name='Search history', exact=True).click()
        expect(page.get_by_role('alert')).to_contain_text('Reference lookup is unavailable')
        capture_evidence(page, 'reference-server-confirmation.png')
        page.get_by_role('button', name='Search history', exact=True).click()
        expect(page.locator('.approval-card')).to_have_count(1)
        assert not errors and ledger.count() == 0
        record_testsuite_property('reference.browser_collision_matches', 2)
        record_testsuite_property('reference.original_request_id_preserved', True)
        record_testsuite_property('reference.synthetic_downstream_effects', ledger.count())
        browser.close()
