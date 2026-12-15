"""Offline checks for trusted, locally generated CP04 artifacts."""
import json

import joblib
import numpy as np
import pandas as pd
from PIL import Image

from src.data_loader import ROOT, METRICS, sha
from src.evaluation import score, sensitivity
from src.experiment import (C, R, STOCKS, SHORT, PREDICTIONS, ORDER, check_freeze, flags_for,
                            inputs, predict, preflight, read, table)
from src.forecast import validate
from src.research_plots import CHARTS


def reload_predictions(info, frame, task):
    path = ROOT / info["path"]
    assert path.stat().st_size == info["bytes"] and sha(path.read_bytes()) == info["sha256"]
    return predict(task, joblib.load(path), inputs(frame))


def verify():
    check_freeze("selection")
    check_freeze("evaluation")
    manifest = json.loads((METRICS / "cp04_manifest.json").read_bytes())
    for s in (*STOCKS, SHORT):
        ok = preflight(s)
        entry = manifest["symbols"][s]
        assert sha((ROOT / entry["forecast"]).read_bytes()) == entry["forecast_sha256"]
        forecast = read(s, "forecast")
        validate(forecast)
        assert forecast["status"] == entry["status"]
        if not ok:
            assert s == SHORT and not (ROOT / "models" / s).exists()
            print(s, "insufficient data, no model")
            continue
        test, latest = table(s, "test"), table(s, "inference")
        assert latest.close.item() == forecast["current_close_irr"]
        assert latest.instrument_id.item() == forecast["instrument_id"]
        choices, log = read(s, "model_selection"), read(s, "experiment_log")
        assert len(log["attempts"]) == 67 and all(a["failure"] is None for a in log["attempts"])
        outputs = {}
        for task in (C, R):
            report = read(s, task)
            champion = choices[task]["champion"]
            assert champion == forecast[task+"_model"] == report["champion"]
            assert champion == read(s, "leaderboard")[task]["validation"][0]["model"]
            saved = pd.read_csv(PREDICTIONS / s / f"{task}_test.csv", parse_dates=["date"])
            assert saved.date.equals(test.date)
            outputs[task] = {}
            for name in ORDER[task]:
                info = report["artifacts"][name]
                assert "/evaluation/" in info["path"] and info["n_fit"] == choices["n_fit"] + choices["n_validation"]
                p = reload_predictions(info, test, task)
                outputs[task][name] = p
                assert score(task, test, p) == report["test"][name]
                np.testing.assert_allclose(p, saved[name+("_p_up" if task == C else "_return")], atol=1e-14)
                if task == C:
                    np.testing.assert_allclose(p+saved[name+"_p_non_up"], 1)
                else:
                    np.testing.assert_allclose(test.close*(1+p), saved[name+"_price"])
            info = forecast["inference_artifacts"][task]
            assert "/inference/" in info["path"] and info["n_fit"] == read(s, "features")["labeled"]
            value = reload_predictions(info, latest, task).item()
            assert value == forecast["probability_up" if task == C else "expected_return"]
        assert sensitivity(test, flags_for(s, test), outputs) == read(s, "sensitivity")
        for chart in CHARTS:
            with Image.open(ROOT / "results/figures" / s / "cp04" / (chart+".png")) as im:
                assert all(round(dpi) == 300 for dpi in im.info["dpi"])
                im.verify()
        print(s, "14 artifacts reloaded, test scores, sensitivities, forecast and 12 charts verified")


if __name__ == "__main__":
    verify()
