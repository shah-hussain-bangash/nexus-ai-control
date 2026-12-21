"""Real console + API + worker; all source records and review identities are synthetic."""
import base64
import os
import re
import time
import uuid
import pytest
from playwright.sync_api import expect, sync_playwright
from test_governed_purchase import workspace, sign_in

BASE = '/v1/reference-evidence'


def call(page, origin, path, method='GET', body=None, key=None):
    me = page.request.get(origin + '/v1/me').json()
    c = me['runtime_context']
    headers = {'X-CSRF-Token': me['csrf'], 'X-Nexus-Environment': c['environment'],
               'X-Nexus-Context-ID': c['binding_id'], 'X-Nexus-Context-Revision': str(c['revision'])}
    if key: headers['Idempotency-Key'] = key
    return page.request.fetch(origin + path, method=method, headers=headers, data=body)


def seed_reference(owner, reviewer, origin, configure_grants=True):
    owner_id = owner.request.get(origin + '/v1/me').json()['user']['id']
    reviewer_id = reviewer.request.get(origin + '/v1/me').json()['user']['id']
    for subject, producer in ([(owner_id, True), (reviewer_id, False)] if configure_grants else []):
        result = call(owner, origin, BASE + '/entitlements/' + subject, 'PUT',
            {'expected_version':0, 'producer':producer, 'consumer':True,
             'note':'Explicit synthetic browser application grant.'})
        assert result.status == 200, result.text()
    text = 'Synthetic reference passage: independently review equipment procurement. مصدر تجريبي للمراجعة.'
    created = call(owner, origin, '/v1/documents', 'POST', {'title':'Synthetic reference source',
        'filename':'reference.txt','content_base64':base64.b64encode(text.encode()).decode(),
        'allowed_roles':['approver']}, 'reference-browser-document')
    assert created.status == 201, created.text()
    doc = created.json()
    passage = call(owner, origin, '/v1/documents/' + doc['id'] + '/citations/1/1').json()
    message = {'schema_version':'reference-reviewed-evidence/1','event_type':'evidence.reviewed',
        'evidence_id':str(uuid.uuid4()),'revision':1,'issued_at':int(time.time()),'expires_at':int(time.time())+1800,
        'subject_ids':sorted([owner_id,reviewer_id]),'review_ref':'synthetic-browser-review',
        'source':{'system':'nawa-reference','document_id':doc['id'],'document_version':1,
            'document_sha256':doc['content_hash'],'chunk':1,'sha256':passage['sha256']}}
    response = call(owner, origin, BASE + '/events', 'POST', message)
    assert response.status == 200, response.text()
    return message


def prepare_request(page):
    page.get_by_role('link', name='Agent execution', exact=True).click()
    page.get_by_role('button', name='Start durable run', exact=True).click()
    dialog = page.get_by_role('dialog')
    dialog.get_by_role('combobox', name='Workflow').select_option('reference')
    dialog.get_by_role('button', name='Use reference evidence', exact=True).click()
    dialog.get_by_role('button', name='Read reference passage', exact=True).click()
    expect(dialog.get_by_label('Reference source passage')).to_contain_text('Synthetic reference passage')
    dialog.get_by_role('combobox',name='Active requesting agent').select_option(label='Procurement Atlas')
    dialog.get_by_role('button', name='Preview reference request', exact=True).click()
    expect(dialog.get_by_label('Reviewed reference request', exact=True)).to_be_visible()
    dialog.get_by_label('Reference request review note', exact=True).fill('Reviewed the exact synthetic evidence and action.')
    dialog.get_by_label('I reviewed the pinned evidence and exact proposed action.', exact=True).check()
    return dialog


def wait_run(page, origin, run_id, status):
    deadline = time.monotonic() + 25
    while time.monotonic() < deadline:
        run = call(page, origin, '/v1/agent-runs/' + run_id).json()
        if run['status'] == status: return run
        page.wait_for_timeout(200)
    pytest.fail('Run did not reach ' + status + '; last state ' + run['status'])


def test_reference_access_is_explicit_and_console_preserves_two_independent_gates(workspace):
    origin, password, ledger = workspace
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        owner, reviewer = browser.new_page(), browser.new_page()
        errors = []
        for page in (owner,reviewer): page.on('pageerror',lambda e:errors.append(str(e)))
        sign_in(owner,origin,'owner@nexus.local',password)
        sign_in(reviewer,origin,'reviewer@nexus.local',password)
        owner.get_by_role('link', name='Agent execution', exact=True).click()
        owner.get_by_role('button', name='Start durable run', exact=True).click()
        dialog=owner.get_by_role('dialog')
        dialog.get_by_role('combobox',name='Workflow').select_option('reference')
        expect(dialog.get_by_text('Workspace sign-in does not grant reference consumer access.',exact=False)).to_be_visible()
        expect(dialog.get_by_role('button',name='Preview reference request',exact=True)).to_be_disabled()
        assert call(owner,origin,BASE+'/entitlements').json()['items'] == []
        dialog.get_by_role('button',name='Cancel',exact=True).click()
        seed_reference(owner,reviewer,origin)
        dialog=prepare_request(owner)
        with owner.expect_response(lambda r:r.url.endswith('/proposal/queue')) as response:
            dialog.get_by_role('button',name='Queue reviewed reference run',exact=True).click()
        assert response.value.status == 201, response.value.text()
        run=response.value.json()
        current=wait_run(owner,origin,run['id'],'waiting_review')
        assert ledger.count() == 0
        reviewer.get_by_role('link',name='Agent execution',exact=True).click()
        reviewer.get_by_role('button',name='Approve checkpoint',exact=True).click()
        reviewer.get_by_label('Operator / decision note',exact=True).fill('Simulated independent review of source and exact request.')
        reviewer.get_by_role('button',name='Confirm approve',exact=True).click()
        current=wait_run(owner,origin,run['id'],'waiting_action')
        assert ledger.count() == 0
        reviewer.get_by_role('link',name=re.compile(r'^Human approvals(?:\s*\d+)?$')).click()
        expect(reviewer.get_by_role('button',name='Review request',exact=True)).to_be_visible(timeout=15000)
        reviewer.get_by_role('button',name='Review request',exact=True).click()
        reviewer.locator('textarea[name="comment"]').fill('Simulated second policy approval of the synthetic purchase.')
        reviewer.get_by_role('button',name='Approve action',exact=True).click()
        wait_run(owner,origin,run['id'],'succeeded')
        assert ledger.count() == 1
        owner.reload()
        owner.get_by_role('link',name='Agent execution',exact=True).click()
        assert len(call(owner,origin,'/v1/agent-runs').json()['items']) == 1
        assert ledger.count() == 1 and errors == []
        browser.close()


@pytest.mark.parametrize('arrival',['committed','not_arrived'])
def test_ambiguous_reference_queue_can_recover_or_fence_late_arrival_after_reload(workspace,arrival):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        owner,reviewer=browser.new_page(),browser.new_page()
        sign_in(owner,origin,'owner@nexus.local',password)
        sign_in(reviewer,origin,'reviewer@nexus.local',password)
        message=seed_reference(owner,reviewer,origin)
        dialog=prepare_request(owner)
        sent={}
        def lose_response(route):
            sent.update(body=route.request.post_data_json,key=route.request.headers['idempotency-key'],
                        path=route.request.url.removeprefix(origin))
            if arrival=='committed':
                response=route.fetch()
                assert response.status == 201, response.text()
                sent['id']=response.json()['id']
            route.abort()
        owner.route('**/proposal/queue',lose_response,times=1)
        dialog.get_by_role('button',name='Queue reviewed reference run',exact=True).click()
        expect(owner.get_by_text('A reference queue request is awaiting confirmation.',exact=False)).to_be_visible()
        dialog.get_by_role('button',name='Cancel',exact=True).click()
        owner.reload()
        owner.get_by_role('link',name='Agent execution',exact=True).click()
        expect(owner.get_by_role('button',name='Start durable run',exact=True)).to_be_disabled()
        if arrival=='committed':
            withdrawal={**message,'event_type':'evidence.withdrawn','revision':2,'withdraws_revision':1,'reason':'review_revoked'}
            withdrawal.pop('review_ref')
            assert call(owner,origin,BASE+'/events','POST',withdrawal).status == 200
            owner.get_by_role('button',name='Recover reference run',exact=True).click()
            expect(owner.get_by_text('Original reference run recovered unchanged.',exact=False)).to_be_visible()
            runs=call(owner,origin,'/v1/agent-runs').json()['items']
            assert len(runs)==1 and runs[0]['id']==sent['id']
        else:
            owner.get_by_role('button',name='Cancel pending reference intent',exact=True).click()
            expect(owner.get_by_text('Pending reference intent cancelled.',exact=False)).to_be_visible()
            late=call(owner,origin,sent['path'],'POST',sent['body'],sent['key'])
            assert late.status==409 and late.json()['error']['code']=='REFERENCE_INTENT_CANCELLED'
            assert call(owner,origin,'/v1/agent-runs').json()['items']==[]
        expect(owner.get_by_role('button',name='Start durable run',exact=True)).to_be_enabled()
        assert ledger.count()==0
        browser.close()
