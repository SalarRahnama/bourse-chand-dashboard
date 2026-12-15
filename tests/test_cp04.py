"""Offline unit tests. All simulated observations are confined to tests."""
import inspect
import json

import joblib
import numpy as np
import pandas as pd
import pytest

from src import training
from src.evaluation import binary, classify, diagnostics, price, probabilities, regress, sensitivity
from src.experiment import eligible, VERSION, SHORT, FINGERPRINTS
from src.forecast import validate
from src.training import Baseline, C, R, FEATURES, fit, inputs, predict, rank, search


def block(n=40, start="2024-01-01"):
    d = pd.DataFrame(np.random.default_rng(42).normal(size=(n, 18)), columns=FEATURES)
    d["date"] = pd.date_range(start, periods=n)
    d["target_date"] = d.date + pd.Timedelta(days=1)
    d["target_return"] = np.resize([-.02, 0., .01, .02], n)
    d["target_direction"] = np.sign(d.target_return)
    d["close"] = 100
    d["target_price"] = price(d.close, d.target_return)
    d["instrument_id"] = "123"
    return d


def test_up_preserves_zero():
    d = block(4)
    assert binary(d.target_return).tolist() == [0, 0, 1, 1]
    assert d.target_direction.tolist() == [-1, 0, 1, 1]
    with pytest.raises(ValueError):
        binary([np.nan])


def test_whitelist_and_future_columns():
    d = block()
    x = inputs(d.assign(reference_break=True, target_up=1, future_close=1))
    assert tuple(x) == FEATURES and len(FEATURES) == 18
    pd.testing.assert_frame_equal(x, inputs(d.assign(target_price=-99, close=9, target_return=20)))
    with pytest.raises(ValueError):
        inputs(d.drop(columns="body"))
    with pytest.raises(ValueError):
        predict(C, Baseline("direction"), d)


@pytest.mark.parametrize("task,name", [(C, "logistic"), (R, "ridge")])
def test_fit_only_scaler_and_reload(task, name, tmp_path):
    d = block()
    model, _ = fit(task, name, {}, d)
    latest = inputs(d.tail(1).assign(ret_1=1000).drop(columns=["target_return", "target_date"]))
    pred = predict(task, model, latest)
    assert pred.shape == (1,)
    np.testing.assert_allclose(model[0].mean_, inputs(d).mean())
    path = tmp_path / "test.joblib"
    joblib.dump(model, path)
    np.testing.assert_array_equal(pred, predict(task, joblib.load(path), latest))


def test_validation_selection_no_test_argument(monkeypatch):
    assert list(inspect.signature(search).parameters) == ["task", "train", "validation", "log"]
    train, val = block(), block(20, "2024-06-01")
    seen = []
    real_fit = training.fit

    def audit(task, name, params, frame):
        seen.append(frame is train)
        return real_fit(task, name, params, frame)

    monkeypatch.setattr(training, "fit", audit)
    monkeypatch.setattr(training, "configurations", lambda name: [{}])
    log = []
    selected, _ = search(R, train, val, log)
    assert all(seen) and len(seen) == 6
    assert selected["champion"] == min(log, key=lambda a: rank(R, a["family"], a["validation"]))["family"]
    with pytest.raises(ValueError, match="Overlapping"):
        search(C, train, train, [])


def test_ties():
    assert rank(C, "majority", dict(macro_f1=.5, brier=.25)) < rank(
        C, "logistic", dict(macro_f1=.5, brier=.25))
    assert rank(R, "ridge", dict(return_mae=.1, return_rmse=.2)) < rank(
        R, "zero", dict(return_mae=.1, return_rmse=.3))


def test_baselines():
    d = block(4).assign(ret_1=[.1, 0, -.2, .2])
    x = inputs(d)
    for task, name, expected in [(C, "majority", [1]*4), (C, "frequency", [.5]*4),
                                  (C, "direction", [1, 0, 0, 1]), (R, "mean", [.0025]*4),
                                  (R, "zero", [0]*4), (R, "previous", d.ret_1)]:
        model, _ = fit(task, name, {}, d)
        np.testing.assert_allclose(predict(task, model, x), expected)


def test_probabilities_and_threshold():
    np.testing.assert_allclose(probabilities([0, .35, 1]).sum(axis=1), 1)
    assert classify([0, 1], [.49, .50])["accuracy"] == 1
    for p in (1.001, -.01, np.inf, np.nan):
        with pytest.raises(ValueError):
            probabilities([p])


def test_classification_metrics():
    m = classify([0, 0, 1, 1], [.1, .7, .8, .9])
    assert m["confusion_matrix"] == [[1, 1], [0, 2]]
    assert m["macro_f1"] == pytest.approx((2/3+.8)/2)
    assert m["roc_auc"] == 1 and m["balanced_accuracy"] == .75
    assert m["brier"] == pytest.approx(.55/4)
    assert m["log_loss"] == pytest.approx(-np.log([.9, .3, .8, .9]).mean())
    assert sum(v["n"] for v in m["reliability"]) == 4
    m = classify([1, 1], [0, 0])
    assert m["roc_auc"] is None and m["mcc"] is None and m["balanced_accuracy"] is None
    assert not m["per_class"]["up"]["precision_defined"]
    json.dumps(m, allow_nan=False)


def test_regression_metrics_and_price():
    np.testing.assert_allclose(price([100, 200], [.1, -.2]), [110, 160])
    m = regress([.1, -.1], [0, -.1], [100, 200])
    assert m["price_mae"] == pytest.approx(5)
    assert m["return_mae_pp"] == pytest.approx(5)
    assert m["return_rmse"] == pytest.approx(np.sqrt(.005))
    assert m["return_r2"] == pytest.approx(.5)
    assert m["relative_mae_improvement"] == pytest.approx(.5)
    assert m["directional_accuracy"] == .5
    assert regress([0., 0.], [0., 0.], [100, 100])["relative_mae_improvement"] is None


def test_minima_and_classes():
    d = dict(train=block(250), validation=block(50), test=block(50))
    assert eligible(d)
    assert not eligible(dict(d, train=block(249)))
    assert not eligible(dict(d, test=block(50).assign(target_return=0)))


def test_forecast_contract():
    base = dict(symbol=SHORT, status="insufficient_data", instrument_id="123", model_version=VERSION,
                dataset_fingerprint=FINGERPRINTS[SHORT], last_completed_session="2026-12-14",
                source_timestamp_utc="2026-12-15T00:00:00Z", message="Short history")
    validate(base)
    with pytest.raises(ValueError):
        validate(dict(base, expected_price_irr=100))
    ok = dict(base, symbol="شپنا", status="ok", dataset_fingerprint=FINGERPRINTS["شپنا"],
              classification_model="logistic", regression_model="ridge", current_close_irr=100,
              probability_up=.6, probability_non_up=.4, expected_return=-.01, expected_price_irr=99,
              direction_disagreement=True,
              historical={t: {"validation": {"n": 50}, "test": {"n": 50}} for t in (C, R)})
    validate(ok)
    for change in (dict(probability_non_up=.6), dict(expected_price_irr=100),
                   dict(direction_disagreement=False), dict(probability_up=np.nan)):
        with pytest.raises(ValueError):
            validate(dict(ok, **change))


def test_diagnostic_flags_and_subsets():
    d = block(4)
    d["date"] = pd.to_datetime(["2024-01-01", "2024-01-08", "2024-01-16", "2024-01-17"])
    d["target_date"] = pd.to_datetime(["2024-01-08", "2024-01-16", "2024-01-17", "2024-01-18"])
    clean = pd.DataFrame(dict(date=d.target_date, reference=[90, 100, 100, 100]))
    a = diagnostics(d, clean, ["2024-01-08", "2024-01-13"])
    assert a.long_gap.tolist() == [False, True, False, False]
    assert a.adjustment_on_target.tolist() == [True, False, False, False]
    assert a.adjustment_in_gap.tolist() == [True, True, False, False]
    m = sensitivity(d, a, {R: {"zero": np.zeros(4)}})["subsets"]
    assert [z["n"] for z in m.values()] == [4, 3, 3]
    assert m["no_reference_break"][R]["zero"]["return_mae"] == pytest.approx(.01)
    assert m["gap_le_7"][R]["zero"]["return_mae"] == pytest.approx(.05/3)
