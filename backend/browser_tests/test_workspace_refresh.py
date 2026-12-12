"""Partial read failures and superseded refreshes against a disposable real API."""
import json
import os

import httpx
from playwright.sync_api import expect, sync_playwright
from test_governed_purchase import workspace, sign_in, capture_evidence


def test_stalled_registry_read_times_out_without_blocking_healthy_sources_and_recovers(workspace, record_testsuite_property):
    origin,password,ledger,stop_worker,_=workspace;stop_worker()
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page(viewport={'width':1440,'height':1000});errors=[];aborted=[];held=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.on('requestfailed',lambda request:aborted.append(request.url) if request.url.endswith('/v1/agents') else None)
        stall=True
        def registry(route):
            if stall:held.append(route)
            else:route.continue_()
        page.route('**/v1/agents',registry)
        sign_in(page,origin,'owner@nexus.local',password)
        page.get_by_role('link',name='Agent registry',exact=True).click()
        expect(page.get_by_role('heading',name='Loading workspace data…',exact=True)).to_be_visible()
        expect(page.get_by_role('heading',name='Workspace data unavailable',exact=True)).to_be_visible(timeout=15000)
        expect(page.get_by_role('alert')).to_contain_text('Agent registry')
        expect(page.locator('.content-footer time')).to_have_count(1)
        expect(page.get_by_role('button',name='Register agent',exact=True)).to_have_count(0)
        assert len(held)==1 and len(aborted)==1
        capture_evidence(page,'refresh-deadline-unavailable.png')
        stall=False
        page.get_by_role('button',name='Refresh workspace',exact=True).click()
        expect(page.get_by_role('alert')).to_have_count(0)
        expect(page.get_by_text('Procurement Atlas',exact=True)).to_be_visible()
        capture_evidence(page,'refresh-deadline-recovered.png')
        assert not errors and ledger.count()==0
        record_testsuite_property('workspace_refresh.stalled_read_deadline_ms',8000)
        record_testsuite_property('workspace_refresh.cancelled_registry_requests',len(aborted))
        browser.close()


def test_partial_reads_keep_healthy_and_cached_data_and_recover(workspace, record_testsuite_property):
    origin,password,ledger,stop_worker,_=workspace;stop_worker()
    with httpx.Client(base_url=origin,trust_env=False,timeout=10) as client:
        assert client.post('/auth/local/login',json={'email':'owner@nexus.local','password':password}).status_code==200
        csrf=client.get('/v1/me').json()['csrf']
        agent=next(r for r in client.get('/v1/agents').json() if r['name']=='Procurement Atlas')
        tool=next(r for r in client.get('/v1/tools').json() if r['kind']=='purchase')
        action=client.post('/v1/console/actions',headers={'X-CSRF-Token':csrf,'Idempotency-Key':'partial-refresh-source'},json={
            'agent_id':agent['id'],'tool_id':tool['id'],'request':{'action':'purchase:create','resource':'purchase_requests',
            'arguments':{'supplier_id':'SUP-DEMO-104','amount':'50000.00','currency':'USD','purpose':'Synthetic partial refresh'},'simulation':'normal'}})
        assert action.status_code==202 and action.json()['status']=='denied'
        reference='ACT-'+action.json()['id'][:8].upper()
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page(viewport={'width':1440,'height':1000});errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        failed={'operations':True,'agents':False,'overview':False}
        def source(route):
            key=route.request.url.rsplit('/',1)[-1]
            if failed[key]:route.fulfill(status=503,content_type='application/json',body='{"error":{"code":"SYNTHETIC_READ_OUTAGE","message":"Private synthetic diagnostic"}}')
            else:route.continue_()
        for key in failed:page.route('**/v1/'+key,source)
        sign_in(page,origin,'owner@nexus.local',password)
        expect(page.get_by_role('alert')).to_contain_text('Operations summary')
        expect(page.get_by_role('alert')).not_to_contain_text('Private synthetic diagnostic')
        expect(page.locator('.content-footer time')).to_have_count(1)
        page.get_by_role('link',name='Agent registry',exact=True).click()
        expect(page.get_by_text('Procurement Atlas',exact=True)).to_be_visible()
        failed['agents']=True
        with page.expect_response(lambda response:response.url.endswith('/v1/agents') and response.status==503):
            page.get_by_role('button',name='Refresh workspace',exact=True).click()
        expect(page.get_by_role('alert')).to_contain_text('Agent registry')
        expect(page.get_by_text('Procurement Atlas',exact=True)).to_be_visible()
        capture_evidence(page,'refresh-cached-agent.png')
        failed['operations']=failed['agents']=False
        page.get_by_role('button',name='Refresh workspace',exact=True).click()
        expect(page.get_by_role('alert')).to_have_count(0)
        previous=page.locator('.content-footer time').get_attribute('datetime')
        failed['overview']=True
        page.get_by_role('button',name='Refresh workspace',exact=True).click()
        expect(page.get_by_role('alert')).to_contain_text('Workspace overview')
        expect(page.locator('.content-footer time')).to_have_attribute('datetime',previous)
        expect(page.locator('.content-footer')).to_contain_text('(refresh failed)')
        capture_evidence(page,'refresh-overview-stale.png')
        failed['overview']=False;failed['agents']=True
        page.reload()
        expect(page.get_by_role('heading',name='Workspace data unavailable',exact=True)).to_be_visible()
        expect(page.get_by_text('Procurement Atlas',exact=True)).to_have_count(0)
        expect(page.get_by_role('button',name='Register agent',exact=True)).to_have_count(0)
        page.get_by_role('link',name='Execution ledger',exact=True).click()
        expect(page.get_by_role('row').filter(has_text=reference)).to_be_visible()
        expect(page.get_by_role('button',name='Run governed action',exact=True)).to_be_disabled()
        capture_evidence(page,'refresh-independent-ledger.png')
        failed['agents']=False
        page.get_by_role('button',name='Refresh workspace',exact=True).click()
        expect(page.get_by_role('alert')).to_have_count(0)
        page.get_by_role('link',name='Agent registry',exact=True).click()
        expect(page.get_by_text('Procurement Atlas',exact=True)).to_be_visible()
        assert not errors and ledger.count()==0
        record_testsuite_property('workspace_refresh.partial_read_recovery',True)
        record_testsuite_property('workspace_refresh.synthetic_downstream_effects',ledger.count())
        browser.close()


def test_superseded_workspace_response_cannot_roll_back_newer_snapshot(workspace, record_testsuite_property):
    origin,password,ledger,stop_worker,_=workspace;stop_worker()
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        page=browser.new_page(viewport={'width':1440,'height':1000});errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        sign_in(page,origin,'owner@nexus.local',password)
        expect(page.locator('.content-footer time')).to_have_count(1)
        held=[];calls=0
        def delayed(route):
            nonlocal calls
            calls+=1;response=route.fetch();data=response.json()
            data['actions']=111 if calls==1 else 222
            data['updated']=1796644800 if calls==1 else 1796644860
            if calls==1:held.append((route,data))
            else:route.fulfill(response=response,body=json.dumps(data))
        page.route('**/v1/overview',delayed)
        with page.expect_request(lambda request:request.url.endswith('/v1/overview')):
            page.get_by_role('button',name='Refresh workspace',exact=True).click()
        page.get_by_role('button',name='Refresh workspace',exact=True).click()
        expect(page.locator('.content-footer time')).to_have_attribute('datetime','2026-12-07T12:01:00.000Z')
        assert len(held)==1
        with page.expect_response(lambda response:response.url.endswith('/v1/overview')):
            route,data=held.pop();route.fulfill(status=200,content_type='application/json',body=json.dumps(data))
        page.wait_for_load_state('networkidle')
        expect(page.locator('.content-footer time')).to_have_attribute('datetime','2026-12-07T12:01:00.000Z')
        capture_evidence(page,'refresh-newer-snapshot-wins.png')
        assert not errors and ledger.count()==0
        record_testsuite_property('workspace_refresh.superseded_snapshot_ignored',True)
        browser.close()
