"""Chromium review of persisted synthetic source additions, changes and deletion."""
import os
from playwright.sync_api import sync_playwright, expect
from test_governed_purchase import workspace, sign_in


def test_reviewed_source_snapshots_recover_lost_acknowledgement(workspace):
    origin, password, ledger = workspace
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page = browser.new_page()
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        sign_in(page, origin, 'owner@nexus.local', password)
        page.get_by_role('link', name='Document library', exact=True).click()
        panel = page.get_by_role('region', name='Synthetic source synchronization', exact=True)

        def review(cursor):
            panel.get_by_role('button', name='Preview next source snapshot').click()
            expect(panel.get_by_text('Source checkpoint: ' + str(cursor) + ' / 3', exact=False)).to_be_visible()
            panel.get_by_label('Source synchronization review note').fill('Reviewed synthetic text and reader changes.')
            panel.get_by_label('I reviewed the source text, reader access and deletions.').check()

        review(0)
        expect(panel.get_by_text('ADD · policy', exact=True)).to_be_visible()
        panel.get_by_role('button', name='Apply reviewed source snapshot').click()
        expect(panel.get_by_role('status')).to_contain_text('Source snapshot 1 committed.')
        auditor = browser.new_page()
        sign_in(auditor, origin, 'auditor@nexus.local', password)
        assert auditor.request.get(origin + '/v1/documents/search?q=legacyapproval').json()['items']

        review(1)
        expect(panel.get_by_text('Additional reader roles: none.', exact=False)).to_be_visible()
        def lose_acknowledgement(route):
            response = route.fetch()
            assert response.status == 200
            route.abort('failed')
        page.route('**/v1/synthetic-source-sync/apply', lose_acknowledgement, times=1)
        panel.get_by_role('button', name='Apply reviewed source snapshot').click()
        expect(panel.get_by_role('button', name='Recover source synchronization')).to_be_visible()
        page.reload()
        page.get_by_role('link', name='Document library', exact=True).click()
        panel = page.get_by_role('region', name='Synthetic source synchronization', exact=True)
        panel.get_by_role('button', name='Recover source synchronization').click()
        expect(panel.get_by_role('status')).to_contain_text('Source snapshot 2 committed.')
        assert auditor.request.get(origin + '/v1/documents/search?q=currentapproval').json()['items'] == []
        assert auditor.request.get(origin + '/v1/documents/search?q=supplierlegacy').json()['items']
        assert page.request.get(origin + '/v1/documents/search?q=legacyapproval').json()['items'] == []
        assert page.request.get(origin + '/v1/documents/search?q=currentapproval').json()['items']

        review(2)
        expect(panel.get_by_text('DELETE · terms', exact=True)).to_be_visible()
        panel.get_by_role('button', name='Apply reviewed source snapshot').click()
        expect(panel.get_by_role('status')).to_contain_text('Source snapshot 3 committed.')
        assert auditor.request.get(origin + '/v1/documents/search?q=supplierlegacy').json()['items'] == []
        panel.get_by_role('button', name='Preview next source snapshot').click()
        expect(panel.get_by_text('Reference synchronization complete.', exact=False)).to_be_visible()
        expect(panel.get_by_role('button', name='Apply reviewed source snapshot')).to_have_count(0)
        assert ledger.count() == 0
        assert errors == []
        browser.close()
