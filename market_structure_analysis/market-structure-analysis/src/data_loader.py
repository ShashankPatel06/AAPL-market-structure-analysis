"""Load and clean OHLCV price data from a CSV file.

Expected columns: Date, Open, High, Low, Close, Volume
(case-insensitive; extra columns are ignored).
Works with CSVs exported from Yahoo Finance, TradingView, etc.
"""

import pandas as pd

REQUIRED = ["date", "open", "high", "low", "close", "volume"]


def load_ohlcv(path: str) -> pd.DataFrame:
    """Load an OHLCV CSV and return a cleaned, date-indexed DataFrame."""
    df = pd.read_csv(path)
    # normalize headers: lowercase, and strip ticker prefixes like "AAPL.Open"
    df.columns = [c.strip().lower().split(".")[-1] for c in df.columns]
    df = df.loc[:, ~df.columns.duplicated()]

    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"CSV is missing required columns: {missing}")

    df = df[REQUIRED].copy()
    return clean(df)


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Standard cleaning pipeline for raw price data."""
    n_raw = len(df)

    # Parse dates and coerce numerics; bad values become NaT/NaN
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Drop rows that could not be parsed, duplicates, and impossible candles
    df = df.dropna()
    df = df.drop_duplicates(subset="date", keep="first")
    df = df[(df["high"] >= df["low"]) & (df["low"] > 0)]

    # Sort chronologically and index by date
    df = df.sort_values("date").set_index("date")

    dropped = n_raw - len(df)
    if dropped:
        print(f"[clean] removed {dropped} invalid/duplicate rows ({n_raw} -> {len(df)})")

    return df
