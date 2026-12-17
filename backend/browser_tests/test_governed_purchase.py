"""Authenticated Chromium regression test against the built console and a real worker."""

import os
import re
import secrets
import socket
import subprocess
import sys
import time
from pathlib import Path
from threading import Thread

import httpx
import pytest
import uvicorn
from playwright.sync_api import expect, sync_playwright

from nexus.app import create_app
from nexus.cli import seed
from nexus.config import Settings
from nexus.db import migrate


BACKEND = Path(__file__).resolve().parents[1]
FRONTEND = BACKEND.parent / "frontend" / "dist"


class DisposableWorkspace(tuple):
    def __repr__(self):
        return "<disposable browser workspace; credentials redacted>"


def capture_evidence(target, filename):
    directory = os.environ.get("NEXUS_BROWSER_EVIDENCE_DIR")
    if directory:
        destination = Path(directory)
        destination.mkdir(parents=True, exist_ok=True)
        target.screenshot(path=str(destination / filename))


@pytest.fixture
def workspace(tmp_path):
    assert (FRONTEND / "index.html").is_file(), "Build the frontend before running the browser test."
    password = secrets.token_urlsafe(24)
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        origin = f"http://127.0.0.1:{listener.getsockname()[1]}"
        settings = Settings(
            database_url=f"sqlite:///{(tmp_path / 'control.db').as_posix()}",
            mock_database=str(tmp_path / "business.db"),
            secret=secrets.token_urlsafe(48),
            agent_secret=secrets.token_urlsafe(48),
            origin=origin,
            frontend_dir=str(FRONTEND),
        )
        app = create_app(settings)
        migrate(app.state.engine, app.state.factory)
        assert seed(app.state.factory, password)

        env = {name: value for name, value in os.environ.items() if not name.startswith("NEXUS_")}
        env.update(
            PYTHONPATH=str(BACKEND),
            NEXUS_DATABASE_URL=settings.database_url,
            NEXUS_MOCK_DATABASE=settings.mock_database,
            NEXUS_SECRET=settings.secret,
            NEXUS_AGENT_SECRET=settings.agent_secret,
            NEXUS_ORIGIN=origin,
            NEXUS_MODE="local",
            NEXUS_POLICY_MODE="reference",
            NEXUS_BUSINESS_CONNECTOR="synthetic",
        )
        server = uvicorn.Server(uvicorn.Config(app, log_level="warning", timeout_graceful_shutdown=5))
        api = Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        with subprocess.Popen([sys.executable, "-m", "nexus.worker"], cwd=tmp_path, env=env) as worker:
            workers = [worker]
            def stop_worker():
                current = workers[-1]
                current.terminate()
                current.wait(timeout=5)
            def restart_worker():
                assert workers[-1].poll() is not None
                workers.append(subprocess.Popen([sys.executable, "-m", "nexus.worker"], cwd=tmp_path, env=env))
                assert workers[-1].pid != workers[0].pid and workers[-1].poll() is None
            api.start()
            try:
                with httpx.Client(trust_env=False, timeout=1) as client:
                    deadline = time.monotonic() + 15
                    while time.monotonic() < deadline:
                        assert api.is_alive() and worker.poll() is None, "API or worker exited during startup."
                        try:
                            if client.get(f"{origin}/health/ready").status_code == 200:
                                break
                        except httpx.TransportError:
                            pass
                        time.sleep(0.1)
                    else:
                        pytest.fail("NEXUS API did not become ready.")
                disposable = DisposableWorkspace((origin, password, app.state.connector, stop_worker, restart_worker))
                disposable.factory = app.state.factory  # Synthetic browser fixtures only.
                yield disposable
            finally:
                server.should_exit = True
                api.join(timeout=10)
                for owned in workers:
                    if owned.poll() is not None:
                        continue
                    owned.terminate()
                    try:
                        owned.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        owned.kill()
                        owned.wait(timeout=5)
                app.state.engine.dispose()
                assert not api.is_alive(), "The test API did not stop."


def sign_in(page, origin, email, password):
    page.goto(origin)
    page.locator('input[name="email"]').fill(email)
    page.locator('input[name="password"]').fill(password)
    page.get_by_role("button", name="Sign in to workspace").click()
    expect(page.get_by_role("link", name="AI command center", exact=True)).to_be_visible()


@pytest.mark.parametrize("simulation, outcome", [("normal", "Verified"), ("timeout_after_commit", "Outcome Unknown"), ("fail_before_commit", "Failed")])
def test_independently_approved_purchase_reaches_verified_execution(workspace, record_testsuite_property, simulation, outcome, viewport_width=1440, evidence_prefix=''):
    origin, password, ledger, stop_worker, restart_worker = workspace
    def capture(target, filename):
        capture_evidence(target, evidence_prefix + filename)
    def navigate(page, name):
        menu = page.get_by_role('button', name='Open navigation', exact=True)
        if menu.is_visible():
            menu.click()
        page.get_by_role('link', name=name, exact=isinstance(name, str)).click()
    # Hold dispatch while review is recorded; resume with a new OS process.
    stop_worker()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=os.environ.get("NEXUS_TEST_CHROMIUM") or None,
        )
        exceptions = []
        owner = browser.new_page(viewport={"width": viewport_width, "height": 1000})
        reviewer = browser.new_page(viewport={"width": viewport_width, "height": 1000})
        for page in (owner, reviewer):
            page.on("pageerror", lambda error: exceptions.append(str(error)))

        sign_in(owner, origin, "owner@nexus.local", password)
        expect(owner.get_by_role("button", name="Open review queue")).to_be_visible()
        expect(owner.locator(".production-status")).not_to_be_visible()
        capture(owner, f"overview-{simulation}.png")
        owner.get_by_text("Project capabilities and remaining release gates", exact=True).click()
        capture(owner.locator(".production-status"), "remaining-work.png")
        owner.get_by_text("Project capabilities and remaining release gates", exact=True).click()
        owner.get_by_role("button", name="Run governed action").click()
        owner.locator('select[name="agent"]').select_option(label="Procurement Atlas")
        owner.locator('select[name="tool"]').select_option(label="Purchase requests")
        owner.locator('input[name="amount"]').fill("12500.00")
        owner.locator('input[name="purpose"]').fill("Synthetic purchase for the browser regression")
        if simulation != "normal":
            owner.locator("details.simulation summary").click()
            owner.locator('select[name="simulation"]').select_option(simulation)
        with owner.expect_response(
            lambda response: response.url == f"{origin}/v1/console/actions"
            and response.request.method == "POST"
        ) as submitted:
            owner.get_by_role("button", name="Submit for policy evaluation").click()
        assert submitted.value.status == 202
        action = submitted.value.json()
        assert action["status"] == "awaiting_approval"
        expect(owner.get_by_role("button", name="Review request")).to_be_visible()
        owner.get_by_role("button", name="Review request").click()
        expect(owner.get_by_role("button", name="Approve action")).to_be_disabled()
        owner.get_by_role("button", name="Close dialog").click()
        assert ledger.count() == 0

        sign_in(reviewer, origin, "reviewer@nexus.local", password)
        expect(reviewer.locator('a[href="#approvals"] .nav-count')).to_have_text("1")
        navigate(reviewer, re.compile(r"^Human approvals(?:\s*\d+)?$"))
        search = reviewer.get_by_role("searchbox", name="Search approvals")
        search.fill("not-a-matching-supplier")
        reviewer.get_by_role("button", name="Search history", exact=True).click()
        expect(reviewer.get_by_text("No approvals match these filters")).to_be_visible()
        expect(reviewer.get_by_text("All clear in this queue")).to_have_count(0)
        search.fill("SUP-DEMO-104 12500")
        reviewer.get_by_role("button", name="Search history", exact=True).click()
        expect(reviewer.get_by_role("button", name="Review request")).to_be_visible()
        capture(reviewer, f"approvals-{simulation}.png")
        if simulation == "normal":
            reviewer.set_viewport_size({"width": 390, "height": 844})
            expect(reviewer.locator(".sidebar")).not_to_be_in_viewport()
            capture(reviewer, "approvals-mobile.png")
            overflow = reviewer.evaluate("[...document.querySelectorAll('body *')].filter(el => el.getBoundingClientRect().right > innerWidth + 1).map(el => ({tag:el.tagName,cls:el.className,width:el.getBoundingClientRect().width,right:el.getBoundingClientRect().right})).slice(0,12)")
            assert reviewer.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), f"Review queue must reflow without page overflow: {reviewer.evaluate('({width:innerWidth, scroll:document.documentElement.scrollWidth, body:document.body.scrollWidth})')} {overflow}"
            reviewer.set_viewport_size({"width": viewport_width, "height": 1000})
        reviewer.get_by_role("button", name="Review request").click()
        expect(reviewer.get_by_text("Immutable SHA-256 fingerprint")).to_be_visible()
        reviewer.locator('textarea[name="comment"]').fill("Independently reviewed the synthetic purchase.")
        contrast = reviewer.locator('.review-controls').evaluate("""el => {
          const luminance = color => {
            const rgb = color.match(/[\\d.]+/g).slice(0, 3).map(Number).map(v => v / 255);
            const linear = rgb.map(v => v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
            return linear[0] * 0.2126 + linear[1] * 0.7152 + linear[2] * 0.0722;
          };
          const bg = luminance(getComputedStyle(el).backgroundColor);
          return ['h3', 'p'].map(tag => {
            const fg = luminance(getComputedStyle(el.querySelector(tag)).color);
            return (Math.max(fg, bg) + 0.05) / (Math.min(fg, bg) + 0.05);
          });
        }""")
        assert min(contrast) >= 4.5, 'Approval heading/explanation must remain readable.'
        capture(reviewer, "independent-review.png")
        with reviewer.expect_response(
            lambda response: response.url.endswith("/decision")
            and response.request.method == "POST"
        ) as decided:
            reviewer.get_by_role("button", name="Approve action").click()
        assert decided.value.status == 200
        assert ledger.count() == 0
        restart_worker()

        navigate(owner, "Execution ledger")
        reference = "ACT-" + action["id"][:8].upper()
        row = owner.get_by_role("row").filter(has_text=reference)
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            if row.count() and outcome in row.inner_text():
                break
            refresh = owner.get_by_role("button", name="Refresh action history", exact=True)
            expect(refresh).to_be_enabled()
            refresh.click()
            owner.wait_for_timeout(250)
        expect(row).to_contain_text(outcome, timeout=1000)
        owner.get_by_label("Outcome", exact=True).select_option("awaiting_approval")
        expect(owner.get_by_text("No actions match these filters")).to_be_visible()
        owner.get_by_label("Outcome", exact=True).select_option("all")
        owner.get_by_role("searchbox", name="Search actions").fill(reference)
        owner.get_by_role("button", name="Search history", exact=True).click()
        expect(row).to_be_visible()
        capture(owner, f"ledger-{simulation}.png")
        row.focus()
        row.press("Enter")
        expect(owner.get_by_text("Action evidence", exact=True)).to_be_visible()
        if simulation == "timeout_after_commit":
            expect(owner.locator(".timeline-event.evidence-uncertain")).to_have_count(1)
            expect(owner.locator(".timeline-event.evidence-verified")).to_have_count(0)
            capture(owner, "unknown-action.png")
            assert ledger.count() == 1
            owner.get_by_role("button", name="Reconcile", exact=True).click()
            expect(owner.get_by_text("Action evidence", exact=True)).to_have_count(0)
            row.click()
            expect(owner.get_by_text("Execution Reconciled", exact=True)).to_be_visible()
        if simulation == "fail_before_commit":
            expect(owner.locator(".timeline-event.evidence-blocked")).to_have_count(1)
            expect(owner.locator(".timeline-event.evidence-verified")).to_have_count(0)
            capture(owner, "failed-action.png")
            assert ledger.count() == 0
            assert not exceptions
            browser.close()
            return
        expect(owner.locator(".timeline-event.evidence-verified")).to_have_count(1)
        assert ledger.count() == 1
        assert ledger.lookup(action["id"])["amount"] == "12500.00"
        assert not exceptions
        record_testsuite_property('flagship.browser_effect_count',ledger.count())
        record_testsuite_property('flagship.worker_replaced','different OS PID; stopped before submission, restarted after approval')
        record_testsuite_property('flagship.approval_text_contrast_ratios',','.join(str(round(value,3)) for value in contrast))
        capture(owner, f"verified-action-{simulation}.png")
        browser.close()
