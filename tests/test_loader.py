from datetime import datetime, timezone
import json

import pandas as pd
import pytest

from src import data_loader as loader


def test_persian():
    assert loader.normalize_symbol(" فـملي\u200c ") == "فملی"
    assert loader.normalize_symbol("كوير") == "کویر"
    with pytest.raises(ValueError):
        loader.normalize_symbol("../فولاد")


def test_calendar_window_excludes_today_and_lower_boundary():
    cutoff = loader.completed_cutoff(datetime(2026, 12, 15, 8, tzinfo=timezone.utc))
    d = pd.DataFrame(dict(date=[20231214, 20231215, 20261214, 20261215], volume=[1]*4))
    a = loader.three_year_window(d, cutoff)
    assert a.date.dt.strftime("%Y%m%d").tolist() == ["20231215", "20261214"]


def test_leap_year_and_no_trade():
    d = pd.DataFrame(dict(date=["2021-02-28", "2021-03-01", "2024-02-29", "2024-03-01"],
                          volume=[1, 1, 1, 0]))
    assert len(loader.three_year_window(d, "2024-03-01")) == 2


def test_price_mapping():
    row = dict(insCode="1", dEven=20240101, priceFirst=3, priceMax=5, priceMin=2,
               last=False, pDrCotVal=5, pClosing=4, qTotTran5J=20)
    a = loader.decode(json.dumps(dict(closingPriceDaily=[row])), "نماد")
    assert a["last"].item() == 5 and a.close.item() == 4


def test_csv_archive_and_integrity(tmp_path, monkeypatch):
    monkeypatch.setattr(loader, "RAW", tmp_path / "raw")
    monkeypatch.setattr(loader, "METRICS", tmp_path / "metrics")
    file = tmp_path / "test.csv"
    file.write_text("symbol,instrument_id,date,open,high,low,close,last,volume\n"
                    "نماد,11,2024-01-02,4,5,3,4,5,12\n", encoding="utf-8")
    _, meta = loader.acquire("نماد", file, "unit test")
    original = loader.RAW / "نماد" / meta["snapshot"] / "daily.csv"
    assert original.read_bytes() == file.read_bytes()
    assert loader.replay("نماد")[0].close.item() == 4
    original.write_bytes(b"corrupted")
    with pytest.raises(ValueError, match="Checksum"):
        loader.replay("نماد")
