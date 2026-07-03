"""Matplotlib visualizations for the market structure analysis."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

COLORS = {"HH": "#1f77b4", "HL": "#1f77b4", "LH": "#d62728", "LL": "#d62728",
          "H": "#7f7f7f", "L": "#7f7f7f"}
TREND_FILL = {"uptrend": "#1f77b4", "downtrend": "#d62728", "range": "#bdbdbd"}


def plot_structure(df: pd.DataFrame, swings: pd.DataFrame, path: str) -> None:
    """Price chart with swing points labelled HH/HL/LH/LL and trend regimes shaded."""
    fig, ax = plt.subplots(figsize=(14, 7))

    # Shade trend regimes between consecutive swing points
    dates = list(swings.index) + [df.index[-1]]
    for i, (_, row) in enumerate(swings.iterrows()):
        ax.axvspan(dates[i], dates[i + 1], color=TREND_FILL[row["trend"]], alpha=0.07)

    ax.plot(df.index, df["close"], color="#333333", lw=1.2, label="Close")
    ax.plot(df.index, df["ma20"], color="#ff7f0e", lw=1, alpha=0.8, label="MA20")
    ax.plot(df.index, df["ma50"], color="#2ca02c", lw=1, alpha=0.8, label="MA50")

    for date, row in swings.iterrows():
        c = COLORS[row["label"]]
        marker = "^" if row["kind"] == "low" else "v"
        offset = (0, -16) if row["kind"] == "low" else (0, 10)
        ax.scatter(date, row["price"], color=c, marker=marker, s=45, zorder=5)
        ax.annotate(row["label"], (date, row["price"]), textcoords="offset points",
                    xytext=offset, ha="center", fontsize=8, fontweight="bold", color=c)

    ax.set_title("Market Structure — swing points, HH/HL/LH/LL labels, trend regimes")
    ax.set_ylabel("Price")
    ax.legend(loc="upper left", fontsize=9)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def plot_eda(df: pd.DataFrame, path: str) -> None:
    """Four-panel EDA figure: returns distribution, volatility, drawdown, volume."""
    fig, axes = plt.subplots(2, 2, figsize=(14, 8))

    axes[0, 0].hist(df["return"].dropna(), bins=60, color="#1f77b4", alpha=0.85)
    axes[0, 0].axvline(0, color="#333", lw=0.8)
    axes[0, 0].set_title("Daily returns distribution")

    axes[0, 1].plot(df.index, df["volatility"], color="#ff7f0e", lw=1)
    axes[0, 1].set_title("Rolling 20-day volatility (annualized)")

    axes[1, 0].fill_between(df.index, df["drawdown"], 0, color="#d62728", alpha=0.6)
    axes[1, 0].set_title("Drawdown from running peak")

    axes[1, 1].bar(df.index, df["volume"], width=1.5, color="#2ca02c", alpha=0.6)
    axes[1, 1].set_title("Volume")

    for ax in axes.flat:
        ax.grid(alpha=0.25)
    fig.suptitle("Exploratory Data Analysis", fontweight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
