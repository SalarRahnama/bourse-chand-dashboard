import numpy as np
import pandas as pd
import pytest

from src.features import build, partition, predictors, targets, wilder


def fixture(n=125):
    c = 100. + np.arange(n)
    return pd.DataFrame(dict(date=pd.date_range("2023-01-01", periods=n, freq="2D"),
                             symbol="نماد", instrument_id="123", close=c, high=c+2, low=c-1,
                             last=c+1, open=c, volume=c*5))


def test_indicators():
    d = fixture()
    x = predictors(d)
    a = x.iloc[33]
    assert x.shape[1] == 18 and x.dropna().index[0] == 33
    assert a.ret_3 == pytest.approx(133 / 130 - 1)
    assert a.sma_gap_5 == pytest.approx(133 / 131 - 1)
    assert a.relative_volume == pytest.approx(133 / 122.5)
    assert a.atr_14 == pytest.approx(3 / 133)
    assert a.vol_20 == pytest.approx(np.std(1 / np.arange(113, 133), ddof=1))
    assert a.rsi_14 == 100
    assert a.body == pytest.approx(1 / 133)
    assert wilder(pd.Series([1., 2., 3., 6.]), 3).iloc[-1] == pytest.approx(10/3)
    assert predictors(d.assign(close=100.)).rsi_14.iloc[-1] == 50
    fast = slow = 100.
    for i in range(1, 34):
        fast += (100+i-fast) * 2/13
        slow += (100+i-slow) * 2/27
        if i >= 25:
            signal = fast-slow if i == 25 else signal*.8 + (fast-slow)*.2
    assert a.macd_signal == pytest.approx(signal / 133)


def test_targets_use_next_official_observation():
    d = fixture(4).assign(close=[10, 12, 12, 6])
    y = targets(d)
    assert y.target_direction.iloc[:-1].tolist() == [1, 0, -1]
    assert y.target_price.iloc[:-1].tolist() == [12, 12, 6]
    np.testing.assert_allclose(y.target_return.iloc[:-1], [.2, 0, -.5])
    assert y.target_date.iat[0] == d.date.iat[1]
    assert y.iloc[-1].isna().all()


def test_no_future_information():
    d = fixture()
    old = predictors(d)
    for n in (34, 45, 80, 120):
        pd.testing.assert_frame_equal(old.iloc[:n], predictors(d.iloc[:n]))
    changed = d.copy()
    changed.loc[80:, ["open", "high", "low", "close", "last", "volume"]] *= 3
    pd.testing.assert_frame_equal(old.iloc[:80], predictors(changed).iloc[:80])
    assert targets(d).target_price.iat[79] != targets(changed).target_price.iat[79]


def test_split_and_latest():
    d = fixture()
    history, latest, parts, stats = build(d)
    train, val, test = parts.values()
    assert [len(p) for p in parts.values()] == [53, 17, 19]
    assert train.target_date.max() < val.date.min()
    assert val.target_date.max() < test.date.min()
    assert test.target_date.max() == latest.date.item() == d.date.iat[-1]
    assert len(latest) == 1 and not latest.isna().any().any()
    assert not any(c.startswith("target") for c in latest)
    assert history.target_direction.isna().sum() == 1
    assert len(stats["purged"]) == 2 and stats["usable"] == 89
    assert all(p.notna().all().all() for p in parts.values())
    with pytest.raises(ValueError):
        partition(train.iloc[::-1])


def test_insufficient_or_unsorted():
    with pytest.raises(ValueError):
        build(fixture(30))
    with pytest.raises(ValueError):
        build(fixture().iloc[::-1])
