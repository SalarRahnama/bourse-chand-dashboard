"""Read the pinned CP03/04 evidence. Never load a model or request market data."""
from io import BytesIO
import json
from pathlib import Path

import pandas as pd

from src.data_loader import ROOT, normalize_symbol, sha
from src.experiment import C, R, FEATURES, STOCKS, SHORT, VERSION, FINGERPRINTS, check_freeze
from src.forecast import validate
from .schemas import Forecast, Project, Stock

NAMES = dict(zip((*STOCKS, SHORT), ("Isfahan Oil Refining", "National Iranian Copper Industries",
                                    "Mobarakeh Steel", "Zobgaran Rangin Felez"), strict=True))
PINS = json.loads(Path(__file__).with_name("snapshot.json").read_bytes())
BASE = ("price", "volume", "returns", "missing", "statistics", "volatility",
        "correlation", "distributions", "classes", "partitions")
ADVANCED = ("classification", "regression", "confusion", "roc", "reliability", "prices",
            "returns", "residuals", "importance", "search", "rolling", "sensitivity")


class Problem(Exception):
    def __init__(self, code, status=503):
        self.code, self.status = code, status


def resolve(value):
    try:
        s = normalize_symbol(value)
    except ValueError:
        s = None
    if s not in NAMES:
        raise Problem("unsupported_symbol", 404)
    return s


def checked(path, expected=None):
    target = ROOT / path
    if not target.resolve().is_relative_to(ROOT):
        raise Problem("invalid_artifact")
    data = target.read_bytes()
    if sha(data) != (expected or PINS[path]):
        raise Problem("invalid_artifact")
    return data


def manifest():
    return json.loads(checked("results/metrics/cp04_manifest.json"))


def metadata(s):
    data = [(ROOT / "results/metrics" / s / f"{n}.json").read_bytes().replace(b"\r\n", b"\n")
            for n in ("manifest", "eda", "features")]
    if sha(b"".join(data)) != FINGERPRINTS[s]:
        raise Problem("invalid_artifact")
    return tuple(map(json.loads, data))


def report(s, name):
    phase = "selection" if name in ("model_selection", "experiment_log") else "evaluation"
    freeze = json.loads(checked(f"results/metrics/cp04_{phase}.json"))
    key = f"{s}/{name}.json"
    return json.loads(checked("results/metrics/"+key, freeze["hashes"][key]))


def figures(s):
    files = {k: f"results/figures/{s}/{k}.png" for k in BASE}
    if s in STOCKS:
        files.update({"cp04-"+k: f"results/figures/{s}/cp04/{k}.png" for k in ADVANCED})
    return files


def stock(s):
    raw, audit, _ = metadata(s)
    identity = raw["identity"]
    return Stock(symbol=s, company=identity["lVal30"].translate(str.maketrans("يك", "یک")).strip(),
                 company_en=NAMES[s], exchange="TSE" if identity["flow"] == 1 else "IFB",
                 instrument_id=raw["instrument_id"], instrument_code=identity["instrumentID"],
                 start=audit["start"], end=audit["end"], sessions=audit["clean_rows"],
                 status=manifest()["symbols"][s]["status"])


def detail(s):
    raw, audit, meta = metadata(s)
    return dict(**stock(s).model_dump(), source=raw["provider"], raw_rows=raw["raw_rows"],
                audit=audit, features=meta["features"], partitions=meta["partitions"],
                warmup=meta["warmup"], usable=meta["usable"], labeled=meta["labeled"],
                purged=meta["purged"], figures=list(figures(s)))


def frame(s, key):
    spec = metadata(s)[2]
    digest = spec["clean_sha256"] if key == "clean" else spec["sha256"][key]
    data = checked(f"data/processed/{s}/{key}.csv", digest)
    return pd.read_csv(BytesIO(data), dtype={"instrument_id": str})


def records(df):
    return df.astype(object).where(df.notna(), None).to_dict("records")


def forecast(s):
    ref = manifest()["symbols"][s]
    data = json.loads(checked(f"results/metrics/{s}/forecast.json", ref["forecast_sha256"]))
    validate(data)
    item = stock(s)
    if (data["symbol"] != s or data["instrument_id"] != item.instrument_id
            or data["last_completed_session"] != item.end
            or data["dataset_fingerprint"] != ref["dataset_fingerprint"]):
        raise Problem("invalid_artifact")
    if s == SHORT:
        data["minimum"] = [250, 50, 50]
    else:
        selected = report(s, "model_selection")
        if data["current_close_irr"] != frame(s, "clean").close.iloc[-1]:
            raise Problem("invalid_artifact")
        for task in (C, R):
            name = data[task + "_model"]
            actual = report(s, task)
            if (selected[task]["champion"] != name or actual["champion"] != name
                    or any(data["historical"][task][part] != actual[part][name]
                           for part in ("validation", "test"))):
                raise Problem("invalid_artifact")
    return Forecast.model_validate(data)


def evaluation(s):
    result = {"status": "ok", "selection": report(s, "model_selection"),
              "leaderboard": report(s, "leaderboard")}
    for task in (C, R):
        info = report(s, task)
        info.pop("artifacts")
        result[task] = info
    return result


def predictions(s, task):
    data = checked(f"results/predictions/{s}/{task}_test.csv")
    return records(pd.read_csv(BytesIO(data)))


def project():
    m = manifest()
    entries = [stock(s) for s in NAMES]
    if (set(m["symbols"]) != set(NAMES) or m["model_version"] != VERSION
            or len({v.end for v in entries}) != 1
            or any(tuple(metadata(s)[2]["features"]) != FEATURES for s in NAMES)):
        raise Problem("invalid_artifact")
    return Project(snapshot=entries[0].end, version=VERSION, acquired=len(entries),
                   evaluated=sum(v.status == "ok" for v in entries), predictors=len(FEATURES),
                   experiments=sum(len(report(s, "experiment_log")["attempts"]) for s in STOCKS),
                   figures=sum(path in PINS and (ROOT/path).is_file()
                               for s in NAMES for path in figures(s).values()), macro=m["macro_selected"])


def verify():
    project()
    for phase in ("selection", "evaluation"):
        checked(f"results/metrics/cp04_{phase}.json")
        check_freeze(phase)
    for s in NAMES:
        forecast(s)
        for key in ("clean", "history", "train", "validation", "test", "inference"):
            frame(s, key)
        for path in figures(s).values():
            checked(path)
        if s in STOCKS:
            for task in (C, R):
                checked(f"results/predictions/{s}/{task}_test.csv")


if __name__ == "__main__":
    verify()
    print("CP04 presentation snapshot verified.")
