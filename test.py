"""Exercise Margin through its public browser controls. Requires Python and Playwright."""
import csv
import io
import os
from pathlib import Path

from playwright.sync_api import sync_playwright


def upload(page, text):
    page.click("#open")
    page.set_input_files("#file", {
        "name": "orders.csv", "mimeType": "text/csv", "buffer": text.encode("utf-8")
    })


def export(page):
    with page.expect_download() as capture:
        page.click("#export")
    return list(csv.DictReader(io.StringIO(capture.value.path().read_text(encoding="utf-8"))))


def check(page):
    errors = []
    page.on("pageerror", lambda err: errors.append(err))
    page.goto(Path(__file__).with_name("index.html").resolve().as_uri())
    page.set_default_timeout(4000)
    values = page.locator("#metrics strong")
    assert values.all_text_contents() == ["$1,235,450", "$487,679", "39.5%"]
    demo = export(page)
    assert len(demo) == 480
    assert sum(float(r["revenue"]) for r in demo if r["month"].startswith("2025")) == 1235450
    page.select_option("#region", "West")
    page.select_option("#period", "3")
    page.locator("#groups button").filter(has_text="Seating").click()
    chosen = export(page)
    assert len(chosen) == 6
    assert all(r["collection"] == "Seating" and r["region"] == "West" for r in chosen)
    assert {r["month"] for r in chosen} == {f"202{year}-{month}" for year in (4, 5) for month in (10, 11, 12)}
    page.locator("#metrics button").last.click()
    assert page.inner_text("#title") == "Gross margin trend"
    page.locator("#markers button").first.focus()
    assert "Oct 2025" in page.inner_text("#tip")
    page.click("#clear")
    assert len(export(page)) == 30

    header = "month,region,collection,revenue,cost\r\n"
    data = '\r\n'.join([
        '2025-02,"East, 1","A ""set""",10.23,3.13',
        '2025-02,"East, 1",C,0,0',
        '2025-03,"East, 1",D,90.00,35.00',
    ])
    upload(page, header + data)
    page.wait_for_selector("#source:text('Imported CSV')")
    assert values.all_text_contents() == ["$100", "$62", "62.0%"]
    assert "Incomplete coverage" in page.inner_text("#range")
    assert "$7.10" in page.inner_text("#body")
    assert export(page)[0]["collection"] == 'A "set"'
    page.locator("#groups button").last.click()
    assert values.all_text_contents() == ["$0", "$0", "—"]
    page.click("#clear")
    for bad in ["2025-13,A,B,20,5", '2025-03,"A,B,5,6', "2025-04,A,B,1.111,0", "2025-01,=X,A,8,0"]:
        upload(page, header + bad)
        page.wait_for_selector("#message:visible")
        assert "Import failed" in page.inner_text("#message")
        assert values.first.inner_text() == "$100"
        page.click("#reset")
        upload(page, header + data)
        page.wait_for_selector("#source:text('Imported CSV')")
    page.click("#reset")
    for width in [390, 320, 768, 1024, 1400]:
        page.set_viewport_size({"width":width,"height":900})
        page.evaluate("new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(() => resolve(true))))")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
    assert not errors, errors


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
        check(browser.new_page())
        browser.close()
    print("PASS: calculations, filters, selection export, CSV imports, failure recovery, responsive widths")
