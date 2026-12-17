# Margin · Sales performance

Revenue rose **23.3%** while gross margin slipped **2.3 percentage points** in this synthetic furniture business. Margin lets a manager trace that divergence across collections, regions and months, then export the rows behind the figures.

**[Try the live demo ↗](https://drkmtr1.github.io/margin-sales-analytics/)**  ·  [View source](index.html)  ·  [Inspect tests](test.py)

[![Margin sales dashboard with a year-over-year trend and ranked collection breakdown](preview.webp)](https://drkmtr1.github.io/margin-sales-analytics/)

## Try it

Open [index.html](index.html) in a modern browser after downloading the project. The dashboard is self-contained and runs offline.

1. Select **Gross margin** to see where the two years diverge. Hover, tap or keyboard-focus a month to compare its values.
2. Choose **West**, **3 months**, and **Seating**. The monthly table shows exact USD amounts. The collection ranking remains visible for context.
3. Choose **Export CSV**. The resulting six records cover October–December 2025 and those same months in 2024.
4. Choose **Import CSV → Get sample CSV** to inspect the full 480-row fixture. Import a different file to replace the data in memory. **Reset demo** restores the example.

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

Totals include available records. Gaps appear as dashes. Period comparisons require records for every month in both periods. Coverage checks detect entirely absent months but cannot infer missing transactions within a month. A zero-revenue month has no margin. Headline amounts round to whole dollars, and the monthly detail preserves cents.

This AI-assisted demonstration uses generated example data. It has no backend, accounting integration, login or persistent storage. Reloading the page clears imports. Downloaded files remain on your device.

## Browser tests

The tests use Python and Playwright. No test dependency is needed to run the dashboard itself.

```sh
python -m pip install playwright
python -m playwright install chromium
python test.py
```

Set the optional environment variable `CHROMIUM_PATH` to use an existing Chromium executable. Tests exercise totals, filters, exports, quoted input, zero revenue, invalid file recovery and layout widths from 320 to 1400 pixels.
