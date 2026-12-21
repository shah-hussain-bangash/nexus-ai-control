"""Timed checkpoint controls against Chromium, the API and a separate worker."""
import os

from playwright.sync_api import expect, sync_playwright

from test_governed_purchase import workspace, sign_in  # noqa: F401


def test_timed_checkpoint_console_preserves_deadline_and_cancels(workspace):
    origin, password, ledger = workspace
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=os.environ.get("NEXUS_TEST_CHROMIUM") or None,
        )
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        exceptions = []
        page.on("pageerror", lambda error: exceptions.append(str(error)))
        sign_in(page, origin, "owner@nexus.local", password)
        page.get_by_role("link", name="Agent execution", exact=True).click()
        page.get_by_role("button", name="Start durable run").click()
        enabled = page.get_by_role("checkbox", name="Wait at the first checkpoint")
        expect(enabled).not_to_be_checked()
        enabled.check()
        seconds = page.get_by_label("Checkpoint wait (seconds)", exact=True)
        seconds.fill("0")
        assert not seconds.evaluate("(input) => input.checkValidity()")
        seconds.fill("3600")
        assert seconds.evaluate("(input) => input.checkValidity()")
        page.set_viewport_size({"width": 390, "height": 844})
        seconds.scroll_into_view_if_needed()
        expect(seconds).to_be_visible()
        box = seconds.bounding_box()
        assert box and box["x"] >= 0 and box["x"] + box["width"] <= 390
        page.set_viewport_size({"width": 1440, "height": 1000})
        with page.expect_response(
            lambda response: response.url == f"{origin}/v1/agent-runs"
            and response.request.method == "POST"
        ) as submitted:
            page.get_by_role("button", name="Create and queue run").click()
        assert submitted.value.status == 201
        run = submitted.value.json()
        assert run["definition"]["steps"][0]["delay_seconds"] == 3600
        region = page.get_by_role("region", name="Timed checkpoint", exact=True)
        expect(region.get_by_role("heading", name="Waiting at timed checkpoint")).to_be_visible(timeout=15000)
        deadline = region.locator("time").get_attribute("datetime")
        assert deadline
        assert ledger.count() == 0
        for command, heading in [
            ("pause", "Paused at timed checkpoint"),
            ("resume", "Waiting at timed checkpoint"),
        ]:
            page.get_by_role("button", name=command.capitalize(), exact=True).click()
            page.get_by_label("Operator / decision note").fill("Synthetic timed checkpoint console regression")
            page.get_by_role("button", name=f"Confirm {command}", exact=True).click()
            expect(region.get_by_role("heading", name=heading, exact=True)).to_be_visible(timeout=15000)
            expect(region.locator("time")).to_have_attribute("datetime", deadline)
        page.get_by_role("button", name="Review run evidence", exact=True).click()
        snapshot = page.get_by_role("dialog", name="Run evidence snapshot", exact=True)
        expect(snapshot).to_contain_text("Configured wait: 3600 seconds.")
        expect(snapshot).to_contain_text("Recorded start:")
        expect(snapshot).to_contain_text("Deadline:")
        assert snapshot.locator("time").count() == 2
        with page.expect_download() as download:
            snapshot.get_by_role("button", name="Download run evidence JSON", exact=True).click()
        assert download.value.suggested_filename == f"nexus-run-evidence-{run['id']}.json"
        expect(snapshot).to_have_count(0)
        assert ledger.count() == 0
        page.get_by_role("button", name="Cancel", exact=True).click()
        page.get_by_label("Operator / decision note").fill("Cancel before any synthetic business action")
        page.get_by_role("button", name="Confirm cancel", exact=True).click()
        expect(region).to_have_count(0, timeout=15000)
        response = page.request.get(f"{origin}/v1/agent-runs/{run['id']}")
        assert response.status == 200
        assert response.json()["status"] == "cancelled"
        assert response.json()["next_checkpoint_at"] is None
        assert ledger.count() == 0
        page.get_by_role("button", name="Start durable run").click()
        expect(enabled).not_to_be_checked()
        expect(page.get_by_label("Checkpoint wait (seconds)", exact=True)).to_have_count(0)
        assert not exceptions
        browser.close()
