"""Exercise Margin through its public browser controls. Requires Python and Playwright."""
import csv
from decimal import Decimal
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


def report(page, action="#report"):
    with page.expect_download() as capture:
        page.click(action)
    assert capture.value.suggested_filename.endswith(".html")
    doc = page.context.new_page()
    doc.set_viewport_size({"width": 390, "height": 844})
    doc.set_content(capture.value.path().read_text(encoding="utf-8"))
    assert doc.locator("script,img,iframe,object,input").count() == 0
    assert doc.evaluate("document.documentElement.scrollWidth <= innerWidth")
    text = doc.inner_text("body")
    doc.close()
    return text


def as_cents(currency):
    return int(Decimal(currency.replace("$", "").replace(",", "")) * 100)


def check_profit_bridge(page, records, year):
    # Calculate an independent baseline directly from the exported source rows.
    expected = {}
    for r in records:
        collection = r["collection"]
        now = r["month"].startswith(year)
        revenue = as_cents(r["revenue"])
        cost = as_cents(r["cost"])
        totals = expected.setdefault(collection, [0] * 5)
        amount = revenue - cost
        totals[4 if now else 0] += amount
        totals[1] += revenue if now else -revenue
        totals[2] += -cost if now else cost
        totals[3] += amount if now else -amount
    lines = page.locator("#driverRows tr")
    assert lines.count() == len(expected)
    for line in lines.all():
        name, *amounts = line.locator("td").all_text_contents()
        assert list(map(as_cents, amounts)) == expected[name]
    overall = list(map(as_cents, page.locator("#driverTotal td").all_text_contents()[1:]))
    assert overall == [sum(col) for col in zip(*expected.values())]
    prior, revenue_change, cost_impact, change, current = overall
    assert revenue_change + cost_impact == change == current - prior


def coverage_cases(page, header):
    # The first collection contains markup that must remain inert in the downloaded report.
    records = [
        f"{year}-{month:02},North,{brand},{revenue},{cost}"
        for year in [2024, 2025] for month in [1, 2, 3]
        for brand, revenue, cost in [
            ("<img src=x>", "98.98", "50.30" if year == 2024 else "60.11"),
            ("Home", "85.34" if year == 2024 else "93.61", "33.00")
        ]
    ]
    upload(page, header + "\n".join(records))
    page.wait_for_selector("#source:text('Imported CSV')")
    page.select_option("#period", "3")
    assert page.is_hidden("#coverage")
    check_profit_bridge(page, export(page), "2025")
    summary = report(page)
    assert "<img src=x>" in summary and "-$4.62" in summary
    page.locator("#groups button").filter(has_text="<img src=x>").click()
    page.click("#plannerOpen")
    handoff=report(page, "#savePlan")
    assert "<img src=x>" in handoff and "3 source rows" in handoff and "Imported CSV" in handoff
    page.click("#planClose")
    assert "3/3 months" in summary and "Imported CSV" in summary

    # February has a row in both years but one current collection is missing.
    upload(page, header + "\n".join(records[:8] + records[9:]))
    page.wait_for_function("document.querySelector('#period').value==='12'")
    page.select_option("#period", "3")
    assert page.is_visible("#coverage") and page.is_hidden("#driverTable")
    assert page.is_hidden("#signal")
    assert page.is_disabled("#plannerOpen")
    assert "Selected: 2/3 months" in page.inner_text("#coverage")
    assert "Prior year: 3/3 months" in page.inner_text("#coverage")
    assert page.locator("#metrics").inner_text().count("No comparison") == 3
    assert "partial" in page.inner_text("#body")
    assert page.locator("#plot circle").count() == 5
    summary = report(page)
    assert "Incomplete coverage" in summary and "Feb 2025" in summary
    assert "What changed gross profit" not in summary
    page.locator("#groups button").filter(has_text="Home").click()
    assert page.is_hidden("#coverage")
    check_profit_bridge(page, export(page), "2025")

    # An absent prior month also blocks the bridge when the current period is complete.
    upload(page, header + "\n".join(records[2:]))
    page.wait_for_function("document.querySelector('#period').value==='12'")
    page.select_option("#period", "3")
    assert page.is_enabled("#plannerOpen")
    assert "Prior year: 2/3 months" in page.inner_text("#coverage")
    assert "Jan 2024" in report(page)
    assert page.is_hidden("#driverTable")
    page.click("#reset")


def check_planner(page):
    page.click("#plannerOpen")
    assert "Jan 2025" in page.inner_text("#planContext")
    assert "$1,297,222.50" in page.inner_text("#planRows")
    assert "$762,726.42" in page.inner_text("#planRows")
    assert "+$46,817.08" in page.inner_text("#planDelta")
    assert "$1,271,210.70" in page.inner_text("#thresholds")
    handoff=report(page, "#savePlan")
    assert "Sales +5.00%" in handoff and "Cost of goods +2.00%" in handoff
    assert "240 source rows" in handoff and "12/12 months covered" in handoff
    assert "Synthetic data" in handoff and "Margin goal 40%" in handoff
    assert "Baseline gross profit $487,679.00" in handoff
    assert "Revenue effect +$61,772.50" in handoff
    assert "Cost effect -$14,955.42" in handoff
    assert "Proposed gross profit $534,496.08" in handoff
    assert "+$46,817.08" in handoff and "Goal met" in handoff
    page.click("#stress")
    assert "more in sales needed" in page.inner_text("#thresholds")
    assert "more in sales needed" in report(page,"#savePlan")
    page.click("#flat")
    assert page.inner_text("#planDelta") == "$0.00 gross profit"
    for field, invalid in [("salesRate","1e2"), ("costRate","-100.01"), ("targetRate","95.01"), ("salesRate","")]:
        page.fill("#" + field, invalid)
        assert page.is_visible("#planError") and page.is_hidden("#planResults")
        assert page.is_disabled("#savePlan")
        page.click("#flat")
    page.fill("#salesRate", "-100")
    page.fill("#costRate", "-100")
    assert "undefined at zero sales" in page.inner_text("#thresholds")
    assert "$0.01 more" in page.inner_text("#thresholds")
    assert "$0.01 more" in report(page,"#savePlan")
    page.click("#planClose")
    assert "$1,235,450" in page.inner_text("#metrics")


def check(page):
    errors = []
    page.on("pageerror", lambda err: errors.append(err))
    page.goto(Path(__file__).with_name("index.html").resolve().as_uri())
    page.set_default_timeout(4000)
    values = page.locator("#metrics strong")
    assert values.all_text_contents() == ["$1,235,450", "$487,679", "39.5%"]
    assert "Sales rose 23.3%" in page.inner_text("#headline")
    assert "fell 2.3 points" in page.inner_text("#explanation")
    focus = page.inner_text("#drill").removeprefix("Explore ")
    page.click("#drill")
    assert page.inner_text("#title") == "Gross margin trend"
    assert {r["collection"] for r in export(page)} == {focus}
    assert page.inner_text("#drill") == "All collections"
    page.click("#drill")
    assert page.inner_text("#title") == "Revenue trend"
    check_planner(page)
    demo = export(page)
    assert len(demo) == 480
    check_profit_bridge(page, demo, "2025")
    assert "+$69,487.00" in page.inner_text("#driverDelta")
    summary = report(page)
    assert "Synthetic data" in summary and "$1,235,450.00" in summary
    assert "$487,679.00" in summary and "$418,192.00" in summary
    assert sum(float(r["revenue"]) for r in demo if r["month"].startswith("2025")) == 1235450
    page.select_option("#region", "West")
    page.select_option("#period", "3")
    page.locator("#groups button").filter(has_text="Seating").click()
    chosen = export(page)
    assert len(chosen) == 6
    page.click("#plannerOpen")
    assert "West" in page.inner_text("#planContext") and "Seating" in page.inner_text("#planContext")
    page.click("#planClose")
    check_profit_bridge(page, chosen, "2025")
    summary = report(page)
    assert "Region: West" in summary and "Collection: Seating" in summary
    assert "Oct 2025" in summary and "Dec 2024" in summary
    assert "Lighting" not in summary
    assert all(r["collection"] == "Seating" and r["region"] == "West" for r in chosen)
    assert {r["month"] for r in chosen} == {f"202{year}-{month}" for year in (4, 5) for month in (10, 11, 12)}
    page.locator("#metrics button").last.click()
    assert page.inner_text("#title") == "Gross margin trend"
    page.locator("#markers button").first.focus()
    assert "Oct 2025" in page.inner_text("#tip")
    page.click("#clear")
    assert len(export(page)) == 30

    header = "month,region,collection,revenue,cost\r\n"
    coverage_cases(page, header)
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
    page.set_viewport_size({"width": 320, "height": 900})
    tiny = "\n".join(f"2025-{month:02},East,Home,2.01,2.02" for month in range(1,13))
    upload(page, header + tiny)
    page.wait_for_selector("#source:text('Imported CSV')")
    assert values.nth(1).inner_text() == "-$0.12"
    page.click("#plannerOpen")
    page.fill("#salesRate", "-50")
    page.fill("#costRate", "-50")
    page.fill("#targetRate", "95")
    assert "$242.40" in page.inner_text("#thresholds")
    assert page.evaluate("document.getElementById('planner').scrollWidth <= document.getElementById('planner').clientWidth")
    page.click("#planClose")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.click("#reset")
    for width in [390, 320, 768, 1024, 1400]:
        page.set_viewport_size({"width":width,"height":900})
        page.evaluate("new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(() => resolve(true))))")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
    assert not errors, errors


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
        check(browser.new_context().new_page())
        browser.close()
    print("PASS: scenario handoff, scenario validation and goals, profit reconciliation, comparison coverage, printable report, calculations, filters, selection export, CSV imports, failure recovery, responsive widths")
