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
def workspace(tmp_path, request):
    assert (FRONTEND / "index.html").is_file(), "Build the frontend before running the browser test."
    options = {}
    profile = getattr(request, "param", None)
    if profile == "required_reference_scan":
        scanner = os.environ.get("NEXUS_TEST_SCANNER_IMAGE", "")
        parser = os.environ.get("NEXUS_TEST_EXTRACTOR_IMAGE", "")
        if not scanner or not parser:
            pytest.skip("Explicit disposable scanner/parser images required")
        options = {"ingestion_scan_required":1, "ingestion_scanner_image":scanner,
                   "ingestion_extraction_backend":"container", "ingestion_container_image":parser}
    elif profile == 'document_proposal':
        pass
    elif profile is not None:
        pytest.fail("Unsupported browser fixture profile")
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
            **options,
        )
        app = create_app(settings)
        migrate(app.state.engine, app.state.factory)
        assert seed(app.state.factory, password)
        if profile == 'document_proposal':
            seed_document_proposal(app.state.factory)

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
            NEXUS_INGESTION_SCAN_REQUIRED=str(settings.ingestion_scan_required),
            NEXUS_INGESTION_SCANNER_IMAGE=settings.ingestion_scanner_image,
            NEXUS_INGESTION_EXTRACTION_BACKEND=settings.ingestion_extraction_backend,
            NEXUS_INGESTION_CONTAINER_IMAGE=settings.ingestion_container_image,
        )
        server = uvicorn.Server(uvicorn.Config(app, log_level="warning", timeout_graceful_shutdown=5))
        api = Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        with subprocess.Popen([sys.executable, "-m", "nexus.worker"], cwd=tmp_path, env=env) as worker:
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
                yield DisposableWorkspace((origin, password, app.state.connector))
            finally:
                server.should_exit = True
                api.join(timeout=10)
                if worker.poll() is None:
                    worker.terminate()
                    try:
                        worker.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        worker.kill()
                        worker.wait(timeout=5)
                app.state.engine.dispose()
                assert not api.is_alive(), "The test API did not stop."


def sign_in(page, origin, email, password):
    page.goto(origin)
    page.locator('input[name="email"]').fill(email)
    page.locator('input[name="password"]').fill(password)
    page.get_by_role("button", name="Sign in to workspace").click()
    expect(page.get_by_role("link", name="AI command center", exact=True)).to_be_visible()


def test_independently_approved_purchase_reaches_verified_execution(workspace):
    origin, password, ledger = workspace
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=os.environ.get("NEXUS_TEST_CHROMIUM") or None,
        )
        exceptions = []
        owner = browser.new_page(viewport={"width": 1440, "height": 1000})
        reviewer = browser.new_page(viewport={"width": 1440, "height": 1000})
        for page in (owner, reviewer):
            page.on("pageerror", lambda error: exceptions.append(str(error)))

        sign_in(owner, origin, "owner@nexus.local", password)
        capture_evidence(owner.locator(".production-status"), "remaining-work.png")
        owner.get_by_role("button", name="Run governed action").click()
        owner.locator('select[name="agent"]').select_option(label="Procurement Atlas")
        owner.locator('select[name="tool"]').select_option(label="Purchase requests")
        owner.locator('input[name="amount"]').fill("12500.00")
        owner.locator('input[name="purpose"]').fill("Synthetic purchase for the browser regression")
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
        reviewer.get_by_role("link", name=re.compile(r"^Human approvals(?:\s*\d+)?$")).click()
        reviewer.get_by_role("button", name="Review request").click()
        expect(reviewer.get_by_text("Immutable SHA-256 fingerprint")).to_be_visible()
        reviewer.locator('textarea[name="comment"]').fill("Independently reviewed the synthetic purchase.")
        with reviewer.expect_response(
            lambda response: response.url.endswith("/decision")
            and response.request.method == "POST"
        ) as decided:
            reviewer.get_by_role("button", name="Approve action").click()
        assert decided.value.status == 200

        owner.get_by_role("link", name="Execution ledger", exact=True).click()
        reference = "ACT-" + action["id"][:8].upper()
        row = owner.get_by_role("row").filter(has_text=reference)
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            if row.count() and "Verified" in row.inner_text():
                break
            refresh = owner.get_by_role("button", name="Refresh workspace")
            expect(refresh).to_be_enabled()
            refresh.click()
            owner.wait_for_timeout(250)
        expect(row).to_contain_text("Verified", timeout=1000)
        row.click()
        expect(owner.get_by_text("Action evidence", exact=True)).to_be_visible()
        expect(owner.get_by_text("Execution Verified", exact=True)).to_be_visible()
        assert ledger.count() == 1
        assert ledger.lookup(action["id"])["amount"] == "12500.00"
        assert not exceptions
        capture_evidence(owner, "verified-action.png")
        browser.close()


def seed_document_proposal(factory):
    """Disposable saved-output fixture, never a live model or human approval."""
    import json
    from sqlalchemy import select
    from nexus.db import User, Agent, Tool, KnowledgeDocument, DocumentChunk, InferenceCall
    from nexus.documents import index_document
    from nexus.security import digest
    with factory.begin() as db:
        owner = db.scalar(select(User).where(User.role == 'owner', User.org_id == 'northstar'))
        agent = db.scalar(select(Agent).where(Agent.org_id == owner.org_id, Agent.name == 'Procurement Atlas'))
        tool = db.scalar(select(Tool).where(Tool.org_id == owner.org_id, Tool.kind == 'purchase'))
        text = 'Synthetic source: independently review the supplier, amount and purpose. مصدر تجريبي للمراجعة المستقلة.'
        doc = KnowledgeDocument(org_id=owner.org_id, env='staging', author_id=owner.id,
            title='Synthetic proposal evidence', filename='proposal-evidence.txt', language='Bilingual',
            content=text, content_hash=digest(text), byte_count=len(text.encode()), allowed_roles=['approver'],
            idem_key='browser-proposal-evidence', request_digest='synthetic')
        db.add(doc); db.flush(); index_document(db, doc); db.flush()
        chunk = db.scalar(select(DocumentChunk).where(DocumentChunk.document_id == doc.id))
        workflow = {'name': 'Synthetic saved model proposal', 'steps': [
            {'kind':'checkpoint','label':'Review source evidence'},
            {'kind':'approval','label':'Simulated independent checkpoint'},
            {'kind':'governed_action','label':'Synthetic purchase','tool_id':tool.id,
             'request':{'action':'purchase:create','resource':'purchase_requests',
                'arguments':{'supplier_id':'SUP-DEMO-104','amount':'1.00','currency':'USD',
                             'purpose':'Synthetic source-bound browser review'}}},
            {'kind':'output','label':'Collect confirmed receipt'}]}
        db.add(InferenceCall(org_id=owner.org_id, env='staging', author_id=owner.id,
            asset_id='synthetic-saved-output', asset_version=1, period='2026-12', key_hash='synthetic-browser-proposal',
            request_hash='synthetic', status='completed', reserved=0, charged=0, input_rate='0', output_rate='0',
            result={'answer':json.dumps(workflow), 'evidence_source':'document_library', 'citations':[{
                'source_kind':'document_library','document_id':doc.id,'document_version':1,'chunk':1,
                'text':chunk.text,'excerpt':chunk.text,'sha256':chunk.content_hash}]}))
