"""Small deterministic family searches. Selection accepts training and validation only."""
from dataclasses import dataclass
from time import perf_counter

import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.model_selection import ParameterGrid, ParameterSampler
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier, XGBRegressor

from .evaluation import binary, score

SEED = 42
C, R = "classification", "regression"
FEATURES = ("ret_1", "ret_3", "ret_5", "ret_10", "sma_gap_5", "sma_gap_10", "sma_gap_20",
            "rsi_14", "macd", "macd_signal", "vol_20", "atr_14", "log_volume_change",
            "relative_volume", "range", "body", "open_gap", "last_gap")
ORDER = {C: ["majority", "direction", "frequency", "logistic", "forest", "xgb"],
         R: ["zero", "mean", "previous", "ridge", "forest", "xgb"]}


def inputs(frame):
    if not frame.columns.is_unique or not set(FEATURES).issubset(frame):
        raise ValueError("Missing or duplicate predictor")
    x = frame.loc[:, list(FEATURES)]
    if not np.isfinite(x.to_numpy()).all():
        raise ValueError("Incomplete features")
    return x


@dataclass
class Baseline:
    name: str
    average: float = 0.

    def fit(self, x, y):
        self.average = float(np.mean(y))
        return self

    def predict(self, x):
        if self.name == "direction":
            return binary(x.ret_1)
        if self.name == "previous":
            return x.ret_1.to_numpy()
        constant = {"majority": float(self.average >= .5), "frequency": self.average,
                    "mean": self.average, "zero": 0.}
        return np.full(len(x), constant[self.name])


def configurations(name):
    if name == "logistic":
        return list(ParameterGrid(dict(C=[.01, .1, 1, 10], class_weight=[None, "balanced"])))
    if name == "ridge":
        return list(ParameterGrid(dict(alpha=[.01, .1, 1, 10, 100])))
    if name == "forest":
        space = dict(n_estimators=[100, 200], max_depth=[3, 5, 8],
                     min_samples_leaf=[3, 5, 10], max_features=["sqrt", 1.])
    elif name == "xgb":
        space = dict(n_estimators=[50, 100, 200], max_depth=[2, 3, 4], learning_rate=[.03, .05, .1],
                     subsample=[.8, 1.], colsample_bytree=[.8, 1.])
    else:
        return [{}]
    return list(ParameterSampler(space, n_iter=12, random_state=SEED))


def estimator(task, name, params):
    if name not in ORDER[task]:
        raise ValueError("Unknown model")
    if name in ORDER[task][:3]:
        return Baseline(name)
    if name in ("logistic", "ridge"):
        model = (LogisticRegression(max_iter=2000, random_state=SEED, **params)
                 if task == C else Ridge(**params))
        return make_pipeline(StandardScaler(), model)
    if name == "forest":
        cls = RandomForestClassifier if task == C else RandomForestRegressor
        return cls(random_state=SEED, n_jobs=1, **params)
    cls = XGBClassifier if task == C else XGBRegressor
    return cls(random_state=SEED, n_jobs=1, device="cpu", tree_method="hist",
               reg_lambda=2., min_child_weight=3, **params)


def fit(task, name, params, frame):
    x = inputs(frame)
    y = binary(frame.target_return) if task == C else frame.target_return.to_numpy()
    model = estimator(task, name, params)
    start = perf_counter()
    model.fit(x, y)
    return model, perf_counter() - start


def predict(task, model, x):
    if tuple(x.columns) != FEATURES:
        raise ValueError("Unexpected predictor columns or order")
    if task == C and not isinstance(model, Baseline):
        return model.predict_proba(x)[:, 1].astype(float)
    return model.predict(x).astype(float)


def rank(task, name, metrics, attempt=0):
    primary = ((-metrics["macro_f1"], metrics["brier"]) if task == C else
               (metrics["return_mae"], metrics["return_rmse"]))
    return (*primary, ORDER[task].index(name), attempt)


def search(task, train, validation, log):
    if train.target_date.max() >= validation.date.min():
        raise ValueError("Overlapping train/validation labels")
    x = inputs(validation)
    selected, timings = {}, {}
    for name in ORDER[task]:
        started = perf_counter()
        candidates = []
        for index, params in enumerate(configurations(name)):
            row = dict(task=task, family=name, params=params, draw=index, seed=SEED)
            log.append(row)
            start = perf_counter()
            try:
                model, row["fit_seconds"] = fit(task, name, params, train)
                tick = perf_counter()
                pred = predict(task, model, x)
                row["predict_seconds"] = perf_counter() - tick
                metrics = score(task, validation, pred)
                row.update(validation=metrics, failure=None)
                candidates.append((rank(task, name, metrics, index), index, params, metrics))
            except Exception as exc:
                row.setdefault("fit_seconds", perf_counter() - start)
                row.update(failure=f"{type(exc).__name__}: {exc}", validation=None)
        if not candidates:
            raise RuntimeError(f"No valid configurations for {task}/{name}")
        _, draw, params, metrics = min(candidates)
        selected[name] = dict(draw=draw, params=params, validation=metrics)
        timings[name] = perf_counter() - started
    ordered = sorted(selected, key=lambda n: rank(task, n, selected[n]["validation"]))
    return dict(families=selected, champion=ordered[0],
                diagnostic_model=next(n for n in ordered if n in ORDER[task][3:])), timings
