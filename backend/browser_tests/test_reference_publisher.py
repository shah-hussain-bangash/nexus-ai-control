"""Owner UI setup, metadata publication and original-delivery recovery; synthetic inputs only."""
import os
import re
import uuid
import pytest
from playwright.sync_api import expect,sync_playwright
from test_governed_purchase import workspace,sign_in
from test_reference_access import access_panel,directory,save_change
from test_reference_console import call,BASE,prepare_request,wait_run

TEXT='Synthetic reference passage: independently review the equipment purchase. مصدر تجريبي للمراجعة المستقلة.'


def setup_publication(owner,reviewer,origin):
    members=directory(owner,origin)
    admin=next(m for m in members if m['role']=='owner')
    subject=next(m for m in members if m['role']=='approver')
    access=access_panel(owner)
    save_change(owner,access,admin,True,True)
    save_change(owner,access,subject,False,True)
    owner.get_by_role('link',name='Document library',exact=True).click()
    owner.get_by_role('button',name='Upload text document',exact=True).click()
    dialog=owner.get_by_role('dialog',name='Upload and index a UTF-8 document',exact=True)
    dialog.get_by_label('Document file',exact=True).set_input_files(
        {'name':'operator-reference.txt','mimeType':'text/plain','buffer':TEXT.encode()})
    dialog.get_by_label('Document title',exact=True).fill('Synthetic operator reference')
    dialog.get_by_label('approver',exact=True).check()
    with owner.expect_response(lambda r:r.url.endswith('/v1/documents') and r.request.method=='POST') as uploaded:
        dialog.get_by_role('button',name='Upload and index document',exact=True).click()
    assert uploaded.value.status==201,uploaded.value.text()
    panel=owner.get_by_role('region',name='Reference evidence publication',exact=True)
    panel.get_by_role('button',name='Read publication passage',exact=True).click()
    expect(panel.get_by_label('Publication source passage',exact=True)).to_contain_text(TEXT)
    for member in (admin,subject):
        panel.get_by_label('Consumer: '+member['name'],exact=True).check()
    panel.get_by_role('button',name='Preview publication metadata',exact=True).click()
    review=panel.get_by_role('region',name='Exact reference publication review',exact=True)
    expect(review).to_be_visible()
    review.get_by_label('I reviewed this passage, the selected recipients and exact reference metadata.',exact=True).check()
    return panel,admin


def test_owner_can_set_up_source_and_publish_to_a_verified_synthetic_purchase_through_ui(workspace):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        owner,reviewer=browser.new_page(),browser.new_page()
        errors=[]
        for page in (owner,reviewer):page.on('pageerror',lambda e:errors.append(str(e)))
        sign_in(owner,origin,'owner@nexus.local',password)
        sign_in(reviewer,origin,'reviewer@nexus.local',password)
        panel,_=setup_publication(owner,reviewer,origin)
        with owner.expect_response(lambda r:r.url.endswith(BASE+'/events') and r.request.method=='POST') as sent:
            panel.get_by_role('button',name='Publish reviewed reference metadata',exact=True).click()
        assert sent.value.status==200,sent.value.text()
        expect(panel.get_by_label('Reference publication receipt',exact=True)).to_be_visible()
        assert len(call(owner,origin,BASE).json()['items'])==1 and ledger.count()==0
        dialog=prepare_request(owner)
        with owner.expect_response(lambda r:r.url.endswith('/proposal/queue')) as queued:
            dialog.get_by_role('button',name='Queue reviewed reference run',exact=True).click()
        assert queued.value.status==201,queued.value.text()
        run=queued.value.json()
        wait_run(owner,origin,run['id'],'waiting_review')
        assert ledger.count()==0
        reviewer.get_by_role('link',name='Agent execution',exact=True).click()
        reviewer.get_by_role('button',name='Approve checkpoint',exact=True).click()
        reviewer.get_by_label('Operator / decision note',exact=True).fill('Simulated independent source and purchase review.')
        reviewer.get_by_role('button',name='Confirm approve',exact=True).click()
        wait_run(owner,origin,run['id'],'waiting_action')
        assert ledger.count()==0
        reviewer.get_by_role('link',name=re.compile(r'^Human approvals(?:\s*\d+)?$')).click()
        reviewer.get_by_role('button',name='Review request',exact=True).click()
        reviewer.locator('textarea[name="comment"]').fill('Simulated independent second purchase approval.')
        reviewer.get_by_role('button',name='Approve action',exact=True).click()
        wait_run(owner,origin,run['id'],'succeeded')
        assert ledger.count()==1 and errors==[]
        browser.close()


@pytest.mark.parametrize('arrival',['committed','not_arrived'])
def test_original_publication_metadata_survives_reload_and_recovers_without_duplicate_event(workspace,arrival):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        owner,reviewer=browser.new_page(),browser.new_page()
        sign_in(owner,origin,'owner@nexus.local',password)
        sign_in(reviewer,origin,'reviewer@nexus.local',password)
        panel,admin=setup_publication(owner,reviewer,origin)
        captured={}
        def lose_reply(route):
            captured.update(body=route.request.post_data_json)
            if arrival=='committed':
                response=route.fetch()
                assert response.status==200,response.text()
                captured['id']=response.json()['id']
            route.abort()
        owner.route('**/reference-evidence/events',lose_reply,times=1)
        panel.get_by_role('button',name='Publish reviewed reference metadata',exact=True).click()
        expect(panel.get_by_text('Original metadata delivery awaiting confirmation:',exact=False)).to_be_visible()
        saved=owner.evaluate("Object.entries(sessionStorage).filter(([key])=>key.includes('.reference-publication.')).map(([,value])=>value)")
        assert len(saved)==1 and TEXT not in saved[0] and captured['body']['evidence_id'] in saved[0]
        owner.reload()
        owner.get_by_role('link',name='Document library',exact=True).click()
        panel=owner.get_by_role('region',name='Reference evidence publication',exact=True)
        expect(panel.get_by_role('button',name='Retry original metadata delivery',exact=True)).to_be_enabled()
        access=access_panel(owner)
        save_change(owner,access,admin,False,True)
        owner.get_by_role('link',name='Document library',exact=True).click()
        panel=owner.get_by_role('region',name='Reference evidence publication',exact=True)
        with owner.expect_response(lambda r:r.url.endswith(BASE+'/events') and r.request.method=='POST') as recovered:
            panel.get_by_role('button',name='Retry original metadata delivery',exact=True).click()
        if arrival=='committed':
            assert recovered.value.status==200 and recovered.value.json()['id']==captured['id']
            assert recovered.value.json()['replayed']
            fresh={**captured['body'],'evidence_id':str(uuid.uuid4())}
            assert call(owner,origin,BASE+'/events','POST',fresh).status==403
        else:
            assert recovered.value.status==403
            expect(panel.get_by_role('button',name='Retry original metadata delivery',exact=True)).to_be_enabled()
            access=access_panel(owner)
            save_change(owner,access,admin,True,True)
            owner.get_by_role('link',name='Document library',exact=True).click()
            panel=owner.get_by_role('region',name='Reference evidence publication',exact=True)
            with owner.expect_response(lambda r:r.url.endswith(BASE+'/events') and r.request.method=='POST') as retried:
                panel.get_by_role('button',name='Retry original metadata delivery',exact=True).click()
            assert retried.value.status==200 and retried.value.json()['evidence_id']==captured['body']['evidence_id']
        expect(panel.get_by_label('Reference publication receipt',exact=True)).to_be_visible()
        assert len(call(owner,origin,BASE).json()['items'])==1
        assert owner.evaluate("Object.keys(sessionStorage).filter(key=>key.includes('.reference-publication.')).length")==0
        assert ledger.count()==0
        browser.close()
