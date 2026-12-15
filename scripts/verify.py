"""Offline end-to-end assertions on local research artifacts."""
import json
import sys

import numpy as np
import pandas as pd
from PIL import Image

from src.data_loader import METRICS, SYMBOLS, replay, sha, normalize_symbol
from src.features import predictors
from src.plots import FIGURES
from src.preprocessing import PROCESSED, clean

CHARTS = ("price", "volume", "returns", "missing", "statistics", "volatility",
          "correlation", "distributions", "classes", "partitions")


def verify(symbol):
    symbol = normalize_symbol(symbol)
    raw, meta = replay(symbol)
    d, _ = clean(raw)
    folder = METRICS / symbol
    eda = json.loads((folder / "eda.json").read_bytes())
    stats = json.loads((folder / "features.json").read_bytes())
    assert eda["extract_sha256"] == meta["extract_sha256"]
    assert stats["clean_sha256"] == eda["clean_sha256"]
    assert d.date.min() > d.date.max() - pd.DateOffset(years=3)
    tables = {}
    for key, digest in {"clean": stats["clean_sha256"], **stats["sha256"]}.items():
        file = PROCESSED / symbol / (key + ".csv")
        assert sha(file.read_bytes()) == digest, file
        tables[key] = pd.read_csv(file, dtype={"instrument_id": str}, parse_dates=["date"])
    pd.testing.assert_frame_equal(tables["clean"], d, check_dtype=False)
    h = tables["history"]
    cols = stats["features"]
    pd.testing.assert_frame_equal(h[cols], predictors(d))
    pd.testing.assert_series_equal(pd.to_datetime(h.target_date), d.date.shift(-1), check_names=False)
    np.testing.assert_allclose(h.target_price, d.close.shift(-1))
    np.testing.assert_allclose(h.target_return, d.close.shift(-1) / d.close - 1)
    np.testing.assert_allclose(h.target_direction, np.sign(d.close.shift(-1) - d.close))
    latest = tables["inference"]
    assert len(latest) == 1 and latest.date.iat[0] == d.date.iat[-1]
    assert not latest.isna().any().any() and not any(k.startswith("target") for k in latest)
    pd.testing.assert_frame_equal(latest[cols], h.tail(1)[cols].reset_index(drop=True))
    boundary = latest.date.iat[0] + pd.Timedelta(days=1)
    for name in ("test", "validation", "train"):
        p = tables[name]
        assert p.date.is_monotonic_increasing and p.date.is_unique
        assert p.notna().all().all() and len(p) == stats["partitions"][name]["samples"]
        assert pd.to_datetime(p.target_date).max() < boundary
        pd.testing.assert_frame_equal(p, h[h.date.isin(p.date)].reset_index(drop=True), check_dtype=False)
        boundary = p.date.min()
        prefix = d[d.date <= p.date.max()]
        pd.testing.assert_frame_equal(predictors(prefix), h.loc[prefix.index, cols])
    for key in CHARTS:
        with Image.open(FIGURES / symbol / f"{key}.png") as im:
            assert all(round(dpi) == 300 for dpi in im.info["dpi"])
            im.verify()
    print(symbol, "OK", len(d), "trades,", stats["usable"], "usable, 10 figures")


if __name__ == "__main__":
    for ticker in sys.argv[1:] or SYMBOLS:
        verify(ticker)
