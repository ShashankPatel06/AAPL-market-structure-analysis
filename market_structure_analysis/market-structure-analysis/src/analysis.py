"""Exploratory data analysis on cleaned OHLCV data."""

import pandas as pd


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add derived analysis columns: returns, moving averages, volatility, drawdown."""
    df = df.copy()
    df["return"] = df["close"].pct_change()
    df["ma20"] = df["close"].rolling(20).mean()
    df["ma50"] = df["close"].rolling(50).mean()
    df["volatility"] = df["return"].rolling(20).std() * (252 ** 0.5)  # annualized
    running_max = df["close"].cummax()
    df["drawdown"] = df["close"] / running_max - 1
    return df


def summary(df: pd.DataFrame, swings: pd.DataFrame) -> str:
    """Build a plain-text EDA report."""
    total_ret = df["close"].iloc[-1] / df["close"].iloc[0] - 1
    label_counts = swings["label"].value_counts().to_dict()
    trend_counts = swings["trend"].value_counts().to_dict()

    lines = [
        "MARKET STRUCTURE ANALYSIS — SUMMARY REPORT",
        "=" * 46,
        f"Period            : {df.index[0].date()} -> {df.index[-1].date()}",
        f"Trading days      : {len(df)}",
        f"First / last close: {df['close'].iloc[0]:.2f} / {df['close'].iloc[-1]:.2f}",
        f"Total return      : {total_ret:+.1%}",
        f"Best day          : {df['return'].max():+.2%}",
        f"Worst day         : {df['return'].min():+.2%}",
        f"Ann. volatility   : {df['volatility'].iloc[-1]:.1%} (latest 20d window)",
        f"Max drawdown      : {df['drawdown'].min():.1%}",
        "",
        f"Swing points      : {len(swings)}",
        f"Structure labels  : " + ", ".join(f"{k}={v}" for k, v in sorted(label_counts.items())),
        f"Trend regimes     : " + ", ".join(f"{k}={v}" for k, v in sorted(trend_counts.items())),
        f"Current structure : {swings['trend'].iloc[-1].upper()}",
    ]
    return "\n".join(lines)
