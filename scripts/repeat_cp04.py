"""Repeat the primary stock's validation experiment without altering the frozen results."""
from threadpoolctl import threadpool_limits

from src.experiment import C, R, STOCKS, check_freeze, preflight, read, search, table


def repeat():
    symbol = STOCKS[0]
    preflight(symbol)
    check_freeze("selection")
    train, val = table(symbol, "train"), table(symbol, "validation")
    log = []
    for task in (C, R):
        chosen, _ = search(task, train, val, log)
        if chosen != read(symbol, "model_selection")[task]:
            raise ValueError(f"{task} selections changed")
    original = read(symbol, "experiment_log")["attempts"]
    for row, ref in zip(log, original, strict=True):
        for key in ("task", "family", "params", "draw", "seed", "validation", "failure"):
            if row[key] != ref[key]:
                raise ValueError(f"Mismatch in {key}")
    print(symbol, len(log), "identical validation results and selections, excluding timings")


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        repeat()
