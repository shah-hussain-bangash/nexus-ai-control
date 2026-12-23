"""Committed document refresh is a UI barrier before a new reference review."""
import json
import os
import time
import pytest
from playwright.sync_api import expect, sync_playwright
from test_governed_purchase import workspace,sign_in
from test_reference_console import call,BASE
from test_reference_withdrawal import publish_ui
from test_reference_revision import prepare_revision

V2='Synthetic reference passage: updated version two requires a fresh review. مصدر محدث للمراجعة.'

def held_reply(page,held):
    deadline=time.monotonic()+10
    while 'route' not in held and time.monotonic()<deadline:page.wait_for_timeout(25)
    assert 'route' in held and held['response'].status==200

def replacement(page):
    page.get_by_role('button',name='Replace content',exact=True).click()
    dialog=page.get_by_role('dialog',name='Replace and reindex source content',exact=True)
    dialog.get_by_label('Document file',exact=True).set_input_files(
        {'name':'operator-reference-v2.txt','mimeType':'text/plain','buffer':V2.encode()})
    dialog.get_by_label('Content update note',exact=True).fill('Replace the synthetic source before fresh review.')
    return dialog

def begin(playwright,origin,password):
    browser=playwright.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
    owner,reviewer=browser.new_page(),browser.new_page();errors=[]
    for page in (owner,reviewer):page.on('pageerror',lambda error:errors.append(str(error)))
    sign_in(owner,origin,'owner@nexus.local',password)
    sign_in(reviewer,origin,'reviewer@nexus.local',password)
    evidence,event,_=publish_ui(owner,reviewer,origin)
    return browser,owner,evidence,event['source']['document_id'],errors

def check_revision(owner,origin,evidence,document):
    with owner.expect_response(lambda r:r.url.endswith('/v1/documents/'+document+'/citations/2/1')) as read:
        panel,review=prepare_revision(owner,origin,evidence)
    assert read.value.status==200
    expect(panel.get_by_label('Publication source passage',exact=True)).to_contain_text(V2)
    expect(review).to_contain_text('version 2')
    records=call(owner,origin,BASE+'/published').json()['items']
    assert len(records)==1 and records[0]['revision']==1

@pytest.mark.parametrize('refresh',['ready','unavailable'])
def test_write_acknowledgement_waits_for_detail_refresh_and_never_reposts_on_read_failure(workspace,refresh):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser,owner,evidence,document,errors=begin(p,origin,password)
        dialog=replacement(owner);held={};updates=[]
        owner.on('request',lambda request:updates.append(request.url) if request.method=='PUT' and request.url.endswith('/content') else None)
        def hold(route):
            held['response']=route.fetch();held['route']=route
        owner.route('**/v1/documents/'+document,hold,times=1)
        with owner.expect_response(lambda r:r.url.endswith('/v1/documents/'+document+'/content')) as committed:
            dialog.get_by_role('button',name='Replace and reindex document',exact=True).click()
        assert committed.value.status==200
        held_reply(owner,held)
        assert held['response'].json()['version']==2
        expect(dialog).to_be_visible()
        expect(dialog.get_by_role('status')).to_contain_text('Write acknowledged.')
        expect(dialog.get_by_role('button',name='Refreshing indexed source…',exact=True)).to_be_disabled()
        publisher=owner.locator('section[aria-label="Reference evidence publication"]')
        expect(publisher.locator('button').filter(has_text='Read publication passage')).to_be_disabled()
        expect(publisher).to_contain_text('Inspect a document in the library below')
        if refresh=='ready':held['route'].fulfill(response=held['response'])
        else:held['route'].fulfill(status=503,content_type='application/json',
            body=json.dumps({'error':{'code':'SYNTHETIC_REFRESH_UNAVAILABLE','message':'Synthetic source detail refresh unavailable.'}}))
        expect(dialog).to_have_count(0)
        if refresh=='unavailable':
            expect(publisher.locator('button').filter(has_text='Read publication passage')).to_be_disabled()
            expect(owner.get_by_role('alert')).to_contain_text('Synthetic source detail refresh unavailable.')
            current=call(owner,origin,'/v1/documents/'+document)
            assert current.status==200 and current.json()['version']==2
            # Re-selecting is an explicit fresh GET; the acknowledged content PUT is never resent.
            owner.get_by_role('region',name='Authorized documents',exact=True).get_by_role('button').filter(has_text='operator-reference-v2').click()
        expect(publisher).to_contain_text('version 2')
        check_revision(owner,origin,evidence,document)
        assert len(updates)==1 and errors==[] and ledger.count()==0
        browser.close()

def test_pre_mutation_detail_reply_cannot_replace_the_refreshed_source(workspace):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser,owner,evidence,document,errors=begin(p,origin,password)
        held={}
        def hold(route):
            held['response']=route.fetch();held['route']=route
        owner.route('**/v1/documents/'+document,hold,times=1)
        owner.get_by_role('region',name='Authorized documents',exact=True).get_by_role('button').filter(has_text='Synthetic operator reference').click()
        held_reply(owner,held)
        assert held['response'].json()['version']==1
        dialog=replacement(owner)
        dialog.get_by_role('button',name='Replace and reindex document',exact=True).click()
        expect(dialog).to_have_count(0)
        publisher=owner.get_by_role('region',name='Reference evidence publication',exact=True)
        expect(publisher).to_contain_text('version 2')
        with owner.expect_response(lambda r:r.url==origin+'/v1/documents/'+document) as delivered:
            held['route'].fulfill(response=held['response'])
        delivered.value.finished()
        owner.evaluate('() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))')
        expect(publisher).to_contain_text('version 2')
        check_revision(owner,origin,evidence,document)
        assert errors==[] and ledger.count()==0
        browser.close()


def test_late_detail_reply_cannot_restore_a_successfully_deleted_source(workspace):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser,owner,evidence,document,errors=begin(p,origin,password)
        held={};deletions=[]
        owner.on('request',lambda request:deletions.append(request.url)
            if request.method=='DELETE' and request.url.endswith('/v1/documents/'+document) else None)
        def hold(route):
            held['response']=route.fetch();held['route']=route
        owner.route('**/v1/documents/'+document,hold,times=1)
        owner.get_by_role('region',name='Authorized documents',exact=True).get_by_role('button').filter(
            has_text='Synthetic operator reference').click()
        held_reply(owner,held)
        assert held['response'].json()['version']==1
        owner.get_by_role('button',name='Delete document',exact=True).click()
        dialog=owner.get_by_role('dialog',name='Delete this document?',exact=True)
        dialog.get_by_label('Access / deletion note',exact=True).fill('Delete the synthetic source after its detail was requested.')
        with owner.expect_response(lambda r:r.request.method=='DELETE' and r.url==origin+'/v1/documents/'+document) as deleted:
            dialog.get_by_role('button',name='Confirm deletion',exact=True).click()
        assert deleted.value.status==200
        expect(dialog).to_have_count(0)
        expect(owner.get_by_role('heading',name='Inspect an authorized source',exact=True)).to_be_visible()
        expect(owner.get_by_role('region',name='Authorized documents',exact=True)).to_contain_text('No documents in this view')
        with owner.expect_response(lambda r:r.request.method=='GET' and r.url==origin+'/v1/documents/'+document) as delivered:
            held['route'].fulfill(response=held['response'])
        delivered.value.finished()
        owner.evaluate('() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))')
        # The old successful GET must not repopulate content or re-enable review controls.
        expect(owner.get_by_role('heading',name='Inspect an authorized source',exact=True)).to_be_visible()
        expect(owner.locator('pre.live-document')).to_have_count(0)
        expect(owner.get_by_role('button',name='Replace content',exact=True)).to_have_count(0)
        publisher=owner.get_by_role('region',name='Reference evidence publication',exact=True)
        expect(publisher).to_contain_text('Inspect a document in the library below')
        expect(publisher.locator('button').filter(has_text='Read publication passage')).to_be_disabled()
        assert call(owner,origin,'/v1/documents/'+document+'/citations/1/1').status==404
        records=call(owner,origin,BASE+'/published').json()['items']
        assert len(records)==1 and records[0]['evidence_id']==evidence and records[0]['revision']==1
        assert len(deletions)==1 and errors==[] and ledger.count()==0
        browser.close()
