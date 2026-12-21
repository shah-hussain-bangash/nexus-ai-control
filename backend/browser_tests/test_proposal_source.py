"""Disposable browser evidence review; saved output and review accounts are simulated."""
import os
import pytest
from playwright.sync_api import expect, sync_playwright
from test_governed_purchase import workspace, sign_in


@pytest.mark.parametrize('workspace', ['document_proposal'], indirect=True)
def test_pinned_source_can_be_read_before_proposal_queue(workspace):
    origin, password, ledger = workspace
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page = browser.new_page()
        failures = []
        page.on('pageerror', lambda error: failures.append(str(error)))
        sign_in(page, origin, 'owner@nexus.local', password)
        call = page.request.get(origin + '/v1/inference-calls').json()['items'][0]
        # Use the existing Agent runs journey; no test-only HTTP endpoints exist.
        page.get_by_role('link', name='Agent execution', exact=True).click()
        page.get_by_text('Review a saved model workflow proposal', exact=True).click()
        page.get_by_label('Saved inference call ID', exact=True).fill(call['id'])
        panel = page.locator('details').filter(has=page.get_by_text('Review a saved model workflow proposal', exact=True))
        panel.get_by_role('combobox', name='Proposal agent', exact=True).select_option(label='Procurement Atlas')
        panel.get_by_role('button', name='Preview proposal', exact=True).click()
        expect(panel.get_by_label('Pinned proposal evidence')).to_be_visible()
        panel.get_by_role('button', name='Read pinned passage 1', exact=True).click()
        expect(panel.get_by_label('Pinned source passage')).to_contain_text('Synthetic source: independently review')
        panel.get_by_label('Type QUEUE REVIEWED PROPOSAL', exact=True).fill('QUEUE REVIEWED PROPOSAL')
        with page.expect_response(lambda response: response.url.endswith('/agent-plan-proposals/queue')) as queued:
            panel.get_by_role('button', name='Queue reviewed workflow', exact=True).click()
        assert queued.value.status == 201
        run = queued.value.json()
        assert run['definition']['proposal_evidence']['sources']
        assert ledger.count() == 0  # No simulated reviewer decision has been made.
        assert failures == []
        browser.close()
