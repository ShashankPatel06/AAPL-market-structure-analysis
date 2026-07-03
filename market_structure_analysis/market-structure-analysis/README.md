# Investment Market Structure Analysis System

A Python system for analyzing market structure in financial price data. It cleans raw
OHLCV datasets, detects swing highs and lows, labels them with classic structure tags
(HH / HL / LH / LL), classifies trend regimes, runs exploratory data analysis, and
produces annotated charts and a summary report.

## What it does

1. **Data cleaning** — parses dates, coerces numeric columns, drops duplicates,
   missing values, and impossible candles (high < low), and sorts chronologically.
2. **Swing detection** — finds local swing highs/lows using a symmetric lookback
   window, then enforces an alternating high/low sequence.
3. **Structure labeling** — compares each swing to the previous swing of the same
   kind to label it HH (higher high), HL (higher low), LH (lower high), or LL
   (lower low).
4. **Trend classification** — HH + HL → uptrend, LH + LL → downtrend, mixed → range.
5. **EDA** — daily returns, 20/50-day moving averages, rolling annualized
   volatility, and drawdown from the running peak.
6. **Visualization** — an annotated price chart with labeled swings and shaded
   trend regimes, plus a four-panel EDA figure.

## Usage

```bash
pip install -r requirements.txt

# Run on real Apple (AAPL) daily data, 2015-2017 (bundled)
python main.py data/aapl.csv

# Run on the bundled synthetic sample dataset
python main.py

# Or run on your own data (e.g. a CSV exported from Yahoo Finance)
python main.py path/to/prices.csv
```

The input CSV needs columns: `Date, Open, High, Low, Close, Volume`
(case-insensitive; ticker-prefixed headers like AAPL.Open are handled). Outputs are written to `./output/`:

| File | Description |
|---|---|
| `structure_chart.png` | Price with HH/HL/LH/LL swing labels and trend shading |
| `eda_panels.png` | Returns distribution, volatility, drawdown, volume |
| `report.txt` | Summary statistics and structure counts |

## Project layout

```
main.py               pipeline entry point
src/data_loader.py    CSV loading and cleaning
src/structure.py      swing detection, HH/HL/LH/LL labeling, trend state
src/analysis.py       EDA features and summary report
src/visualize.py      matplotlib charts
data/aapl.csv         real AAPL daily OHLCV data, Feb 2015 - Feb 2017
                      (source: plotly/datasets public repo)
data/sample_ohlcv.csv synthetic sample (includes deliberately dirty rows
                      to exercise the cleaning pipeline)
```

## Ideas for extension

- Multi-timeframe structure (weekly swings confirming daily trend)
- Break-of-structure (BOS) and change-of-character (CHoCH) detection
- Backtest a simple structure-following strategy
- Support/resistance zones derived from swing clusters
