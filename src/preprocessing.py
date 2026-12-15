"""Single-instrument validation, descriptive diagnostics and audit trail."""
import json

import numpy as np
import pandas as pd

from .data_loader import ROOT, RAW, METRICS, replay, sha, write_json

PROCESSED = ROOT / "data/processed"
PRICE = ["open", "high", "low", "last", "close"]


def invalid_ohlc(d):
    # The official price is a distinct calculation. Allow a move toward reference.
    lo, hi = d.low, d.high
    close_ok = d.close.between(lo, hi)
    if "reference" in d:
        close_ok |= (d.reference.gt(0) &
                     d.close.between(np.minimum(lo, d.reference), np.maximum(hi, d.reference)))
    return (~np.isfinite(d[PRICE]).all(axis=1) | d[PRICE].le(0).any(axis=1)
            | ~d.open.between(lo, hi) | ~d["last"].between(lo, hi) | ~close_ok)


def dates(d, mask):
    return d.loc[mask, "date"].dt.strftime("%Y-%m-%d").tolist()


def clean(raw):
    d = raw.copy()
    audit = dict(dimensions=list(d.shape), dtypes=d.dtypes.astype(str).to_dict(),
                 missing=d.isna().sum().to_dict(), operations=[])
    before = len(d)

    def record(operation):
        nonlocal before
        audit["operations"].append(dict(step=operation, before=before, after=len(d),
                                        removed=before - len(d)))
        before = len(d)

    d.date = pd.to_datetime(d.date.astype(str), format="ISO8601").dt.normalize()
    if d.date.isna().any() or any(d[k].isna().any() or d[k].nunique() != 1
                                for k in ("symbol", "instrument_id")):
        raise ValueError("Require one instrument and complete dates")
    for col in PRICE + ["volume", "value", "transactions", "reference"]:
        d[col] = pd.to_numeric(d[col], errors="raise")
    record("normalize Gregorian dates and numbers")
    d = d.sort_values("date", kind="stable")
    record("chronological sort")
    audit["duplicate_dates"] = dates(d, d.duplicated("date"))
    d = d.drop_duplicates()
    record("remove exact duplicates")
    if d.date.duplicated().any():
        raise ValueError("Conflicting records for a trading date")
    if (not np.isfinite(d.volume).all() or d.volume.lt(0).any()
            or d[["value", "transactions"]].lt(0).any().any()
            or (d.transactions.notna() & d.transactions.eq(0).ne(d.volume.eq(0))).any()):
        raise ValueError("Missing or inconsistent trading activity")
    audit["nonpositive_price_rows_before_filter"] = int(d[PRICE].le(0).any(axis=1).sum())
    d = d.loc[d.volume.gt(0)].reset_index(drop=True)
    record("exclude sessions without trades")
    if d.empty:
        raise ValueError("No observations")
    invalid = invalid_ohlc(d)
    if invalid.any():
        raise ValueError(f"Investigate invalid traded prices on {dates(d, invalid)}")
    record("validate traded OHLC and official price")
    audit["outside_range"] = dates(d, ~d.close.between(d.low, d.high))
    audit["start"], audit["end"] = [str(x.date()) for x in (d.date.min(), d.date.max())]
    audit["clean_rows"] = len(d)
    audit["clean_dtypes"] = d.dtypes.astype(str).to_dict()
    audit["clean_missing"] = d.isna().sum().to_dict()
    ret = d.close.pct_change(fill_method=None)
    gaps = d.date.diff().dt.days
    resets = d.reference.notna() & d.close.shift().notna() & d.reference.ne(d.close.shift())
    audit.update(reference_breaks=dates(d, resets), large_moves=dates(d, ret.abs().ge(.08)),
                 max_gap_days=int(gaps.max()) if len(d) > 1 else None,
                 gaps_over_week=dict(zip(dates(d, gaps.gt(7)), gaps[gaps.gt(7)].astype(int).tolist())),
                 gap_counts=gaps.dropna().astype(int).value_counts().sort_index().to_dict())
    stats = pd.DataFrame(dict(close=d.close, volume=d.volume, simple_return=ret))
    audit["statistics"] = json.loads(stats.describe(percentiles=[.01, .25, .5, .75, .99]).to_json())
    return d, audit


def save_table(symbol, name, table):
    path = PROCESSED / symbol / (name + ".csv")
    path.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(path, index=False, lineterminator="\n", encoding="utf-8")
    return sha(path.read_bytes())


def prepare(symbol):
    raw, meta = replay(symbol)
    symbol = meta["symbol"]
    d, audit = clean(raw)
    d.attrs["provider"] = meta["provider"]
    if "adjustment_records_all_dates" in meta["identity"]:
        path = RAW / symbol / meta["snapshot"] / "adjustments.json"
        events = json.loads(path.read_bytes())["priceAdjust"]
        audit["adjustment_dates"] = sorted(
            str(date.date()) for item in events
            if d.date.min() <= (date := pd.Timestamp(str(item["dEven"]))) <= d.date.max()
        )
    audit.update(extract_sha256=meta["extract_sha256"], clean_sha256=save_table(symbol, "clean", d))
    write_json(METRICS / symbol / "eda.json", audit)
    return d, audit
