"""Trailing predictors and isolated next-observation targets. No fitting."""
import numpy as np
import pandas as pd

from .data_loader import METRICS, write_json
from .preprocessing import save_table


def wilder(series, period=14):
    """Seed with a simple mean, then update with alpha 1/period."""
    valid = series.dropna()
    if len(valid) < period:
        return pd.Series(np.nan, index=series.index)
    seeded = valid.iloc[period - 1:].copy().astype(float)
    seeded.iloc[0] = valid.iloc[:period].mean()
    return seeded.ewm(alpha=1 / period, adjust=False).mean().reindex(series.index)


def predictors(d):
    if (not d.date.is_monotonic_increasing or not d.date.is_unique or
            d.symbol.nunique() != 1 or d.instrument_id.nunique() != 1):
        raise ValueError("Expected one chronologically sorted instrument, one row per session")
    c, v = d.close, d.volume
    x = pd.DataFrame(index=d.index)
    for k in (1, 3, 5, 10):
        x[f"ret_{k}"] = c.pct_change(k, fill_method=None)
    for k in (5, 10, 20):
        x[f"sma_gap_{k}"] = c / c.rolling(k).mean() - 1
    delta = c.diff()
    gains = wilder(delta.clip(lower=0))
    losses = wilder((-delta).clip(lower=0))
    total = gains + losses
    x["rsi_14"] = (100 * gains / total).mask(total.eq(0), 50)
    fast = c.ewm(span=12, adjust=False, min_periods=12).mean()
    slow = c.ewm(span=26, adjust=False, min_periods=26).mean()
    macd = fast - slow
    x["macd"] = macd / c
    x["macd_signal"] = macd.ewm(span=9, adjust=False, min_periods=9).mean() / c
    x["vol_20"] = x.ret_1.rolling(20).std()
    tr = pd.concat([d.high - d.low, (d.high - c.shift()).abs(),
                    (d.low - c.shift()).abs()], axis=1).max(axis=1)
    x["atr_14"] = wilder(tr) / c
    x["log_volume_change"] = np.log(v).diff()
    x["relative_volume"] = v / v.shift().rolling(20).mean()
    x["range"] = (d.high - d.low) / d.open
    x["body"] = (d["last"] - d.open) / d.open
    x["open_gap"] = d.open / c.shift() - 1
    x["last_gap"] = d["last"] / c - 1
    return x


def targets(d):
    price = d.close.shift(-1)
    ret = price / d.close - 1
    return pd.DataFrame(dict(target_date=d.date.shift(-1), target_return=ret, target_price=price,
                             target_direction=np.sign(ret).astype("Int8")))


def partition(labeled):
    if (not labeled.date.is_monotonic_increasing or not labeled.date.is_unique
            or not labeled.target_date.gt(labeled.date).all()):
        raise ValueError("Expected ordered observations with strictly future target dates")
    i, j = int(len(labeled) * .6), int(len(labeled) * .8)
    if i == 0 or i == j:
        raise ValueError("Insufficient history for chronological partitions")
    train, val, test = labeled.iloc[:i], labeled.iloc[i:j], labeled.iloc[j:]
    parts = dict(train=train[train.target_date < val.date.iloc[0]],
                 validation=val[val.target_date < test.date.iloc[0]], test=test)
    if any(p.empty for p in parts.values()):
        raise ValueError("Insufficient history after purging")
    return parts


def build(d):
    x = predictors(d)
    ids = d[["symbol", "instrument_id", "date", "close"]]
    history = pd.concat([ids, x, targets(d)], axis=1)
    # Construct targets before dropping warm-up rows, preserving observed adjacency.
    ready = np.isfinite(x).all(axis=1)
    if not ready.iat[-1]:
        raise ValueError("Latest row lacks sufficient history or finite predictors")
    inference = pd.concat([ids, x], axis=1).tail(1)
    labeled = history.loc[ready & history.target_price.notna()]
    parts = partition(labeled)
    used = pd.concat(parts.values())
    purged = labeled.loc[~labeled.index.isin(used.index)]
    stats = dict(features=x.columns.tolist(), observations=len(d), warmup=int((~ready).sum()),
                 labeled=len(labeled), usable=len(used), inference=str(inference.date.iat[0].date()),
                 purged=purged.date.dt.strftime("%Y-%m-%d").tolist(), partitions={})
    for key, p in parts.items():
        stats["partitions"][key] = dict(
            samples=len(p), start=str(p.date.min().date()), end=str(p.date.max().date()),
            last_target=str(p.target_date.max().date()),
            classes={str(k): int(p.target_direction.eq(k).sum()) for k in [-1, 0, 1]})
    return history, inference, parts, stats


def export(d, audit):
    symbol = d.symbol.iat[0]
    history, inference, parts, stats = build(d)
    stats["clean_sha256"] = audit["clean_sha256"]
    tables = {"history": history, "inference": inference, **parts}
    stats["sha256"] = {name: save_table(symbol, name, table) for name, table in tables.items()}
    write_json(METRICS / symbol / "features.json", stats)
    return parts, stats
