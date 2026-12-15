"""Replay each requested immutable snapshot, validate and plot."""
import sys
from src.data_loader import SYMBOLS
from src.plots import eda_plots
from src.preprocessing import prepare

if __name__ == "__main__":
    for symbol in sys.argv[1:] or SYMBOLS:
        frame, report = prepare(symbol)
        eda_plots(frame, report)
        print(symbol, report["start"], report["end"], len(frame))
