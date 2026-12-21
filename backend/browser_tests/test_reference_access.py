"""Synthetic account administration through the built console and current backend API."""
import os
import pytest
from playwright.sync_api import expect, sync_playwright
from test_governed_purchase import workspace, sign_in
from test_reference_console import call, seed_reference, BASE


def directory(page, origin):
    response=call(page,origin,'/v1/member-admin')
    assert response.status==200,response.text()
    return response.json()['items']


def access_panel(page):
    page.get_by_role('link',name='Workspace settings',exact=True).click()
    panel=page.get_by_role('region',name='Reference application access',exact=True)
    expect(panel.get_by_role('button',name='Refresh reference access',exact=True)).to_be_enabled()
    return panel


def open_change(page,panel,member,producer,consumer):
    panel.get_by_role('button',name='Review reference access for '+member['name'],exact=True).click()
    dialog=page.get_by_role('dialog',name='Review reference application access',exact=True)
    dialog.get_by_label('Producer access',exact=True).set_checked(producer)
    dialog.get_by_label('Consumer access',exact=True).set_checked(consumer)
    dialog.get_by_label('Reference access change reason',exact=True).fill('Explicitly reviewed the synthetic member and exact grants.')
    dialog.get_by_label('I reviewed this member, environment and exact reference access change.',exact=True).check()
    return dialog


def save_change(page,panel,member,producer,consumer):
    dialog=open_change(page,panel,member,producer,consumer)
    with page.expect_response(lambda r:'/reference-evidence/entitlements/' in r.url and r.request.method=='PUT') as result:
        dialog.get_by_role('button',name='Save reviewed reference access',exact=True).click()
    assert result.value.status==200,result.value.text()
    expect(page.get_by_role('dialog')).to_have_count(0)
    expect(panel.get_by_text('Reference access change recorded. Current saved access is shown below.',exact=True)).to_be_visible()
    return result.value.json()


def test_explicit_ui_grants_and_revocation_do_not_restore_old_evidence_or_grant_native_access(workspace):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        owner,reviewer=browser.new_page(),browser.new_page()
        errors=[]
        for page in (owner,reviewer):page.on('pageerror',lambda e:errors.append(str(e)))
        sign_in(owner,origin,'owner@nexus.local',password)
        sign_in(reviewer,origin,'reviewer@nexus.local',password)
        members=directory(owner,origin)
        subject=next(m for m in members if m['role']=='approver')
        admin=next(m for m in members if m['role']=='owner')
        panel=access_panel(owner)
        assert call(owner,origin,BASE+'/entitlements').json()['items']==[]
        expect(panel.get_by_role('row').filter(has_text=admin['email'])).to_contain_text('No saved grant')
        assert save_change(owner,panel,admin,True,True)['version']==1
        assert save_change(owner,panel,subject,False,True)['version']==1
        evidence=seed_reference(owner,reviewer,origin,configure_grants=False)
        assert call(owner,origin,BASE).json()['items'][0]['evidence_current']
        assert save_change(owner,panel,subject,False,False)['version']==2
        assert call(reviewer,origin,BASE).status==403
        assert call(owner,origin,BASE).json()['items'][0]['evidence_current']
        assert save_change(owner,panel,subject,False,True)['version']==3
        assert not call(reviewer,origin,BASE).json()['items'][0]['evidence_current']
        assert call(owner,origin,BASE).json()['items'][0]['evidence_current']
        assert save_change(owner,panel,admin,False,True)['version']==2
        assert not call(owner,origin,BASE).json()['items'][0]['evidence_current']
        assert save_change(owner,panel,admin,True,True)['version']==3
        assert not call(owner,origin,BASE).json()['items'][0]['evidence_current']
        renewed={**evidence,'revision':2,'review_ref':'synthetic-fresh-browser-review'}
        assert call(owner,origin,BASE+'/events','POST',renewed).status==200
        assert call(owner,origin,BASE).json()['items'][0]['evidence_current']
        assert call(reviewer,origin,BASE).json()['items'][0]['evidence_current']
        reviewer.get_by_role('link',name='Workspace settings',exact=True).click()
        expect(reviewer.get_by_role('region',name='Reference application access',exact=True)).to_have_count(0)
        forbidden=call(reviewer,origin,BASE+'/entitlements/'+subject['id'],'PUT',
            {'expected_version':3,'producer':True,'consumer':True,'note':'Not an administrator.'})
        assert forbidden.status==403
        assert ledger.count()==0 and errors==[]
        browser.close()


def test_stale_access_review_requires_refresh_and_does_not_overwrite_a_newer_grant(workspace):
    origin,password,_=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        first,second=browser.new_page(),browser.new_page()
        for page in (first,second):sign_in(page,origin,'owner@nexus.local',password)
        subject=next(m for m in directory(first,origin) if m['role']=='approver')
        one,two=access_panel(first),access_panel(second)
        stale=open_change(second,two,subject,False,True)
        save_change(first,one,subject,True,False)
        with second.expect_response(lambda r:'/reference-evidence/entitlements/' in r.url and r.request.method=='PUT') as rejected:
            stale.get_by_role('button',name='Save reviewed reference access',exact=True).click()
        assert rejected.value.status==409
        expect(stale.get_by_text('Reference access changed while you were reviewing.',exact=False)).to_be_visible()
        expect(stale.get_by_role('button',name='Save reviewed reference access',exact=True)).to_be_disabled()
        stale.get_by_role('button',name='Close review',exact=True).click()
        two.get_by_role('button',name='Refresh reference access',exact=True).click()
        row=two.get_by_role('row').filter(has_text=subject['email'])
        expect(row.get_by_role('button',name='Review reference access for '+subject['name'],exact=True)).to_be_enabled()
        saved=call(first,origin,BASE+'/entitlements').json()['items'][0]
        assert saved['version']==1 and saved['producer'] and not saved['consumer']
        browser.close()


@pytest.mark.parametrize('arrival',['committed','not_arrived'])
def test_lost_access_save_is_refreshed_without_resend_and_late_old_version_cannot_overwrite(workspace,arrival):
    origin,password,ledger=workspace
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page()
        sign_in(page,origin,'owner@nexus.local',password)
        subject=next(m for m in directory(page,origin) if m['role']=='approver')
        panel=access_panel(page)
        dialog=open_change(page,panel,subject,True,False)
        sent=[]
        def lose_reply(route):
            sent.append(route.request.post_data_json)
            if arrival=='committed':
                response=route.fetch()
                assert response.status==200,response.text()
            route.abort()
        page.route('**/reference-evidence/entitlements/*',lose_reply,times=1)
        dialog.get_by_role('button',name='Save reviewed reference access',exact=True).click()
        expect(dialog.get_by_text('The outcome may be unconfirmed.',exact=False)).to_be_visible()
        expect(dialog.get_by_role('button',name='Save reviewed reference access',exact=True)).to_be_disabled()
        assert len(sent)==1
        dialog.get_by_role('button',name='Close review',exact=True).click()
        panel.get_by_role('button',name='Refresh reference access',exact=True).click()
        row=panel.get_by_role('row').filter(has_text=subject['email'])
        expect(row.get_by_role('button',name='Review reference access for '+subject['name'],exact=True)).to_be_enabled()
        saved=call(page,origin,BASE+'/entitlements').json()['items']
        assert len(sent)==1
        if arrival=='committed':
            assert len(saved)==1 and saved[0]['version']==1 and saved[0]['producer']
        else:
            assert saved==[]
            assert save_change(page,panel,subject,False,True)['version']==1
            late=call(page,origin,BASE+'/entitlements/'+subject['id'],'PUT',sent[0])
            assert late.status==409
            latest=call(page,origin,BASE+'/entitlements').json()['items'][0]
            assert latest['version']==1 and not latest['producer'] and latest['consumer']
        assert ledger.count()==0
        browser.close()
