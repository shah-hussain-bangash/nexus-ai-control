"""Reviewed UI revocation preserves source boundaries and exact-delivery recovery."""
import os
import pytest
from playwright.sync_api import expect,sync_playwright
from test_governed_purchase import workspace,sign_in
from test_reference_console import call,BASE,prepare_request,wait_run
from test_reference_publisher import setup_publication,TEXT
from test_reference_access import access_panel,save_change


def publish_ui(owner,reviewer,origin):
    panel,admin=setup_publication(owner,reviewer,origin)
    with owner.expect_response(lambda r:r.url.endswith(BASE+'/events') and r.request.method=='POST') as published:
        panel.get_by_role('button',name='Publish reviewed reference metadata',exact=True).click()
    assert published.value.status==200
    expect(panel.get_by_label('Reference publication receipt',exact=True)).to_be_visible()
    return published.value.json()['evidence_id'],published.value.request.post_data_json,admin


def prepare_withdrawal(page,evidence_id):
    panel=page.get_by_role('region',name='Published reference evidence',exact=True)
    panel.get_by_role('button',name='Refresh published reference evidence',exact=True).click()
    panel.get_by_role('button',name='Review withdrawal for '+evidence_id,exact=True).click()
    panel.get_by_role('combobox',name='Reference withdrawal reason').select_option('review_revoked')
    panel.get_by_role('button',name='Preview reference withdrawal',exact=True).click()
    review=panel.get_by_role('region',name='Exact reference withdrawal review',exact=True)
    review.get_by_label('I reviewed this exact evidence revision and withdrawal reason.',exact=True).check()
    return panel,review


def delete_selected_document(page):
    page.get_by_role('button',name='Delete document',exact=True).click()
    dialog=page.get_by_role('dialog',name='Delete this document?',exact=True)
    dialog.get_by_label('Access / deletion note',exact=True).fill('Remove synthetic evidence after its reference review.')
    dialog.get_by_role('button',name='Confirm deletion',exact=True).click()
    expect(dialog).to_have_count(0)


def test_reviewed_withdrawal_prevents_checkpoint_approval_without_dispatch(workspace):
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
        wait_run(owner,origin,queued.value.json()['id'],'waiting_review')
        owner.get_by_role('link',name='Document library',exact=True).click()
        panel,review=prepare_withdrawal(owner,evidence_id)
        with owner.expect_response(lambda r:r.url.endswith(BASE+'/events') and r.request.method=='POST') as withdrawn:
            review.get_by_role('button',name='Withdraw reviewed reference evidence',exact=True).click()
        assert withdrawn.value.status==200 and withdrawn.value.json()['status']=='withdrawn'
        expect(panel.get_by_text('Withdrawal receipt confirmed for evidence',exact=False)).to_be_visible()
        assert not call(owner,origin,BASE+'/'+evidence_id).json()['evidence_current']
        reviewer.get_by_role('link',name='Agent execution',exact=True).click()
        reviewer.get_by_role('button',name='Approve checkpoint',exact=True).click()
        reviewer.get_by_label('Operator / decision note',exact=True).fill('Simulated review must refuse withdrawn evidence.')
        with reviewer.expect_response(lambda r:r.url.endswith('/decision') and r.request.method=='POST') as decision:
            reviewer.get_by_role('button',name='Confirm approve',exact=True).click()
        assert decision.value.status==409
        assert ledger.count()==0
        browser.close()


@pytest.mark.parametrize('arrival',['committed','not_arrived'])
def test_withdrawal_lost_reply_survives_reload_revoked_producer_and_deleted_source(workspace,arrival):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        owner,reviewer=browser.new_page(),browser.new_page()
        sign_in(owner,origin,'owner@nexus.local',password)
        sign_in(reviewer,origin,'reviewer@nexus.local',password)
        evidence_id,_,admin=publish_ui(owner,reviewer,origin)
        if arrival=='not_arrived':delete_selected_document(owner)
        panel,review=prepare_withdrawal(owner,evidence_id)
        captured={}
        def lose_reply(route):
            captured['body']=route.request.post_data_json
            if arrival=='committed':
                response=route.fetch()
                assert response.status==200,response.text()
                captured['id']=response.json()['id']
            route.abort()
        owner.route('**/reference-evidence/events',lose_reply,times=1)
        review.get_by_role('button',name='Withdraw reviewed reference evidence',exact=True).click()
        expect(panel.get_by_text('Original withdrawal delivery awaiting confirmation:',exact=False)).to_be_visible()
        raw=owner.evaluate("Object.entries(sessionStorage).filter(([key])=>key.includes('.reference-withdrawal.')).map(([,value])=>value)")
        assert len(raw)==1 and TEXT not in raw[0]
        owner.reload()
        owner.get_by_role('link',name='Document library',exact=True).click()
        panel=owner.get_by_role('region',name='Published reference evidence',exact=True)
        expect(panel.get_by_role('button',name='Retry original withdrawal delivery',exact=True)).to_be_enabled()
        access=access_panel(owner)
        save_change(owner,access,admin,False,True)
        owner.get_by_role('link',name='Document library',exact=True).click()
        panel=owner.get_by_role('region',name='Published reference evidence',exact=True)
        with owner.expect_response(lambda r:r.url.endswith(BASE+'/events') and r.request.method=='POST') as retried:
            panel.get_by_role('button',name='Retry original withdrawal delivery',exact=True).click()
        if arrival=='committed':
            assert retried.value.status==200 and retried.value.json()['id']==captured['id']
            assert retried.value.json()['replayed']
        else:
            assert retried.value.status==403
            access=access_panel(owner)
            save_change(owner,access,admin,True,True)
            owner.get_by_role('link',name='Document library',exact=True).click()
            panel=owner.get_by_role('region',name='Published reference evidence',exact=True)
            with owner.expect_response(lambda r:r.url.endswith(BASE+'/events') and r.request.method=='POST') as resolved:
                panel.get_by_role('button',name='Retry original withdrawal delivery',exact=True).click()
            assert resolved.value.status==200 and resolved.value.json()['revision']==2
        expect(panel.get_by_text('Withdrawal receipt confirmed for evidence',exact=False)).to_be_visible()
        history=call(owner,origin,BASE+'/published').json()['items']
        assert len(history)==1 and history[0]['revision']==2 and history[0]['status']=='withdrawn'
        assert owner.evaluate("Object.keys(sessionStorage).filter(key=>key.includes('.reference-withdrawal.')).length")==0
        assert ledger.count()==0
        browser.close()


def test_stale_withdrawal_is_not_reported_as_success_and_requires_review_of_new_revision(workspace):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        owner,reviewer=browser.new_page(),browser.new_page()
        sign_in(owner,origin,'owner@nexus.local',password)
        sign_in(reviewer,origin,'reviewer@nexus.local',password)
        evidence_id,original,_=publish_ui(owner,reviewer,origin)
        panel,review=prepare_withdrawal(owner,evidence_id)
        next_review={**original,'revision':2,'review_ref':'synthetic-concurrent-review'}
        assert call(owner,origin,BASE+'/events','POST',next_review).status==200
        with owner.expect_response(lambda r:r.url.endswith(BASE+'/events') and r.request.method=='POST') as refused:
            review.get_by_role('button',name='Withdraw reviewed reference evidence',exact=True).click()
        assert refused.value.status==409
        refused_body=refused.value.request.post_data_json
        expect(panel.get_by_text('This attempt is not a confirmed withdrawal.',exact=False)).to_be_visible()
        current=call(owner,origin,BASE+'/published').json()['items'][0]
        assert current['revision']==2 and current['status']=='reviewed'
        panel,review=prepare_withdrawal(owner,evidence_id)
        with owner.expect_response(lambda r:r.url.endswith(BASE+'/events') and r.request.method=='POST') as withdrawn:
            review.get_by_role('button',name='Withdraw reviewed reference evidence',exact=True).click()
        assert withdrawn.value.status==200 and withdrawn.value.json()['revision']==3
        assert call(owner,origin,BASE+'/events','POST',refused_body).status==409
        assert call(owner,origin,BASE+'/published').json()['items'][0]['revision']==3
        assert ledger.count()==0
        browser.close()
