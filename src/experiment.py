"""CP04 phases on the immutable CP03 snapshot. Run via scripts.cp04."""
import json
from time import perf_counter

import joblib
import numpy as np
import pandas as pd

from .data_loader import ROOT, METRICS, RAW, sha, write_json, replay
from .preprocessing import PROCESSED
from .training import C, R, SEED, FEATURES, ORDER, fit, inputs, predict, rank, search
from .evaluation import binary, diagnostics, price, probabilities, score, sensitivity

VERSION = "cp04.1-20261214"
MODELS = ROOT / "models"
PREDICTIONS = ROOT / "results/predictions"
STOCKS = ("شپنا", "فملی", "فولاد")
SHORT = "فنقره"
COUNTS = dict(zip((*STOCKS, SHORT), [(351, 116, 118), (345, 115, 116), (328, 109, 110), (13, 4, 5)]))
FINGERPRINTS = {
    "فنقره": "24712ade6ac775bf4c7e9321a9507a8a3ab63c322fb068e9b398db5bd536fa5c",
    "فولاد": "f5636fdd41513d8ae3c2e1adc2ce9d42398f303960f938657254354698dad514",
    "فملی": "7dfbd949f59635ec3adb70a28d455dcb849eac9e18bad28fc8623cc20eb43870",
    "شپنا": "563cfaaf8b197bbcefd79402a95fcd32ad895536c33dbf569b2f31d06bbad7a2",
}
SPLITS = ("train", "validation", "test")


def read(symbol, name):
    return json.loads((METRICS / symbol / (name + ".json")).read_bytes())


def save(symbol, name, data):
    write_json(METRICS / symbol / (name + ".json"), data)


def table(symbol, key):
    meta = read(symbol, "features")
    digest = meta["clean_sha256"] if key == "clean" else meta["sha256"][key]
    path = PROCESSED / symbol / (key + ".csv")
    if sha(path.read_bytes()) != digest:
        raise ValueError(f"{symbol}/{key} changed")
    frame = pd.read_csv(path, dtype={"instrument_id": str}, parse_dates=["date"])
    if "target_date" in frame:
        frame.target_date = pd.to_datetime(frame.target_date)
    return frame


def eligible(blocks):
    return all(len(blocks[k]) >= minimum and set(binary(blocks[k].target_return)) == {0, 1}
               for k, minimum in zip(SPLITS, (250, 50, 50)))


def preflight(symbol):
    payload = b"".join((METRICS / symbol / f).read_bytes().replace(b"\r\n", b"\n")
                       for f in ("manifest.json", "eda.json", "features.json"))
    if sha(payload) != FINGERPRINTS[symbol]:
        raise ValueError("Frozen CP03 metadata mismatch")
    replay(symbol)
    spec = read(symbol, "features")
    if tuple(spec["features"]) != FEATURES or spec["inference"] != "2026-12-14":
        raise ValueError("Wrong predictor schema or snapshot")
    frames = {k: table(symbol, k) for k in (*SPLITS, "clean", "history", "inference")}
    previous = None
    for name, count in zip(SPLITS, COUNTS[symbol]):
        d, row = frames[name], spec["partitions"][name]
        inputs(d)
        if (len(d) != count or not d.symbol.eq(symbol).all() or not d.date.is_unique
                or not d.date.is_monotonic_increasing or not d.target_date.gt(d.date).all()
                or (previous is not None and previous >= d.date.min())
                or str(d.date.min().date()) != row["start"] or str(d.date.max().date()) != row["end"]
                or str(d.target_date.max().date()) != row["last_target"]):
            raise ValueError(f"Bad boundaries for {symbol}/{name}")
        previous = d.target_date.max()
    if eligible(frames) != (symbol in STOCKS):
        raise ValueError("Unexpected eligibility")
    return eligible(frames)


def select(symbol):
    if symbol not in STOCKS or not preflight(symbol):
        raise ValueError("Ineligible instrument")
    train, val = table(symbol, "train"), table(symbol, "validation")
    log, durations = [], {}
    selection = dict(model_version=VERSION, dataset_fingerprint=FINGERPRINTS[symbol], seed=SEED,
                     features=list(FEATURES), n_fit=len(train), n_validation=len(val))
    try:
        for task in (C, R):
            selection[task], durations[task] = search(task, train, val, log)
    finally:
        save(symbol, "experiment_log", dict(search_seconds=durations, attempts=log))
    save(symbol, "model_selection", selection)
    print(symbol, len(log), "attempts", *(selection[t]["champion"] for t in (C, R)), flush=True)


def freeze(phase, names):
    files = {f"{s}/{n}.json": sha((METRICS / s / (n+".json")).read_bytes())
             for s in STOCKS for n in names}
    write_json(METRICS / f"cp04_{phase}.json", dict(model_version=VERSION, hashes=files))


def check_freeze(phase):
    data = json.loads((METRICS / f"cp04_{phase}.json").read_bytes())
    for name, digest in data["hashes"].items():
        if sha((METRICS / name).read_bytes()) != digest:
            raise ValueError(f"Frozen {phase} changed: {name}")


def persist(symbol, phase, task, name, params, fitting, sample):
    model, training = fit(task, name, params, fitting)
    x = inputs(sample)
    start = perf_counter()
    pred = predict(task, model, x)
    latency = perf_counter() - start
    path = MODELS / symbol / phase / f"{task}_{name}.joblib"
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path, compress=3)
    restored = joblib.load(path)
    np.testing.assert_array_equal(pred, predict(task, restored, x))
    info = dict(path=path.relative_to(ROOT).as_posix(), bytes=path.stat().st_size,
                sha256=sha(path.read_bytes()), n_fit=len(fitting), n_predictions=len(x),
                training_seconds=training, prediction_seconds=latency)
    return restored, pred, info


def permutation(task, model, test, reference):
    rng = np.random.default_rng(SEED)
    x = inputs(test)
    rows = []
    for col in FEATURES:
        values = []
        for _ in range(10):
            altered = x.assign(**{col: rng.permutation(x[col])})
            result = score(task, test, predict(task, model, altered))
            values.append(reference["macro_f1"] - result["macro_f1"] if task == C else
                          result["return_mae"] - reference["return_mae"])
        rows.append(dict(feature=col, mean=float(np.mean(values)), std=float(np.std(values))))
    return sorted(rows, key=lambda a: -a["mean"])


def flags_for(symbol, test):
    meta = read(symbol, "manifest")
    path = RAW / symbol / meta["snapshot"] / "adjustments.json"
    if sha(path.read_bytes()) != meta["files"]["adjustments.json"]["sha256"]:
        raise ValueError("Adjustment archive mismatch")
    dates = [str(x["dEven"]) for x in json.loads(path.read_bytes())["priceAdjust"]]
    return diagnostics(test, table(symbol, "clean"), pd.to_datetime(dates, format="%Y%m%d"))


def leaderboard(task, results):
    output = {"champion": results["champion"]}
    for stage in ("validation", "test"):
        data = results[stage]
        ordered = sorted(data, key=lambda n: rank(task, n, data[n]))
        output[stage] = [dict(model=n, baseline=n in ORDER[task][:3],
                              selected=n == results["champion"],
                              **{k: data[n][k] for k in (["macro_f1", "accuracy", "brier"] if task == C
                                                         else ["return_mae", "return_rmse", "price_mae"])})
                         for n in ordered]
    return output


def evaluate(symbol):
    check_freeze("selection")
    choices = read(symbol, "model_selection")
    fitting = pd.concat([table(symbol, k) for k in SPLITS[:2]], ignore_index=True)
    test = table(symbol, "test")
    if fitting.target_date.max() >= test.date.min():
        raise ValueError("Test overlap")
    flags = flags_for(symbol, test)
    outputs, boards = {}, {}
    folder = PREDICTIONS / symbol
    folder.mkdir(parents=True, exist_ok=True)
    for task in (C, R):
        config = choices[task]
        results = dict(champion=config["champion"], diagnostic_model=config["diagnostic_model"],
                       validation={}, test={}, artifacts={})
        preds = outputs[task] = {}
        rows = pd.concat([test[["date", "target_date", "close", "target_return", "target_price",
                               "target_direction"]], flags], axis=1)
        rows["target_up"] = binary(test.target_return)
        for name, item in config["families"].items():
            model, pred, artifact = persist(symbol, "evaluation", task, name, item["params"], fitting, test)
            preds[name] = pred
            results["validation"][name] = item["validation"]
            results["test"][name] = score(task, test, pred)
            results["artifacts"][name] = artifact
            if name == config["diagnostic_model"]:
                results["importance"] = permutation(task, model, test, results["test"][name])
            if task == C:
                rows[name+"_p_up"], rows[name+"_p_non_up"] = pred, 1-pred
            else:
                rows[name+"_return"], rows[name+"_price"] = pred, price(test.close, pred)
        rows.to_csv(folder / f"{task}_test.csv", index=False, lineterminator="\n")
        save(symbol, task, results)
        boards[task] = leaderboard(task, results)
    save(symbol, "leaderboard", boards)
    save(symbol, "sensitivity", sensitivity(test, flags, outputs))
    print(symbol, "test metrics saved", flush=True)
