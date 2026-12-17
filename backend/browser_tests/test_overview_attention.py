"""Full-history unknown count, distinct from the legacy recent-100 action list."""
import copy
import json
import os

import httpx
from playwright.sync_api import expect, sync_playwright

from nexus.db import Action
from test_governed_purchase import workspace, sign_in, capture_evidence


def test_overview_attention_includes_older_unknown_and_missing_count_is_not_zero(workspace, record_testsuite_property):
    origin, password, ledger, stop_worker, _ = workspace
    stop_worker()
    with httpx.Client(base_url=origin, trust_env=False, timeout=10) as client:
        assert client.post('/auth/local/login', json={'email': 'owner@nexus.local', 'password': password}).status_code == 200
        csrf = client.get('/v1/me').json()['csrf']
        agent = next(r for r in client.get('/v1/agents').json() if r['name'] == 'Procurement Atlas')
        tool = next(r for r in client.get('/v1/tools').json() if r['kind'] == 'purchase')
        response = client.post('/v1/console/actions', headers={'X-CSRF-Token': csrf, 'Idempotency-Key': 'attention-source'}, json={
            'agent_id': agent['id'], 'tool_id': tool['id'], 'request': {'action': 'purchase:create', 'resource': 'purchase_requests',
            'arguments': {'supplier_id': 'SUP-DEMO-104', 'amount': '50000.00', 'currency': 'USD', 'purpose': 'Synthetic attention source'}, 'simulation': 'normal'}})
        assert response.status_code == 202 and response.json()['status'] == 'denied'
        original = response.json()['id']
        # Read-only display corpus, not a claim that a worker produced an uncertain effect.
        with workspace.factory.begin() as db:
            source = db.get(Action, original)
            source.created = 1000
            values = {c.name: copy.deepcopy(getattr(source, c.name)) for c in Action.__table__.columns}
            for i in range(110):
                clone = copy.deepcopy(values)
                clone.update(id=f'attention-recent-{i:04d}', idem_key=f'attention-recent-{i}', created=2000+i)
                db.add(Action(**clone))
            source.status = 'outcome_unknown'
        recent = client.get('/v1/actions').json()
        assert len(recent) == 100 and original not in {r['id'] for r in recent}
        assert not any(r['status'] == 'outcome_unknown' for r in recent)
        assert client.get('/v1/overview').json()['unknown'] == 1
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page = browser.new_page(viewport={'width': 1440, 'height': 1000}); errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        sign_in(page, origin, 'owner@nexus.local', password)
        expect(page.locator('.overview-work p')).to_contain_text('1 unknown outcomes across this workspace and environment.')
        expect(page.get_by_role('button', name='1 unknown outcomes', exact=False)).to_be_visible()
        capture_evidence(page, 'attention-full-history.png')
        page.get_by_role('button', name='1 unknown outcomes', exact=False).click()
        expect(page.get_by_label('Outcome', exact=True)).to_have_value('outcome_unknown')
        assert page.url.endswith('#executions?status=outcome_unknown')
        page.reload()
        expect(page.get_by_label('Outcome', exact=True)).to_have_value('outcome_unknown')
        expect(page.locator('tbody tr')).to_have_count(1)
        expect(page.get_by_role('row').filter(has_text='ACT-'+original[:8].upper())).to_be_visible()
        capture_evidence(page, 'attention-older-unknown-ledger.png')
        page.get_by_role('link', name='AI command center', exact=True).click()
        page.get_by_role('button', name='Inspect unknown outcomes', exact=True).click()
        expect(page.get_by_label('Outcome', exact=True)).to_have_value('outcome_unknown')
        page.go_back()
        expect(page.locator('.overview-work p')).to_contain_text('1 unknown outcomes')
        page.go_forward()
        expect(page.get_by_label('Outcome', exact=True)).to_have_value('outcome_unknown')
        page.get_by_role('link', name='AI command center', exact=True).click()
        page.get_by_role('link', name='Execution ledger', exact=True).click()
        expect(page.get_by_label('Outcome', exact=True)).to_have_value('all')
        expect(page.locator('tbody tr')).to_have_count(25)
        page.get_by_role('link', name='AI command center', exact=True).click()
        page.set_viewport_size({'width': 390, 'height': 844})
        expect(page.locator('.overview-work p')).to_contain_text('1 unknown outcomes across this workspace and environment.')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        capture_evidence(page, 'attention-mobile.png')
        page.set_viewport_size({'width': 1440, 'height': 1000})
        def missing_count(route):
            response = route.fetch(); data = response.json(); data.pop('unknown')
            route.fulfill(response=response, body=json.dumps(data))
        page.route('**/v1/overview', missing_count)
        page.reload()
        expect(page.locator('.overview-work p')).to_contain_text('Unknown outcome count unavailable across this workspace and environment.')
        expect(page.get_by_role('button', name='Unknown outcome count unavailable', exact=False)).to_be_visible()
        capture_evidence(page, 'attention-unavailable.png')
        page.unroute('**/v1/overview', missing_count)
        # Storage-only resolution checks a real zero rather than a missing field.
        with workspace.factory.begin() as db:
            db.get(Action, original).status = 'failed'
        page.reload()
        expect(page.locator('.overview-work p')).to_contain_text('0 unknown outcomes across this workspace and environment.')
        expect(page.get_by_role('button', name='0 unknown outcomes', exact=False)).to_be_visible()
        assert not errors and ledger.count() == 0
        record_testsuite_property('attention.total_actions', 111)
        record_testsuite_property('attention.older_unknown_outside_recent_100', True)
        record_testsuite_property('attention.synthetic_downstream_effects', ledger.count())
        browser.close()
