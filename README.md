# CorpFinance: Corporate Finance Technical Assignment (EC3318/MN3101)

Markowitz portfolio analysis of 15 US-listed stocks using monthly adjusted
closing prices from Yahoo Finance (month-ends 30 Sep 2016 to 30 Sep 2026,
giving 120 monthly returns, Oct 2016 to Sep 2026; prices in USD).

## Layout

| Path | Contents |
|---|---|
| `data/raw/` | Daily adjusted-price snapshot as downloaded, with the download date |
| `data/processed/` | `prices_monthly.csv` / `.xlsx` (121 × 15 month-end prices), `returns_monthly.csv` (120 × 15) |
| `notebooks/technical_assignment.ipynb` | The single submission notebook (Tasks 1 and 2) |
| `outputs/tables/` | Tables 1–3 (unrounded CSV plus formatted versions) |
| `outputs/figures/` | Figure 1 (PNG at 300 dpi and PDF) |
| `scripts/download_prices.py` | One-off download script; the notebook loads the saved data and does not re-download |

## Reproduce

```bash
python3 -m venv .venv   # developed with Python 3.14
source .venv/bin/activate
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace notebooks/technical_assignment.ipynb
```

The saved price files are the dataset of record: Yahoo restates adjusted
prices after every dividend, so a fresh download will differ slightly.

## Submission PDFs

```bash
# Notebook -> PDF (professor's command; needs Chromium via Playwright once)
playwright install chromium
jupyter nbconvert --to webpdf --template classic notebooks/technical_assignment.ipynb
# -> notebooks/technical_assignment.pdf  (submission Appendix A)

# Monthly prices -> PDF
python scripts/make_price_appendix.py
# -> outputs/appendix_prices.pdf  (submission Appendix B)
```

The submission is one PDF: report (with coversheet) -> notebook PDF -> prices appendix.
