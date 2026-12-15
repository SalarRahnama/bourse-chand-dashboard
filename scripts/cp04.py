"""Run offline CP04 phases in the approved order."""
import argparse
from threadpoolctl import threadpool_limits

from src import experiment as exp


def run(stage):
    for symbol in exp.COUNTS:
        exp.preflight(symbol)
    if stage in ("select", "all"):
        for symbol in exp.STOCKS:
            exp.select(symbol)
        exp.freeze("selection", ["model_selection", "experiment_log"])
    if stage in ("evaluate", "all"):
        for symbol in exp.STOCKS:
            exp.evaluate(symbol)
        exp.freeze("evaluation", ["classification", "regression", "sensitivity", "leaderboard"])
    if stage in ("infer", "all"):
        from src.forecast import export
        export()
    if stage in ("plot", "all"):
        from src.research_plots import generate
        generate()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["select", "evaluate", "infer", "plot", "all"],
                        default="all", nargs="?")
    with threadpool_limits(limits=1):
        run(parser.parse_args().stage)
