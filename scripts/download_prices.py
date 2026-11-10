"""One-off download of adjusted prices for the 15 stocks (Yahoo Finance).

Run once from the repo root:
    .venv/bin/python scripts/download_prices.py

What it does
1. Downloads DAILY prices adjusted for splits and dividends (auto_adjust=True)
   from 2016-09-01 to 2026-10-01 (end date exclusive) for all 15 tickers.
2. Saves the untouched daily snapshot to data/raw/ together with the download
   date. Yahoo restates adjusted prices after every dividend, so this saved
   snapshot (not a fresh download) is the dataset of record.
3. Takes the last available trading-day price of each month
   (resample("ME").last()) and records the actual trading date used.
4. Runs the data checks and saves data/processed/prices_monthly.csv/.xlsx,
   data/processed/month_end_trading_dates.csv and returns_monthly.csv.

The notebook loads data/processed/prices_monthly.csv and never re-downloads.
Correlations are deliberately NOT computed here.
"""

from datetime import date
from pathlib import Path

import pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

TICKERS = ["XOM", "CVX", "NEM", "JPM", "MSFT", "PG", "WMT", "NEE",
           "CAT", "UNP", "UNH", "LLY", "PLD", "VZ", "HD"]
START = "2016-09-01"
END = "2026-10-01"  # exclusive, so 30 Sep 2026 is the last day included
N_PRICES = 121
N_RETURNS = 120


def main() -> None:
    download_date = date.today().isoformat()

    # 1. Daily adjusted closes ------------------------------------------------
    data = yf.download(TICKERS, start=START, end=END, interval="1d",
                       auto_adjust=True, progress=False, threads=False)
    daily = data["Close"][TICKERS].copy()
    daily.index = pd.to_datetime(daily.index).tz_localize(None)
    daily.index.name = "Date"

    missing = [t for t in TICKERS if daily[t].isna().all()]
    if missing:
        raise RuntimeError(f"No data returned for {missing}; stop and report.")

    # Currency check (all must be USD)
    currencies = {t: yf.Ticker(t).fast_info.get("currency") for t in TICKERS}
    non_usd = {t: c for t, c in currencies.items() if c != "USD"}
    if non_usd:
        raise RuntimeError(f"Non-USD tickers: {non_usd}")

    # 2. Raw snapshot ----------------------------------------------------------
    RAW.mkdir(parents=True, exist_ok=True)
    raw_file = RAW / f"prices_daily_adjusted_{download_date}.csv"
    daily.to_csv(raw_file, float_format="%.10g")
    (RAW / "download_info.txt").write_text(
        "Source: Yahoo Finance via yfinance "
        f"{yf.__version__} (yf.download, interval='1d', auto_adjust=True)\n"
        f"Download date: {download_date}\n"
        f"Requested window: {START} to {END} (end exclusive)\n"
        f"Tickers: {', '.join(TICKERS)}\n"
        f"Currency (fast_info): {currencies}\n"
        f"Daily rows: {len(daily)}; first {daily.index[0].date()}, "
        f"last {daily.index[-1].date()}\n"
        f"Missing daily values per ticker: {daily.isna().sum().to_dict()}\n"
        f"Snapshot file: {raw_file.name}\n"
    )

    # 3. Last trading day of each month -----------------------------------------
    prices = daily.resample("ME").last()
    prices.index.name = "MonthEnd"
    # actual last trading date with a price, per stock and month
    trade_dates = (daily.notna()
                   .apply(lambda col: col.index.to_series().where(col))
                   .resample("ME").max())
    trade_dates.index.name = "MonthEnd"

    # 4. Checks ------------------------------------------------------------------
    assert prices.shape == (N_PRICES, len(TICKERS)), prices.shape
    assert not prices.isna().any().any(), "missing month-end prices"
    assert prices.index[0] == pd.Timestamp("2016-09-30")
    assert prices.index[-1] == pd.Timestamp("2026-09-30")
    assert (prices > 0).all().all(), "non-positive prices"
    # every stock uses the same trading date in each month
    assert (trade_dates.nunique(axis=1) == 1).all(), "trading dates differ"
    last_trade = trade_dates.iloc[:, 0].rename("LastTradingDay")
    assert (last_trade.dt.to_period("M") == prices.index.to_period("M")).all()

    returns = prices.pct_change(fill_method=None).dropna(how="any")
    assert returns.shape == (N_RETURNS, len(TICKERS)), returns.shape
    assert returns.index[0] == pd.Timestamp("2016-10-31")
    assert returns.index[-1] == pd.Timestamp("2026-09-30")
    big = returns.where(returns.abs() > 0.5).stack().dropna()
    if len(big):
        print("WARNING |monthly return| > 50%:\n", big)
    else:
        print("No monthly return exceeds +/-50%.")

    # 5. Save ------------------------------------------------------------------
    PROCESSED.mkdir(parents=True, exist_ok=True)
    prices.to_csv(PROCESSED / "prices_monthly.csv", float_format="%.10g")
    last_trade.to_frame().to_csv(PROCESSED / "month_end_trading_dates.csv")
    returns.to_csv(PROCESSED / "returns_monthly.csv", float_format="%.12g")
    with pd.ExcelWriter(PROCESSED / "prices_monthly.xlsx") as xw:
        out = prices.copy()
        out.insert(0, "LastTradingDay", last_trade.dt.date)
        out.index = out.index.date
        out.index.name = "MonthEnd"
        out.to_excel(xw, sheet_name="prices_monthly_USD")
        pd.DataFrame({"Note": [
            "Source: Yahoo Finance (yfinance), daily closes adjusted for "
            "splits and dividends (auto_adjust=True).",
            f"Download date: {download_date}.",
            "Price = last available trading-day close of each month; "
            "rows indexed by calendar month-end, actual date in LastTradingDay.",
            "Month-ends 30 Sep 2016 to 30 Sep 2026 (121 prices); "
            "returns Oct 2016 to Sep 2026 (120). All prices in USD.",
        ]}).to_excel(xw, sheet_name="notes", index=False)

    print(f"Saved {raw_file.relative_to(ROOT)} ({daily.shape}) and processed "
          f"files: prices {prices.shape}, returns {returns.shape}.")
    print("All checks passed.")


if __name__ == "__main__":
    main()
