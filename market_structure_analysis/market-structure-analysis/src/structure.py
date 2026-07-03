"""Detect market structure: swing highs/lows, HH/HL/LH/LL labels, trend state.

A swing high is a bar whose high is the highest within `lookback` bars on
each side; a swing low is defined symmetrically. Comparing consecutive
swings gives the classic structure labels:

    HH = higher high    HL = higher low    (uptrend behaviour)
    LH = lower high     LL = lower low     (downtrend behaviour)
"""

import pandas as pd


def find_swings(df: pd.DataFrame, lookback: int = 5) -> pd.DataFrame:
    """Return a DataFrame of swing points with columns: price, kind."""
    highs, lows = df["high"], df["low"]
    swings = []

    for i in range(lookback, len(df) - lookback):
        window_h = highs.iloc[i - lookback : i + lookback + 1]
        window_l = lows.iloc[i - lookback : i + lookback + 1]

        if highs.iloc[i] == window_h.max():
            swings.append((df.index[i], highs.iloc[i], "high"))
        elif lows.iloc[i] == window_l.min():
            swings.append((df.index[i], lows.iloc[i], "low"))

    out = pd.DataFrame(swings, columns=["date", "price", "kind"]).set_index("date")

    # Collapse consecutive same-kind swings, keeping the more extreme one,
    # so the sequence strictly alternates high / low.
    keep = []
    for date, row in out.iterrows():
        if keep and keep[-1][2] == row["kind"]:
            prev = keep[-1]
            better = (row["kind"] == "high" and row["price"] > prev[1]) or (
                row["kind"] == "low" and row["price"] < prev[1]
            )
            if better:
                keep[-1] = (date, row["price"], row["kind"])
        else:
            keep.append((date, row["price"], row["kind"]))

    return pd.DataFrame(keep, columns=["date", "price", "kind"]).set_index("date")


def label_structure(swings: pd.DataFrame) -> pd.DataFrame:
    """Add HH/HL/LH/LL labels by comparing each swing to the previous same-kind swing."""
    swings = swings.copy()
    labels = []
    last = {"high": None, "low": None}

    for _, row in swings.iterrows():
        kind, price = row["kind"], row["price"]
        prev = last[kind]
        if prev is None:
            labels.append("H" if kind == "high" else "L")
        elif kind == "high":
            labels.append("HH" if price > prev else "LH")
        else:
            labels.append("HL" if price > prev else "LL")
        last[kind] = price

    swings["label"] = labels
    return swings


def trend_state(swings: pd.DataFrame) -> pd.DataFrame:
    """Classify the running trend from structure labels.

    Uptrend   = latest high is HH and latest low is HL
    Downtrend = latest high is LH and latest low is LL
    Range     = anything mixed
    """
    swings = swings.copy()
    states = []
    last_label = {"high": None, "low": None}

    for _, row in swings.iterrows():
        last_label[row["kind"]] = row["label"]
        h, l = last_label["high"], last_label["low"]
        if h == "HH" and l == "HL":
            states.append("uptrend")
        elif h == "LH" and l == "LL":
            states.append("downtrend")
        else:
            states.append("range")

    swings["trend"] = states
    return swings
