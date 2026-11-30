"""Exercise two full batches, a reproducible rerun, exports and persistence in Chromium."""
import json
import os
import re

from playwright.sync_api import expect, sync_playwright


def run(page):
    page.locator("#runBatch").click()
    expect(page.locator("#batchStatus")).to_contain_text("1000 simulations generated.", timeout=180_000)
    return page.locator("#batchStatus").inner_text()


def export_ids(page, button, expected):
    with page.expect_download(timeout=120_000) as event:
        page.locator(button).click()
    with event.value.path().open() as stream:
        rows = json.load(stream)["records"]
    ids = {row["simulation_id"] for row in rows}
    assert len(rows) == len(ids) == expected
    assert all(len(row["absorption"]) == len(row["emission"]) == 671 for row in rows)
    return ids


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
    page = browser.new_page(accept_downloads=True)
    page.goto("http://127.0.0.1:8765")
    page.get_by_role("button", name="Batch simulation", exact=True).click()
    first = run(page)
    assert "1000 new · 1000 in database." in first, first
    first_ids = export_ids(page, "#exportBatch", 1000)
    second = run(page)
    assert "1000 new · 2000 in database." in second, second
    second_ids = export_ids(page, "#exportBatch", 1000)
    assert first_ids.isdisjoint(second_ids)
    page.locator("[name=seed]").fill(re.search(r"Seed (\d+)\.", first).group(1))
    repeat = run(page)
    assert " 0 new · 2000 in database." in repeat, repeat
    assert export_ids(page, "#exportBatch", 1000) == first_ids
    page.reload()
    page.get_by_role("button", name="Simulation database").click()
    expect(page.locator("#dbStatus")).to_contain_text("2000 stored", timeout=60_000)
    assert export_ids(page, "#exportAll", 2000) == first_ids | second_ids
    browser.close()
    print(first, second, repeat, "Reload and full export passed.", sep="\n")
