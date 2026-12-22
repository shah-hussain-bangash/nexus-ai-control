"""Real console quotation review never creates purchase authority or effects."""
import base64
import os
import re
import time
import pytest
from playwright.sync_api import expect, sync_playwright
from test_governed_purchase import workspace, sign_in
from test_reference_console import call

TITLE = 'Synthetic quotation arithmetic source'


def setup(page, origin):
    created = call(page, origin, '/v1/documents', 'POST',
        {'title': TITLE, 'filename': 'quotation.txt', 'content_base64': base64.b64encode(
            'Synthetic pump: quantity 2, unit price 10, subtotal 20, entered tax 1, total 21.'.encode()).decode()},
        'quotation-browser-source')
    assert created.status == 201, created.text()
    page.get_by_role('link', name='Document library', exact=True).click()
    page.get_by_role('button', name=re.compile('^'+TITLE)).click()
    page.get_by_role('button', name='Check quotation arithmetic', exact=True).click()
    dialog = page.get_by_role('dialog', name='Review quotation arithmetic', exact=True)
    for label, value in [('Line 1 description','Synthetic pump'), ('Line 1 quantity','2'),
        ('Line 1 unit price','10'), ('Line 1 stated total','20'), ('Stated subtotal','20'),
        ('Entered tax percent','5'), ('Stated tax','1'), ('Stated grand total','21')]:
        dialog.get_by_label(label, exact=True).fill(value)
    dialog.get_by_label('I compared these entered values with the quotation.', exact=True).check()
    return created.json(), dialog


def test_quotation_review_matches_values_then_invalidates_result_and_attestation_on_edit(workspace):
    origin, password, ledger = workspace
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page = browser.new_page()
        errors = []; page.on('pageerror', lambda error: errors.append(str(error)))
        sign_in(page, origin, 'owner@nexus.local', password)
        _, dialog = setup(page, origin)
        with page.expect_response(lambda r: r.url.endswith('/quotation-review')) as response:
            dialog.get_by_role('button', name='Check entered totals', exact=True).click()
        assert response.value.status == 200, response.value.text()
        expect(dialog.get_by_role('heading', name='Arithmetic consistent', exact=True)).to_be_visible()
        expect(dialog.get_by_text('No approval or purchase was created.', exact=False)).to_be_visible()
        assert ledger.count() == 0
        dialog.get_by_label('Stated grand total', exact=True).fill('22')
        expect(dialog.get_by_role('region', name='Quotation arithmetic result', exact=True)).to_have_count(0)
        expect(dialog.get_by_role('button', name='Check entered totals', exact=True)).to_be_disabled()
        dialog.get_by_label('I compared these entered values with the quotation.', exact=True).check()
        dialog.get_by_role('button', name='Check entered totals', exact=True).click()
        expect(dialog.get_by_role('heading', name='Differences found', exact=True)).to_be_visible()
        assert ledger.count() == 0 and errors == []
        browser.close()


def test_changed_document_is_refused_before_an_old_review_can_be_displayed(workspace):
    origin, password, ledger = workspace
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page = browser.new_page()
        sign_in(page, origin, 'owner@nexus.local', password)
        document, dialog = setup(page, origin)
        replaced = call(page, origin, '/v1/documents/'+document['id']+'/content', 'PUT',
            {'title': TITLE, 'filename':'quotation.txt', 'content_base64': base64.b64encode(
                b'Changed synthetic quote').decode(), 'language':'English', 'expected_version':1,
             'note':'Replace the quotation before arithmetic review.'}, 'quotation-browser-replace')
        assert replaced.status == 200, replaced.text()
        with page.expect_response(lambda r: r.url.endswith('/quotation-review')) as response:
            dialog.get_by_role('button', name='Check entered totals', exact=True).click()
        assert response.value.status == 409
        expect(dialog.get_by_role('alert')).to_contain_text('Refresh the document')
        expect(dialog.get_by_role('region', name='Quotation arithmetic result', exact=True)).to_have_count(0)
        assert ledger.count() == 0
        browser.close()


def test_reply_after_closing_the_review_does_not_reappear_in_a_fresh_form(workspace):
    origin, password, ledger = workspace
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page = browser.new_page()
        sign_in(page, origin, 'owner@nexus.local', password)
        _, dialog = setup(page, origin)
        held = {}
        def hold(route):
            held['response'] = route.fetch()
            held['route'] = route
        page.route('**/quotation-review', hold, times=1)
        dialog.get_by_role('button', name='Check entered totals', exact=True).click()
        expect(dialog.get_by_role('button', name='Checking arithmetic…', exact=True)).to_be_visible()
        deadline = time.monotonic() + 10
        while 'route' not in held and time.monotonic() < deadline:
            page.wait_for_timeout(25)
        assert 'route' in held, 'The intercepted quotation response was not observed.'
        assert held['response'].status == 200
        dialog.get_by_role('button', name='Close runtime dialog', exact=True).click()
        held['route'].fulfill(response=held['response'])
        page.get_by_role('button', name='Check quotation arithmetic', exact=True).click()
        fresh = page.get_by_role('dialog', name='Review quotation arithmetic', exact=True)
        expect(fresh.get_by_label('Line 1 quantity', exact=True)).to_have_value('')
        expect(fresh.get_by_role('region', name='Quotation arithmetic result', exact=True)).to_have_count(0)
        assert ledger.count() == 0
        browser.close()
