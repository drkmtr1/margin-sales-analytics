# Margin · Sales performance

Sales rose 23.3%, but gross margin fell 2.3 percentage points. Which product line should the team look at first?

**[Try the live demo](https://drkmtr1.github.io/margin-sales-analytics/)** · **[See the sample scenario report](https://drkmtr1.github.io/margin-sales-analytics/example.html)** · [Source](index.html) · [Tests](test.py)

Select **Explore Seating** to see the margin change for one collection. Return to all collections and open the scenario planner to model a 5% sales increase alongside a 2% cost increase.

The example projects a $46,817.08 increase in gross profit under those assumptions. It uses synthetic furniture sales.

*AI-assisted portfolio demo using synthetic data. Files are processed in your browser.*

[![Margin sales dashboard with a year-over-year trend and ranked collection breakdown](preview.webp)](https://drkmtr1.github.io/margin-sales-analytics/)

## Investigate a margin change

The blue insight compares sales and cost growth. **Explore** opens the collection with the largest dollar change in the same direction as the overall margin shift, measured against its own prior gross margin on current sales. **All collections** restores the original chart metric. This calculation isolates the collection’s margin shift. Changes in the product mix can also affect the overall margin, so use the profit table below to reconcile dollar changes. The shortcut only appears when a matching collection has positive revenue in both periods and coverage is complete.

## Plan a scenario

Choose **Plan a scenario** to apply independent percentage changes to sales and total cost of goods in the current selection. Compare a sales increase, cost pressure, or cost savings, then change the inputs. Each opening starts at +5% sales, +2% cost and a 40% target. Inputs accept −100% through +100% changes and a 0–95% goal to two decimal places. This exercise requires complete current-period coverage. The planner leaves the baseline and raw CSV export unchanged.

Projected sales and costs round separately to the nearest cent, with halves up. Gross break-even equals projected cost. The goal holds projected costs fixed and rounds required sales up to the next cent, with a one-cent minimum because margin needs positive sales. No overhead, taxes or demand response are modeled. The planner is a sensitivity calculation, not a forecast.

## Share a decision brief

Inside the planner, **Save scenario** downloads script-free HTML. The report shows the selected region and collection, date range, source type and row count, assumptions, rounded baseline and proposed values, changes and margin goal. A profit reconciliation separates the effects of revenue and cost changes. Open the file in a browser to print it or save a PDF. Check imported labels before sharing.

For the synthetic default, +5% sales and +2% costs imply $61,772.50 in extra revenue and $14,955.42 in extra cost. Gross profit increases by **$46,817.08** to **$534,496.08**. The planner calculates the 40% margin threshold at $1,271,210.70 in sales.

## Try it

Open [index.html](index.html) in a modern browser after downloading the project. The dashboard is self-contained and runs offline.

1. Scroll to **What changed gross profit?** Revenue increased by $233,578 and cost of goods rose by $164,091, leaving **$69,487 in additional gross profit**. Lighting contributed $38,494. The report reconciles each collection to the overall change.
2. Select **Gross margin** to see where the two years diverge. Hover, tap or keyboard-focus a month to compare its values.
3. Choose **West**, **3 months**, and **Seating**. The monthly table shows exact USD amounts. The collection ranking remains visible for context.
4. Choose **Export CSV**. The resulting six records cover October–December 2025 and those same months in 2024.
5. Choose **Save summary** to download a self-contained, printable HTML report. It includes the source type, filters, both date ranges, coverage, row counts, totals and a breakdown when both periods are covered. Open it in a browser to print or save as PDF. Review the report before sharing because imported collection and region names may be sensitive.
6. Choose **Import CSV → Get sample CSV** to inspect the full 480-row fixture. Import a different file to replace the data in memory. **Reset demo** restores the example.

## Data contract

Use UTF-8, comma separators and these five headers in this order. Double quotes around fields and escaped double quotes are supported.

```csv
month,region,collection,revenue,cost
2025-04,West,Lighting,12500.00,8700.00
2026-04,West,Lighting,17200.00,9500.00
```

- Each row contributes to a total. Repeated rows count repeatedly. Supply only one copy of each sale or monthly subtotal.
- Months span 2000-01 through 2099-12. USD amounts use up to eight whole digits and two decimal places. Negative values, currency symbols and grouping separators are unsupported.
- Region and collection labels are case-sensitive and trimmed. Each permits up to 55 characters. Control characters and labels beginning with a spreadsheet formula prefix are rejected.
- Limits are 2 MB, 20,000 data rows, 100 regions and 100 collections. Validation failures preserve the previous dataset.

## Calculations and limits

The app aggregates integer cents. Gross profit equals revenue less cost of goods. Gross margin divides total gross profit by total revenue. Margin changes use percentage points. Growth rates require a positive comparison value.

The breakdown uses actual dollars. For each collection, **profit change = current revenue − prior revenue + prior cost − current cost**. A cost increase contributes negatively. Summing the contributions reconciles to the overall gross profit change in cents. Sorting by absolute change highlights large declines as well as large increases. This is accounting attribution. It cannot distinguish price, volume or product-mix effects without more source fields.

### Missing data

Every region and collection pair seen in either window must appear each month for the full comparison. A new or retired line may legitimately create gaps. Enter a zero row only when zero activity is known. Missing transactions within an observed pair and pairs absent throughout both windows cannot be detected from the file alone.

**Inspect gaps** lists missing or partial months. Totals use the rows available. Trend lines skip incomplete months, and year-over-year period changes and the profit breakdown are withheld until both windows are complete. Monthly changes require both individual months to be covered. A zero-revenue month has no margin. Headline USD amounts round to whole dollars except for nonzero sub-dollar values. The monthly table and summary preserve cents.

The app has no backend, accounting integration, login or persistent storage. Reloading the page clears imports. Downloaded files remain on your device.

## Browser tests

The tests use Python and Playwright. No test dependency is needed to run the dashboard itself.

```sh
python -m pip install playwright
python -m playwright install chromium
python test.py
```

Set the optional environment variable `CHROMIUM_PATH` to use an existing Chromium executable. Tests verify reversible drill-in, preset and invalid scenarios, zero-sales handling, margin goals and standalone scenario reports. They independently reconcile the profit table against exported rows, simulate missing months and partial collections, reopen the HTML report with untrusted labels, and check filters, quoted input, sub-dollar losses, zero revenue, invalid file recovery and layout widths from 320 to 1400 pixels.
