# CorpFinance

Mean–variance (Markowitz) portfolio analysis of 15 US large-cap stocks, one or
two from each of the 11 GICS sectors, using ten years of monthly data.

## What it does

- **Data:** daily closing prices adjusted for splits and dividends from Yahoo
  Finance, reduced to the last trading day of each month (30 Sep 2016 to
  30 Sep 2026: 121 prices and 120 monthly returns per stock, in USD).
- **Descriptive statistics:** annualised mean returns, standard deviations and
  the full correlation matrix of the 15 stocks.
- **Portfolio optimisation** with PyPortfolioOpt:
  - minimum-variance and maximum-Sharpe-ratio portfolios, first without short
    sales (weights 0% to 100%) and then with bounded short sales (−100% to 100%);
  - both efficient frontiers plotted in one figure;
  - an independent re-solve with SciPy (SLSQP) to check the results;
  - risk and return contributions of each stock.

Stocks: XOM, CVX, NEM, JPM, MSFT, PG, WMT, NEE, CAT, UNP, UNH, LLY, PLD, VZ, HD.

## Contents

| Path | Contents |
|---|---|
| `notebooks/technical_assignment.ipynb` | The full analysis, with outputs (also exported as PDF) |
| `data/raw/` | Daily price snapshot as downloaded, with the download date |
| `data/processed/` | Month-end prices (CSV/XLSX), actual trading dates, monthly returns |
| `outputs/tables/` | Result tables as CSV (unrounded, plus rounded versions) |
| `outputs/figures/` | Efficient-frontier chart and correlation heatmap (PNG and PDF) |
| `outputs/appendix_prices.pdf` | Printable table of the monthly prices |
| `scripts/download_prices.py` | One-off download and data checks |
| `scripts/make_price_appendix.py` | Builds the printable prices table |

## Reproduce

```bash
python3 -m venv .venv   # developed with Python 3.14
source .venv/bin/activate
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace notebooks/technical_assignment.ipynb
```

The notebook loads the saved price file and does not download again. Yahoo
restates adjusted prices after every dividend, so a fresh download would
differ slightly; the saved files are the dataset used throughout.
