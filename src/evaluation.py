"""Scoring rules for CP04. Diagnostic flags are never part of X."""
import numpy as np
import pandas as pd
from sklearn import metrics as sk


def binary(returns):
    r = np.asarray(returns, dtype=float)
    if not np.isfinite(r).all():
        raise ValueError("Missing or infinite target")
    return (r > 0).astype(int)


def probabilities(p):
    p = np.asarray(p, dtype=float)
    if not np.isfinite(p).all() or np.any((p < 0) | (p > 1)):
        raise ValueError("Invalid up probability")
    return np.column_stack([1 - p, p])


def classify(y, p):
    y = np.asarray(y, int)
    p = probabilities(p)[:, 1]
    hard = (p >= .5).astype(int)
    matrix = sk.confusion_matrix(y, hard, labels=[0, 1])
    prec, rec, f1, support = sk.precision_recall_fscore_support(
        y, hard, labels=[0, 1], zero_division=0)
    both = bool(support.min())
    predicted_both = bool(matrix.sum(axis=0).min())
    classes = {}
    for i, label in enumerate(["non_up", "up"]):
        classes[label] = dict(n=int(support[i]), precision=float(prec[i]), recall=float(rec[i]),
                              f1=float(f1[i]), precision_defined=bool(matrix[:, i].sum()),
                              recall_defined=bool(support[i]))
    bins = []
    for k in range(5):
        mask = np.minimum((5*p).astype(int), 4) == k
        bins.append(dict(lower=k/5, upper=(k+1)/5, n=int(mask.sum()),
                         mean_p=float(p[mask].mean()) if mask.any() else None,
                         frequency=float(y[mask].mean()) if mask.any() else None))
    return dict(n=len(y), accuracy=float(np.mean(y == hard)),
                balanced_accuracy=float(rec.mean()) if both else None,
                macro_precision=float(prec.mean()), macro_recall=float(rec.mean()),
                macro_f1=float(f1.mean()), per_class=classes, confusion_matrix=matrix.tolist(),
                mcc=float(sk.matthews_corrcoef(y, hard)) if both and predicted_both else None,
                roc_auc=float(sk.roc_auc_score(y, p)) if both else None,
                brier=float(np.mean((p-y)**2)), log_loss=float(sk.log_loss(y, p, labels=[0, 1])),
                reliability=bins)


def price(current, predicted):
    return np.asarray(current) * (1 + np.asarray(predicted))


def regress(y, pred, current):
    y, pred = np.asarray(y, float), np.asarray(pred, float)
    if not np.isfinite(pred).all():
        raise ValueError("Non-finite return estimate")
    actual_price, estimate = price(current, y), price(current, pred)
    result = dict(n=len(y), directional_accuracy=float(np.mean(binary(pred) == binary(y))))
    for prefix, actual, fitted in [("return", y, pred), ("price", actual_price, estimate)]:
        result[prefix + "_mae"] = float(sk.mean_absolute_error(actual, fitted))
        result[prefix + "_rmse"] = float(sk.root_mean_squared_error(actual, fitted))
        result[prefix + "_r2"] = float(sk.r2_score(actual, fitted)) if np.ptp(actual) else None
    zero_mae = np.abs(y).mean()
    result.update(return_mae_pp=result["return_mae"] * 100, return_rmse_pp=result["return_rmse"] * 100,
                  price_mape_pct=float(100*sk.mean_absolute_percentage_error(actual_price, estimate))
                  if np.all(actual_price != 0) else None,
                  relative_mae_improvement=float(1 - result["return_mae"]/zero_mae) if zero_mae else None)
    return result


def score(task, frame, pred):
    if task == "classification":
        return classify(binary(frame.target_return), pred)
    return regress(frame.target_return, pred, frame.close)


def diagnostics(test, clean, adjustments):
    ref = clean.set_index("date").reference.reindex(test.target_date)
    if ref.isna().any():
        raise ValueError("Incomplete target references")
    events = pd.DatetimeIndex(adjustments)
    days = (test.target_date - test.date).dt.days
    return pd.DataFrame(dict(gap_days=days, long_gap=days.gt(7),
                             reference_break=ref.to_numpy() != test.close.to_numpy(),
                             adjustment_on_target=test.target_date.isin(events),
                             adjustment_in_gap=[bool(((events > t) & (events <= u)).any())
                                                for t, u in zip(test.date, test.target_date)]),
                        index=test.index)


def sensitivity(test, flags, predictions):
    result = {"flag_counts": flags.drop(columns="gap_days").sum().to_dict(),
              "max_gap_days": int(flags.gap_days.max()), "subsets": {}}
    for name, mask in {"all": flags.gap_days.gt(0), "no_reference_break": ~flags.reference_break,
                       "gap_le_7": ~flags.long_gap}.items():
        block = test[mask]
        item = {"n": len(block)}
        for task, outputs in predictions.items():
            item[task] = {key: score(task, block, np.asarray(pred)[mask]) if len(block) else None
                          for key, pred in outputs.items()}
        result["subsets"][name] = item
    return result
