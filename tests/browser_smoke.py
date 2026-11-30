"""Run against a started server. Requires Playwright and system Chromium."""
import json
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"), args=["--no-sandbox"], headless=True)
    page = browser.new_page(viewport={"width": 1280, "height": 835}, accept_downloads=True)
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    base = "http://127.0.0.1:8765"
    page.goto(base)
    expect(page.locator("#singleChart svg")).to_be_visible()
    old = page.locator("#plPeak").inner_text()
    page.locator("#radius").fill("1.9")
    expect(page.locator("#plPeak")).not_to_have_text(old)
    expect(page.locator("#radiusValue")).to_have_text("1.90 nm")
    page.locator("#model").select_option("radius-offset")
    expect(page.locator("#save")).to_be_enabled()
    page.locator("#save").click()
    expect(page.locator("#singleStatus")).to_contain_text("Simulation saved")
    with page.expect_download() as csv:
        page.locator("#singleCSV").click()
    assert len(csv.value.path().read_text().splitlines()) == 672
    with page.expect_download() as svg:
        page.locator("#singleSVG").click()
    assert "<polyline" in svg.value.path().read_text()
    page.screenshot(path=str(ROOT / "results" / "workbench.png"))
    page.get_by_role("button",name="Batch simulation",exact=True).click()
    page.locator("[name=count]").fill("7")
    page.locator("[name=mode]").select_option("random")
    page.locator("#runBatch").click()
    expect(page.locator("#batchStatus")).to_contain_text("7 simulations generated")
    page.locator("[name=mode]").select_option("systematic")
    page.locator("#runBatch").click()
    expect(page.locator("#batchStatus")).to_contain_text("7 simulations generated")
    page.get_by_role("button", name="Simulation database").click()
    expect(page.locator("#dbStatus")).to_have_text("15 shown · 15 stored")
    page.locator("#filter").select_option("ZnSe/ZnS")
    expect(page.locator("#rows tr")).to_have_count(0)
    page.locator("#filter").select_option("")
    page.locator("#search").fill("nonsense")
    expect(page.locator("#rows tr")).to_have_count(0)
    page.locator("#search").fill("")
    page.get_by_role("button", name="PL (nm)", exact=True).click()
    wavelengths = [float(cell.inner_text()) for cell in page.locator("#rows tr td:nth-child(9)").all()]
    assert wavelengths == sorted(wavelengths)
    page.locator("#rows tr").first.get_by_role("checkbox").check()
    page.locator("#rows tr").first.get_by_role("button",name="View spectra").click()
    expect(page.locator("#detailChart svg")).to_be_visible()
    with page.expect_download() as selected:
        page.locator("#exportSelected").click()
    assert len(json.loads(selected.value.path().read_text())["records"]) == 1
    with page.expect_download() as full:
        page.locator("#exportAll").click()
    assert len(json.loads(full.value.path().read_text())["records"]) == 15
    page.reload()
    page.get_by_role("button", name="Simulation database").click()
    expect(page.locator("#dbStatus")).to_have_text("15 shown · 15 stored")
    page.get_by_role("button", name="Validation").click()
    expect(page.locator("#validation table")).to_be_visible()
    assert page.locator("#validationFigure").evaluate("(el) => el.complete && el.naturalWidth > 0")
    page.set_viewport_size({"width": 390, "height": 800})
    page.get_by_role("button", name="Single simulation").click()
    expect(page.locator("#singleChart svg")).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth") <= 390
    assert not errors, errors
    browser.close()
print("Passed: live sliders, model selection, CSV/SVG downloads, seeded and systematic batch, database search/filter/sort, selected/full JSON, reload persistence, validation and mobile layout.")
