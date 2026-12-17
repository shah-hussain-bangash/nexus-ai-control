"""Reviewer labels and disclosure controls stay readable in both themes."""
import os
import re
import pytest
from playwright.sync_api import expect, sync_playwright
from test_governed_purchase import workspace, sign_in, capture_evidence


@pytest.mark.parametrize('appearance', ['light', 'dark'])
@pytest.mark.parametrize('width', [1440, 390])
def test_reviewer_decision_label_and_disclosures_have_text_contrast(workspace, appearance, width, record_testsuite_property):
    origin, password, ledger, stop_worker, _ = workspace
    stop_worker()
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        owner = browser.new_page()
        sign_in(owner, origin, 'owner@nexus.local', password)
        owner.get_by_role('button', name='Run governed action', exact=True).click()
        owner.locator('select[name="tool"]').select_option(label='Purchase requests')
        owner.locator('input[name="amount"]').fill('12500.00')
        owner.locator('input[name="purpose"]').fill('Synthetic reviewer contrast check')
        with owner.expect_response(lambda response: response.url.endswith('/v1/console/actions') and response.request.method == 'POST') as submitted:
            owner.get_by_role('button', name='Submit for policy evaluation', exact=True).click()
        assert submitted.value.status == 202 and submitted.value.json()['status'] == 'awaiting_approval'
        reviewer = browser.new_page(viewport={'width': 1440, 'height': 1000})
        reviewer.add_init_script(f"localStorage.setItem('nexus.appearance', '{appearance}')")
        sign_in(reviewer, origin, 'reviewer@nexus.local', password)
        reviewer.get_by_role('link', name=re.compile(r'^Human approvals(?:\s*\d+)?$')).click()
        reviewer.get_by_role('button', name='Review request', exact=True).click()
        reviewer.set_viewport_size({'width': width, 'height': 1000})
        expect(reviewer.get_by_role('textbox', name='Decision note', exact=True)).to_be_enabled()
        metrics = reviewer.locator('.review-layout').evaluate(r'''layout => {
          const channels = color => color.match(/[\d.]+/g).map(Number);
          const luminance = color => {
            const rgb = channels(color).slice(0, 3).map(v => v / 255);
            const linear = rgb.map(v => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4);
            return linear[0] * .2126 + linear[1] * .7152 + linear[2] * .0722;
          };
          return [...layout.querySelectorAll('.review-controls .field > span, section:first-child > details > summary')].map(el => {
            let parent = el, background;
            while (parent) {
              const color = getComputedStyle(parent).backgroundColor;
              const values = channels(color);
              if (values.length === 3 || values[3] === 1) { background = color; break; }
              if (values[3] !== 0) throw Error('Translucent background needs explicit compositing');
              parent = parent.parentElement;
            }
            if (!background) throw Error('No opaque rendered background');
            const color = getComputedStyle(el).color;
            const fg = luminance(color), bg = luminance(background);
            return {label: el.textContent.trim(), color, background, ratio: (Math.max(fg, bg) + .05) / (Math.min(fg, bg) + .05)};
          });
        }''')
        assert {m['label'] for m in metrics} == {'Decision note', 'Full request references', 'Inspect canonical action'}
        record_testsuite_property(f'approval_controls.{appearance}.{width}', str(metrics))
        capture_evidence(reviewer, f'approval-controls-{appearance}-{width}.png')
        assert min(m['ratio'] for m in metrics) >= 4.5, metrics
        assert reviewer.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert ledger.count() == 0
        browser.close()
