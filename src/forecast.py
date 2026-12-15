"""Build local inference payloads only after the evaluation phase is sealed."""
import json
import numpy as np
import pandas as pd

from .experiment import (C, R, FINGERPRINTS, VERSION, STOCKS, SHORT, METRICS,
                         check_freeze, inputs, persist, preflight, read, save, table)
from .training import FEATURES
from .evaluation import price, probabilities
from .data_loader import sha, write_json


def validate(payload):
    json.dumps(payload, allow_nan=False)
    s = payload["symbol"]
    if (payload["model_version"] != VERSION or payload["dataset_fingerprint"] != FINGERPRINTS[s]
            or payload["last_completed_session"] != "2026-12-14" or not payload["instrument_id"].isdigit()
            or pd.Timestamp(payload["source_timestamp_utc"]).tzinfo is None):
        raise ValueError("Invalid provenance")
    if s == SHORT:
        if (payload["status"] != "insufficient_data" or not payload["message"]
                or any(k in payload for k in ("probability_up", "expected_return", "expected_price_irr"))):
            raise ValueError("Invalid insufficient-data payload")
        return
    if payload["status"] != "ok":
        raise ValueError("Missing forecast")
    for task in (C, R):
        if not payload[task+"_model"] or not all(payload["historical"][task][part]["n"] > 0
                                                for part in ("validation", "test")):
            raise ValueError("Incomplete model provenance")
    p, q = payload["probability_up"], payload["probability_non_up"]
    if not np.allclose(probabilities([p])[0], [q, p], atol=1e-12, rtol=0):
        raise ValueError("Probabilities must sum to one")
    close, ret = payload["current_close_irr"], payload["expected_return"]
    if close <= 0 or not np.isclose(price(close, ret), payload["expected_price_irr"], rtol=1e-12):
        raise ValueError("Inconsistent reconstructed price")
    if payload["direction_disagreement"] != ((p >= .5) != (ret > 0)):
        raise ValueError("Inconsistent direction flag")


def infer(s):
    check_freeze("selection")
    check_freeze("evaluation")
    ok = preflight(s)
    meta = read(s, "manifest")
    payload = dict(symbol=s, instrument_id=meta["instrument_id"], model_version=VERSION,
                   source_timestamp_utc=meta["files"]["daily.json"]["retrieved_utc"],
                   last_completed_session=meta["end"], dataset_fingerprint=FINGERPRINTS[s])
    if not ok:
        payload.update(status="insufficient_data", counts=[13, 4, 5],
                       message="13/4/5 observations fall below the required 250/50/50. No forecast.",
                       message_fa="سابقهٔ معاملاتی برای آموزش و ارزیابی کافی نیست. پیش‌بینی ارائه نمی‌شود.")
    else:
        latest, h = table(s, "inference"), table(s, "history")
        fitting = h.dropna(subset=[*FEATURES, "target_return"]).copy()
        if (len(latest) != 1 or latest.date.item() != h.date.max()
                or fitting.target_date.max() != latest.date.item()
                or len(fitting) != read(s, "features")["labeled"]
                or any(col.startswith("target") for col in latest)):
            raise ValueError("Wrong inference row or history")
        pd.testing.assert_frame_equal(inputs(latest), inputs(h.tail(1)).reset_index(drop=True))
        payload.update(status="ok", current_close_irr=float(latest.close.item()),
                       historical={}, inference_artifacts={})
        chosen = read(s, "model_selection")
        outputs = {}
        for task in (C, R):
            name = chosen[task]["champion"]
            params = chosen[task]["families"][name]["params"]
            _, pred, info = persist(s, "inference", task, name, params, fitting, latest)
            outputs[task] = float(pred[0])
            payload[task+"_model"] = name
            payload["inference_artifacts"][task] = info
            report = read(s, task)
            payload["historical"][task] = {k: report[k][name] for k in ("validation", "test")}
        p, r = outputs[C], outputs[R]
        payload.update(probability_up=p, probability_non_up=1-p, expected_return=r,
                       expected_price_irr=float(price(payload["current_close_irr"], r)),
                       direction_disagreement=(p >= .5) != (r > 0))
    validate(payload)
    save(s, "forecast", payload)
    return payload


def export():
    items = {}
    for symbol in (*STOCKS, SHORT):
        data = infer(symbol)
        path = f"results/metrics/{symbol}"
        item = dict(status=data["status"], dataset_fingerprint=FINGERPRINTS[symbol],
                    forecast=path + "/forecast.json",
                    forecast_sha256=sha((METRICS / symbol / "forecast.json").read_bytes()))
        if data["status"] == "ok":
            item.update(metrics=path, models=f"models/{symbol}/{{evaluation,inference}}/",
                        figures=f"results/figures/{symbol}/cp04/",
                        predictions=f"results/predictions/{symbol}/")
        items[symbol] = item
        print(symbol, data["status"], *(data.get(k) for k in
              ("current_close_irr", "probability_up", "probability_non_up", "expected_return",
               "expected_price_irr", "direction_disagreement")))
    summary = {}
    for t, metrics in [(C, ["macro_f1", "accuracy", "roc_auc", "brier", "log_loss"]),
                       (R, ["return_mae_pp", "return_rmse_pp", "relative_mae_improvement"])]:
        reports = [read(s, t) for s in STOCKS]
        summary[t] = {stage: {k: float(np.mean([a[stage][a["champion"]][k] for a in reports]))
                              for k in metrics} for stage in ("validation", "test")}
    write_json(METRICS / "cp04_manifest.json", dict(
        model_version=VERSION, symbols=items, macro_selected=summary,
        fingerprint="SHA-256 of concatenated LF-normalized manifest.json, eda.json, features.json",
        schema=dict(forecast="Local UTF-8 JSON. Branch on status before reading fields.",
                    ok="probability_up + probability_non_up = 1, expected_return fractional, prices in IRR. "
                       "historical[task][validation|test] refers to earlier fits. instrument_id is a string.",
                    insufficient_data="counts, message and message_fa only beyond provenance",
                    metrics="classification/regression.json by split and family, leaderboard.json by task, "
                            "sensitivity.json by subset, model_selection.json by task, experiment_log.json by draw",
                    predictions="Local {classification,regression}_test.csv, one row per sample",
                    models="Local {task}_{family}.joblib, evaluation or inference directory")))
