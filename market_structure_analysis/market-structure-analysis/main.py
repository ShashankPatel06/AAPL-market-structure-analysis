"""Investment Market Structure Analysis System — pipeline entry point.

Usage:
    python main.py                       # analyze the bundled sample dataset
    python main.py path/to/prices.csv    # analyze your own OHLCV CSV

Outputs (written to ./output):
    structure_chart.png   annotated price chart with HH/HL/LH/LL swings
    eda_panels.png        returns / volatility / drawdown / volume panels
    report.txt            plain-text summary statistics
"""

import os
import sys

from src.data_loader import load_ohlcv
from src.structure import find_swings, label_structure, trend_state
from src.analysis import add_features, summary
from src.visualize import plot_structure, plot_eda

DEFAULT_CSV = os.path.join("data", "sample_ohlcv.csv")
OUT_DIR = "output"


def run(csv_path: str) -> None:
    os.makedirs(OUT_DIR, exist_ok=True)

    print(f"[load]  {csv_path}")
    df = load_ohlcv(csv_path)

    print("[eda]   computing returns, moving averages, volatility, drawdown")
    df = add_features(df)

    print("[swing] detecting swing highs/lows and labelling structure")
    swings = trend_state(label_structure(find_swings(df, lookback=5)))

    print("[plot]  rendering charts")
    plot_structure(df, swings, os.path.join(OUT_DIR, "structure_chart.png"))
    plot_eda(df, os.path.join(OUT_DIR, "eda_panels.png"))

    report = summary(df, swings)
    with open(os.path.join(OUT_DIR, "report.txt"), "w") as f:
        f.write(report + "\n")

    print("\n" + report)
    print(f"\nDone. Charts and report saved to ./{OUT_DIR}/")


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_CSV)
