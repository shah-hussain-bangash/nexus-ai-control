"""Synthetic negative procurement outcomes against the production-built console.

Run with the candidate backend and backend/browser_tests on PYTHONPATH, a built
frontend, and the existing browser test dependencies. State is owned by pytest's
workspace fixture. Approval expiry/user revocation use direct fixture-only DB
updates, not a real IdP or elapsed-deadline acceptance test.
"""
import json
import os
import re
import time

import pytest
from playwright.sync_api import expect, sync_playwright
from sqlalchemy import select

from nexus.db import Action, Approval, Audit, User
from test_governed_purchase import capture_evidence, sign_in, workspace


def navigate(page, name):
    menu=page.get_by_role('button',name='Open navigation',exact=True)
    if menu.is_visible():menu.click()
    page.get_by_role('link',name=name,exact=isinstance(name,str)).click()


def guidance_contrast(region):
    return region.evaluate(r"""el => {
        const rgb = value => value.match(/[\d.]+/g).map(Number);
        const luminance = value => {
            const c=rgb(value).slice(0,3).map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4);
            return c[0]*.2126+c[1]*.7152+c[2]*.0722;
        };
        return ['h3','p'].map(tag=>{
            const node=el.querySelector(tag);let background=node;
            while(background.parentElement && (rgb(getComputedStyle(background).backgroundColor)[3]??1)<1) background=background.parentElement;
            const fg=luminance(getComputedStyle(node).color),bg=luminance(getComputedStyle(background).backgroundColor);
            return (Math.max(fg,bg)+.05)/(Math.min(fg,bg)+.05);
        });
    }""")


@pytest.mark.parametrize('width',[390,1440])
@pytest.mark.parametrize('scenario',['rejected','expired','reviewer_revoked'])
@pytest.mark.parametrize('theme',['light','dark'])
def test_negative_purchase_outcome(workspace,width,scenario,theme,record_testsuite_property):
    origin,password,ledger,stop_worker,restart_worker=workspace
    stop_worker()
    expected='blocked' if scenario=='reviewer_revoked' else scenario
    prefix=f'{scenario}-{width}-{theme}'
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('NEXUS_TEST_CHROMIUM') or None)
        owner=browser.new_page(viewport={'width':width,'height':1000})
        reviewer=browser.new_page(viewport={'width':width,'height':1000})
        errors=[]
        for page in [owner,reviewer]:
            page.add_init_script("localStorage.setItem('nexus.appearance', '"+theme+"');")
            page.on('pageerror',lambda error:errors.append(str(error)))
        sign_in(owner,origin,'owner@nexus.local',password)
        owner.get_by_role('button',name='Run governed action',exact=True).click()
        owner.locator('select[name="agent"]').select_option(label='Procurement Atlas')
        owner.locator('select[name="tool"]').select_option(label='Purchase requests')
        owner.locator('input[name="amount"]').fill('12500.00')
        owner.locator('input[name="purpose"]').fill(f'Synthetic {scenario} acceptance')
        with owner.expect_response(lambda r:r.url==origin+'/v1/console/actions' and r.request.method=='POST') as submitted:
            owner.get_by_role('button',name='Submit for policy evaluation',exact=True).click()
        assert submitted.value.status==202
        action=submitted.value.json();assert action['status']=='awaiting_approval'
        sign_in(reviewer,origin,'reviewer@nexus.local',password)
        navigate(reviewer,re.compile(r'^Human approvals'))
        if scenario=='expired':
            with workspace.factory.begin() as db:
                approval=db.scalar(select(Approval).where(Approval.action_id==action['id']))
                approval.expires=time.time()-1
            reviewer.reload()
            reviewer.get_by_label('Review status',exact=True).select_option('expired')
        card=reviewer.locator('.approval-card')
        expect(card).to_have_count(1)
        if scenario=='expired':
            expect(card).to_contain_text('Review window closed')
        card.get_by_role('button',name='Review request',exact=True).click()
        if scenario=='expired':
            expect(reviewer.get_by_role('button',name='Approve action',exact=True)).to_be_disabled()
            expect(reviewer.get_by_role('button',name='Reject',exact=True)).to_be_disabled()
            expect(reviewer.locator('.review-controls')).to_contain_text('This approval has expired and can no longer be decided.')
            expect(reviewer.locator('.review-controls')).to_contain_text('If the purchase is still needed, the requester must submit a new governed request for independent review.')
            expect(reviewer.get_by_label('Decision note',exact=True)).to_be_disabled()
            review_contrast=guidance_contrast(reviewer.locator('.review-controls'))
            assert min(review_contrast)>=4.5
            record_testsuite_property('expired_review_contrast.'+prefix,json.dumps(review_contrast))
            assert reviewer.evaluate('document.documentElement.scrollWidth <= innerWidth')
            reviewer.locator('.review-controls').scroll_into_view_if_needed()
            capture_evidence(reviewer,prefix+'-review.png')
            reviewer.get_by_role('button',name='Close dialog',exact=True).click()
        else:
            reviewer.locator('textarea[name="comment"]').fill('Independent synthetic negative-outcome review.')
            capture_evidence(reviewer,prefix+'-review.png')
            with reviewer.expect_response(lambda r:r.url.endswith('/decision') and r.request.method=='POST') as decided:
                button='Reject' if scenario=='rejected' else 'Approve action'
                reviewer.get_by_role('button',name=button,exact=True).click()
            assert decided.value.status==200
            if scenario=='reviewer_revoked':
                with workspace.factory.begin() as db:
                    user=db.scalar(select(User).where(User.email=='reviewer@nexus.local'))
                    user.active=0
        assert ledger.count()==0
        restart_worker()
        # Worker restart is controlled, before dispatch; not abrupt-crash evidence.
        deadline=time.monotonic()+15
        while time.monotonic()<deadline:
            with workspace.factory() as db:status=db.get(Action,action['id']).status
            if status==expected:break
            time.sleep(.1)
        assert status==expected
        navigate(owner,'Execution ledger')
        row=owner.get_by_role('row').filter(has_text='ACT-'+action['id'][:8].upper())
        expect(row).to_contain_text(expected.replace('_',' ').title())
        owner.get_by_label('Outcome',exact=True).select_option(expected)
        expect(row).to_be_visible()
        row.focus();row.press('Enter')
        expect(owner.get_by_text('Action evidence',exact=True)).to_be_visible()
        event={'rejected':'approval.rejected','expired':'approval.expired','reviewer_revoked':'execution.blocked'}[scenario]
        expect(owner.get_by_text(event.replace('.',' ').title(),exact=True)).to_be_visible()
        expect(owner.locator('.timeline-event.evidence-verified')).to_have_count(0)
        if scenario=='expired':
            explanation=owner.get_by_role('region',name='Approval expired',exact=True)
            expect(explanation).to_contain_text('This approval has expired and can no longer be decided.')
            expect(explanation).to_contain_text('If the purchase is still needed, the requester must submit a new governed request for independent review.')
            evidence_contrast=guidance_contrast(explanation)
            assert min(evidence_contrast)>=4.5
            record_testsuite_property('expired_evidence_contrast.'+prefix,json.dumps(evidence_contrast))
        if scenario=='reviewer_revoked':
            explanation=owner.get_by_role('region',name='Dispatch stopped',exact=True)
            expect(explanation).to_contain_text('Dispatch stopped before the business call')
            expect(explanation).to_contain_text('Review current access, approval, policy and request details')
            expect(explanation.get_by_text('DISPATCH_AUTHORIZATION_CHANGED',exact=True)).to_be_visible()
            contrast=explanation.evaluate("""el => {
                const rgb = value => value.match(/[\\d.]+/g).map(Number);
                const luminance = value => {
                    const c=rgb(value).slice(0,3).map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4);
                    return c[0]*.2126+c[1]*.7152+c[2]*.0722;
                };
                return ['h3','p','code'].map(tag=>{
                    const node=el.querySelector(tag);let background=node;
                    while(background.parentElement && (rgb(getComputedStyle(background).backgroundColor)[3]??1)<1) background=background.parentElement;
                    const fg=luminance(getComputedStyle(node).color), bg=luminance(getComputedStyle(background).backgroundColor);
                    return (Math.max(fg,bg)+.05)/(Math.min(fg,bg)+.05);
                });
            }""")
            assert min(contrast)>=4.5
            record_testsuite_property('blocked_explanation_contrast.'+prefix,json.dumps(contrast))
        assert owner.evaluate('document.documentElement.scrollWidth <= innerWidth')
        capture_evidence(owner,prefix+'-evidence.png')
        with workspace.factory() as db:
            saved=db.get(Action,action['id'])
            approval=db.scalar(select(Approval).where(Approval.action_id==action['id']))
            events=list(db.scalars(select(Audit.event).where(Audit.action_id==action['id']).order_by(Audit.created)))
            assert saved.status==expected and saved.attempts in (0,1) and not saved.external_ref
            assert approval.status==('approved' if scenario=='reviewer_revoked' else scenario)
            assert events.count(event)==1 and 'execution.started' not in events and 'execution.verified' not in events
            facts={'scenario':scenario,'width':width,'theme':theme,'action_status':saved.status,'approval_status':approval.status,'attempts':saved.attempts,'mock_dispatch_calls':ledger.count(),'audit_events':events,'browser_errors':errors,'fixture_change':{'expired':'Approval.expires set before current time after submission','reviewer_revoked':'User.active=0 after approval and before worker restart'}.get(scenario,'none; UI reviewer rejection')}
        assert ledger.count()==0 and not errors
        record_testsuite_property('negative_purchase.'+prefix,json.dumps(facts,sort_keys=True))
        browser.close()
