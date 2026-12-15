import pandas as pd
import pytest
from src.preprocessing import clean


def sample():
    return pd.DataFrame(dict(date=["2024-01-03", "2024-01-01", "2024-01-02"],
                             symbol="نماد", instrument_id="123", open="10", low=9,
                             high=12, last=11, close=[11, 10, 10], volume=[1, 2, 0],
                             transactions=[1, 2, 0], value=[11, 20, 0], reference=10))


def test_sort_deduplicate_and_no_padding():
    d = sample()
    raw = pd.concat([d, d.iloc[[0]]])
    a, log = clean(raw)
    assert a.date.dt.day.tolist() == [1, 3]
    assert [r["removed"] for r in log["operations"]] == [0, 0, 1, 1, 0]
    assert len(raw) == 4 and a.open.iloc[0] == 10


def test_conflict():
    d = sample()
    with pytest.raises(ValueError, match="Conflicting"):
        clean(pd.concat([d, d.iloc[[0]].assign(close=12)]))


@pytest.mark.parametrize("col,value", [("low", 13), ("high", 9), ("last", 14),
                                       ("close", 0), ("open", "8"), ("close", 99)])
def test_bad_prices(col, value):
    with pytest.raises(ValueError, match="invalid traded prices"):
        clean(sample().assign(**{col: value}))


def test_official_outside_traded_range():
    a, audit = clean(sample().assign(low=10, reference=7, close=9))
    assert len(audit["outside_range"]) == 2 and a.close.eq(9).all()
