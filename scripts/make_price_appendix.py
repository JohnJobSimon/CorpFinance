"""Build the monthly-prices appendix (Appendix B) as a PDF.

Run from the repo root:
    .venv/bin/python scripts/make_price_appendix.py

Reads data/processed/prices_monthly.csv (the dataset of record: 121 month-end
adjusted closing prices for the 15 stocks) and the actual trading dates, and
writes outputs/appendix_prices.pdf (A4 landscape, one table, header repeated on
every page). Uses Playwright's Chromium, the same engine nbconvert's webpdf
exporter uses, so no extra dependency is needed.
"""

from pathlib import Path

import pandas as pd
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
RAW = ROOT / "data" / "raw"
OUT = ROOT / "outputs" / "appendix_prices.pdf"

prices = pd.read_csv(DATA / "prices_monthly.csv", index_col="MonthEnd", parse_dates=True)
trade_dates = pd.read_csv(DATA / "month_end_trading_dates.csv", index_col="MonthEnd",
                          parse_dates=["MonthEnd", "LastTradingDay"])["LastTradingDay"]
assert prices.shape == (121, 15) and not prices.isna().any().any()
assert trade_dates.index.equals(prices.index)

download_line = next(l for l in (RAW / "download_info.txt").read_text().splitlines()
                     if l.startswith("Download date:"))
download_date = pd.Timestamp(download_line.split(":", 1)[1].strip())

table = prices.round(2).map(lambda v: f"{v:,.2f}")
table.insert(0, "Trading day", trade_dates.dt.strftime("%d %b %Y"))
table.insert(0, "Month", table.index.strftime("%b %Y"))

html_table = table.to_html(classes="prices", border=0, index=False)
note = (f"Source: Yahoo Finance daily closing prices adjusted for stock splits and dividends "
        f"(yfinance, auto_adjust=True), downloaded {download_date:%d %B %Y}. Each value is the closing price on "
        f"the last trading day of the month (shown in the 'Trading day' column). 121 month-ends, "
        f"30 September 2016 to 30 September 2026, giving 120 monthly returns per stock. All prices in US dollars. "
        f"File: data/processed/prices_monthly.csv.")

html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@page {{ size: A4 landscape; margin: 12mm 10mm 12mm 10mm; }}
body {{ font-family: Calibri, Carlito, Arial, sans-serif; font-size: 8.2pt; color: #111; }}
h1 {{ font-size: 12.5pt; margin: 0 0 3mm 0; }}
p.note {{ font-size: 7.6pt; font-style: italic; margin: 0 0 3mm 0; }}
table.prices {{ border-collapse: collapse; width: 100%; }}
table.prices thead {{ display: table-header-group; }}
table.prices th, table.prices td {{ padding: 1.1px 4px; text-align: right; white-space: nowrap; }}
table.prices thead th {{ border-top: 0.8pt solid #444; border-bottom: 0.8pt solid #444; background: #f2f2f2; }}
table.prices td:first-child, table.prices th:first-child {{ text-align: left; }}
table.prices tbody tr:nth-child(even) {{ background: #fafafa; }}
table.prices tbody tr:last-child td, table.prices tbody tr:last-child th {{ border-bottom: 0.8pt solid #444; }}
tr {{ page-break-inside: avoid; }}
</style></head><body>
<h1>Appendix B. Monthly adjusted closing prices (US$), September 2016 to September 2026</h1>
<p class="note">{note}</p>
{html_table}
</body></html>"""

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.set_content(html, wait_until="load")
    page.pdf(path=str(OUT), prefer_css_page_size=True, print_background=True,
             display_header_footer=True, header_template="<span></span>",
             footer_template='<div style="font-size:7pt;width:100%;text-align:center;color:#666;">'
                             'Appendix B, page <span class="pageNumber"></span> of <span class="totalPages"></span></div>')
    browser.close()

print(f"Wrote {OUT.relative_to(ROOT)}")
