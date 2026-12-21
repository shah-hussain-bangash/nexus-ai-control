"""The fixed due-poll signal is available through actual operator controls."""
import os
from playwright.sync_api import expect, sync_playwright
from test_governed_purchase import workspace, sign_in  # noqa: F401


def test_due_poll_alert_policy_and_metrics_download(workspace):
    origin, password, ledger = workspace
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=os.environ.get("NEXUS_TEST_CHROMIUM") or None)
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        exceptions = []
        page.on("pageerror", lambda error: exceptions.append(str(error)))
        sign_in(page, origin, "owner@nexus.local", password)
        page.get_by_role("link", name="Release readiness", exact=True).click()
        page.get_by_role("tab", name="Runtime signals", exact=True).click()
        page.get_by_text("Local operational alert thresholds", exact=True).click()
        group = page.get_by_role("group", name="Due queued agent polls (count)", exact=True)
        expect(group).to_contain_text("Current value 0")
        group.get_by_role("checkbox", name="Include in policy", exact=True).check()
        page.get_by_label("Policy change note (no secrets)", exact=True).fill("Reviewed synthetic due polling threshold")
        with page.expect_response(lambda response:
                response.url == f"{origin}/v1/operational-alerts/policy"
                and response.request.method == "PUT") as saved:
            page.get_by_role("button", name="Save alert policy", exact=True).click()
        assert saved.value.status == 201
        assert saved.value.json()["rules"][0]["metric"] == "due_queued_agent_run_count"
        expect(group).to_contain_text("clear")
        page.get_by_text("Operational metrics export", exact=True).click()
        with page.expect_response(lambda response:
                response.url == f"{origin}/v1/operational-metrics/preview") as preview:
            page.get_by_role("button", name="Preview current metrics", exact=True).click()
        assert preview.value.status == 200
        assert preview.value.json()["metric_families"] == 9
        expect(page.locator("pre.live-document")).to_contain_text(
            'nexus_due_queued_agent_run_count{environment="staging"} 0')
        with page.expect_download() as downloaded:
            page.get_by_role("button", name="Download this snapshot", exact=True).click()
        assert downloaded.value.suggested_filename.endswith(".prom")
        assert ledger.count() == 0 and not exceptions
        browser.close()
