"""Run CP02 and CP03 against the active CP01 manifests."""
import sys

from src.data_loader import SYMBOLS
from src.feature_plots import draw
from src.features import export
from src.plots import eda_plots
from src.preprocessing import prepare


def run(symbol):
    d, audit = prepare(symbol)
    eda_plots(d, audit)
    parts, stats = export(d, audit)
    draw(d, parts, stats)
    print(symbol, len(d), "trades,", stats["usable"], "usable,",
          *(f"{name}={len(p)}" for name, p in parts.items()), flush=True)


if __name__ == "__main__":
    for ticker in sys.argv[1:] or SYMBOLS:
        run(ticker)
