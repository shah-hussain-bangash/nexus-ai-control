"""Reviewed revision changes keep original identities and never revive prior workflow pins."""
import os
import re
import pytest
from playwright.sync_api import expect,sync_playwright
from test_governed_purchase import workspace,sign_in
from test_reference_console import call,BASE,prepare_request,wait_run
from test_reference_access import access_panel,directory,save_change
from test_reference_withdrawal import publish_ui,prepare_withdrawal


def prepare_revision(owner,origin,evidence_id):
    history=owner.get_by_role('region',name='Published reference evidence',exact=True)
    history.get_by_role('button',name='Review next revision for '+evidence_id,exact=True).click()
    panel=owner.get_by_role('region',name='Reference evidence publication',exact=True)
    expect(panel.get_by_role('heading',name='Review next reference revision',exact=True)).to_be_visible()
    panel.get_by_role('button',name='Read publication passage',exact=True).click()
    expect(panel.get_by_label('Publication source passage',exact=True)).to_be_visible()
    for person in directory(owner,origin):
        if person['role'] in ('owner','approver'):
            panel.get_by_label('Consumer: '+person['name'],exact=True).check()
    panel.get_by_role('button',name='Preview publication metadata',exact=True).click()
    review=panel.get_by_role('region',name='Exact reference publication review',exact=True)
    review.get_by_label('I reviewed this passage, the selected recipients and exact reference metadata.',exact=True).check()
    return panel,review


def submit_review(owner,panel):
    with owner.expect_response(lambda r:r.url.endswith(BASE+'/events') and r.request.method=='POST') as result:
        panel.get_by_role('button',name='Publish reviewed reference metadata',exact=True).click()
    return result.value


def test_new_review_after_withdrawal_pins_current_source_without_reviving_old_workflow(workspace):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        owner,reviewer=browser.new_page(),browser.new_page()
        sign_in(owner,origin,'owner@nexus.local',password)
        sign_in(reviewer,origin,'reviewer@nexus.local',password)
        evidence_id,_,_=publish_ui(owner,reviewer,origin)
        dialog=prepare_request(owner)
        with owner.expect_response(lambda r:r.url.endswith('/proposal/queue')) as queued:
            dialog.get_by_role('button',name='Queue reviewed reference run',exact=True).click()
        assert queued.value.status==201
        old=queued.value.json()
        wait_run(owner,origin,old['id'],'waiting_review')
        owner.get_by_role('link',name='Document library',exact=True).click()
        history,withdrawal=prepare_withdrawal(owner,evidence_id)
        withdrawal.get_by_role('button',name='Withdraw reviewed reference evidence',exact=True).click()
        expect(history.get_by_text('Withdrawal receipt confirmed for evidence',exact=False)).to_be_visible()
        owner.get_by_role('region',name='Authorized documents',exact=True).get_by_role('button').filter(has_text='Synthetic operator reference').click()
        owner.get_by_role('button',name='Replace content',exact=True).click()
        update=owner.get_by_role('dialog',name='Replace and reindex source content',exact=True)
        update.get_by_label('Document file',exact=True).set_input_files({'name':'operator-reference-v2.txt','mimeType':'text/plain',
            'buffer':'Synthetic reference passage: updated version two requires a fresh review. مصدر محدث للمراجعة.'.encode()})
        update.get_by_label('Content update note',exact=True).fill('Replace synthetic source before a fresh reference review.')
        update.get_by_role('button',name='Replace and reindex document',exact=True).click()
        expect(update).to_have_count(0)
        panel,review=prepare_revision(owner,origin,evidence_id)
        expect(review).to_contain_text('revision 3')
        result=submit_review(owner,panel)
        assert result.status==200,result.text()
        assert result.json()['evidence_id']==evidence_id and result.json()['revision']==3
        assert result.json()['source']['document_version']==2
        current=call(owner,origin,'/v1/agent-runs/'+old['id']).json()
        rejected=call(reviewer,origin,'/v1/agent-runs/'+old['id']+'/decision','POST',
            {'expected_version':current['version'],'decision':'approve','note':'Old pins must not revive after the fresh review.'})
        assert rejected.status==409
        assert ledger.count()==0
        dialog=prepare_request(owner)
        with owner.expect_response(lambda r:r.url.endswith('/proposal/queue')) as fresh:
            dialog.get_by_role('button',name='Queue reviewed reference run',exact=True).click()
        assert fresh.value.status==201,fresh.value.text()
        run=fresh.value.json()
        assert run['id']!=old['id'] and run['definition']['proposal_evidence']['handoff']['revision']==3
        wait_run(owner,origin,run['id'],'waiting_review')
        reviewer.get_by_role('link',name='Agent execution',exact=True).click()
        reviewer.get_by_role('button',name='Approve checkpoint',exact=True).click()
        reviewer.get_by_label('Operator / decision note',exact=True).fill('Simulated independent review of the new source revision.')
        reviewer.get_by_role('button',name='Confirm approve',exact=True).click()
        wait_run(owner,origin,run['id'],'waiting_action')
        reviewer.get_by_role('link',name=re.compile(r'^Human approvals(?:\s*\d+)?$')).click()
        reviewer.get_by_role('button',name='Review request',exact=True).click()
        reviewer.locator('textarea[name="comment"]').fill('Simulated purchase approval for current revision three.')
        reviewer.get_by_role('button',name='Approve action',exact=True).click()
        wait_run(owner,origin,run['id'],'succeeded')
        assert ledger.count()==1
        browser.close()


def test_stale_review_revision_needs_fresh_history_selection_and_never_changes_identity(workspace):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        owner,reviewer=browser.new_page(),browser.new_page()
        sign_in(owner,origin,'owner@nexus.local',password)
        sign_in(reviewer,origin,'reviewer@nexus.local',password)
        evidence_id,initial,_=publish_ui(owner,reviewer,origin)
        panel,_=prepare_revision(owner,origin,evidence_id)
        competing={**initial,'revision':2,'review_ref':'synthetic-competing-revision'}
        assert call(owner,origin,BASE+'/events','POST',competing).status==200
        refused=submit_review(owner,panel)
        assert refused.status==409
        expect(panel.get_by_text('No new reference review is confirmed.',exact=False)).to_be_visible()
        expect(panel.get_by_role('button',name='Preview publication metadata',exact=True)).to_be_disabled()
        history=owner.get_by_role('region',name='Published reference evidence',exact=True)
        history.get_by_role('button',name='Refresh published reference evidence',exact=True).click()
        panel,_=prepare_revision(owner,origin,evidence_id)
        accepted=submit_review(owner,panel)
        assert accepted.status==200 and accepted.json()['evidence_id']==evidence_id and accepted.json()['revision']==3
        assert call(owner,origin,BASE+'/events','POST',refused.request.post_data_json).status==409
        assert ledger.count()==0
        browser.close()


def reload_for_reference_recovery(page,origin):
    """Application readiness is separate from a nonessential resource's load event."""
    asset=origin+'/__synthetic_reload_pending_image'
    held={}
    def hold(route):
        held['route']=route
    page.route(asset,hold,times=1)
    # Start the resource from the new document, independently of HTTP cache,
    # the current hash route or an intercepted HTML response's representation.
    page.add_init_script("""
        document.addEventListener('DOMContentLoaded', () => {
            const image = document.createElement('img');
            image.id = 'synthetic-recovery-pending-image';
            image.hidden = true;
            image.alt = '';
            image.loading = 'eager';
            image.src = '/__synthetic_reload_pending_image';
            document.body.append(image);
        }, {once: true});
    """)
    with page.expect_request(asset) as requested:
        page.reload(wait_until='domcontentloaded')
    assert requested.value.resource_type=='image'
    expect(page.get_by_role('link',name='AI command center',exact=True)).to_be_visible()
    assert 'route' in held
    assert page.locator('#synthetic-recovery-pending-image').evaluate('(image) => !image.complete')
    assert page.evaluate('document.readyState')=='interactive'
    return held['route']


@pytest.mark.parametrize('arrival',['committed','not_arrived'])
def test_later_review_metadata_survives_reload_and_producer_revocation_without_duplicate_revision(workspace,arrival):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        owner,reviewer=browser.new_page(),browser.new_page()
        sign_in(owner,origin,'owner@nexus.local',password)
        sign_in(reviewer,origin,'reviewer@nexus.local',password)
        evidence_id,_,admin=publish_ui(owner,reviewer,origin)
        panel,_=prepare_revision(owner,origin,evidence_id)
        captured={}
        def lose_reply(route):
            captured['body']=route.request.post_data_json
            if arrival=='committed':
                response=route.fetch()
                assert response.status==200 and response.json()['revision']==2
                captured['id']=response.json()['id']
            route.abort()
        owner.route('**/reference-evidence/events',lose_reply,times=1)
        panel.get_by_role('button',name='Publish reviewed reference metadata',exact=True).click()
        expect(panel.get_by_text('Original metadata delivery awaiting confirmation:',exact=False)).to_be_visible()
        pending_image=reload_for_reference_recovery(owner,origin)
        owner.get_by_role('link',name='Document library',exact=True).click()
        access=access_panel(owner)
        save_change(owner,access,admin,False,True)
        owner.get_by_role('link',name='Document library',exact=True).click()
        panel=owner.get_by_role('region',name='Reference evidence publication',exact=True)
        with owner.expect_response(lambda r:r.url.endswith(BASE+'/events') and r.request.method=='POST') as recovered:
            panel.get_by_role('button',name='Retry original metadata delivery',exact=True).click()
        if arrival=='committed':
            assert recovered.value.status==200 and recovered.value.json()['id']==captured['id']
            assert recovered.value.json()['replayed']
        else:
            assert recovered.value.status==403
            access=access_panel(owner)
            save_change(owner,access,admin,True,True)
            owner.get_by_role('link',name='Document library',exact=True).click()
            panel=owner.get_by_role('region',name='Reference evidence publication',exact=True)
            with owner.expect_response(lambda r:r.url.endswith(BASE+'/events') and r.request.method=='POST') as retried:
                panel.get_by_role('button',name='Retry original metadata delivery',exact=True).click()
            assert retried.value.status==200 and retried.value.json()['revision']==2
        expect(panel.get_by_label('Reference publication receipt',exact=True)).to_be_visible()
        history=call(owner,origin,BASE+'/published').json()['items']
        assert len(history)==1 and history[0]['evidence_id']==evidence_id and history[0]['revision']==2
        assert ledger.count()==0
        # Both arrival cases must finish all recovery checks while the decorative image is pending.
        assert owner.evaluate('document.readyState')=='interactive'
        pending_image.fulfill(status=200,content_type='image/svg+xml',
            body='<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"/>')
        browser.close()
