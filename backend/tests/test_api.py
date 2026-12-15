"""Read-only API integration tests. Private-data tests run on the presentation machine."""
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend import services as store
from backend.main import app

client = TestClient(app)
private = pytest.mark.skipif(not (store.ROOT/"data/processed").exists(),
                             reason="Requires the private frozen presentation snapshot")


def get(path):
    response = client.get("/api/" + path)
    assert response.status_code == 200
    data = response.json()
    assert str(store.ROOT) not in json.dumps(data, allow_nan=False)
    return data


@private
def test_health_and_project():
    assert get("health") == {"status": "ok", "artifacts": "verified"}
    d = get("project")
    assert [d[k] for k in ("acquired", "evaluated", "predictors", "experiments", "figures")] == [4,3,18,201,76]
    assert d["snapshot"] == "2026-12-14"


def test_list_and_normalization():
    items = get("stocks")
    assert [r["symbol"] for r in items] == list(store.NAMES)
    assert all(isinstance(r["instrument_id"], str) for r in items)
    assert get("stocks/ فـملي‌ ")["symbol"] == "فملی"


@pytest.mark.parametrize("s", store.NAMES)
@private
def test_frozen_sources(s):
    url = f"stocks/{s}/"
    d = get(url+"history")
    spec = get(url.rstrip("/"))
    assert d[-1]["date"] == spec["end"] and len(d) == spec["sessions"]
    assert get(url+"history?limit=1") == d[-1:]
    assert all(row["low"] <= row["last"] <= row["high"] for row in d)
    if s != store.SHORT:
        assert any(not row["low"] <= row["close"] <= row["high"] for row in d)
    indicators = get(url+"features")
    assert indicators[0]["rsi_14"] is None
    assert list(indicators[-1]) == ["date", *store.FEATURES]
    f = get(url+"forecast")
    original = json.loads((store.ROOT/"results/metrics"/s/"forecast.json").read_bytes())
    assert all(original[k] == v for k,v in f.items() if k != "minimum")
    assert f["status"] == spec["status"]
    assert f["instrument_id"] == spec["instrument_id"] == d[-1]["instrument_id"]
    assert f["dataset_fingerprint"] == store.FINGERPRINTS[s]
    if s == store.SHORT:
        assert f["status"] == "insufficient_data" and "expected_return" not in f
        assert f["counts"] == [13,4,5] and f["minimum"] == [250,50,50]
        for kind in ("predictions","experiments","evaluation","sensitivity"):
            assert client.get("/api/"+url+kind).status_code == 409
        return
    assert f["current_close_irr"] == d[-1]["close"]
    ev = get(url+"evaluation")
    for task in ("classification","regression"):
        name = f[task+"_model"]
        assert name == ev["selection"][task]["champion"] == ev[task]["champion"]
        assert f["historical"][task]["test"] == ev[task]["test"][name]
        assert len(get(url+"predictions?task="+task)) == spec["partitions"]["test"]["samples"]
    assert len(get(url+"experiments")["attempts"]) == 67
    assert get(url+"sensitivity")["subsets"]["all"]["n"] == spec["partitions"]["test"]["samples"]


@pytest.mark.parametrize("suffix", ["ناشناس", "AAPL", "%2e%2e%2f.git", "شپنا/figures/unknown",
                                    "شپنا/figures/..%5c..%5c.env", "شپنا/figures/%2e%2e%2fREADME.md"])
def test_allowlists(suffix):
    assert client.get("/api/stocks/"+suffix).status_code == 404


def test_bad_parameters_and_figures():
    assert client.get("/api/stocks/شپنا/history?limit=0").status_code == 422
    assert client.get("/api/stocks/شپنا/predictions?task=price").status_code == 422
    assert client.get("/api/stocks/شپنا/figures/price").content.startswith(b"\x89PNG")


@pytest.mark.parametrize("bad,code", [(None,"missing_artifact"),(b"{}", "invalid_artifact")])
def test_artifact_errors(monkeypatch, bad, code):
    original = Path.read_bytes

    def fake(path):
        if path.name == "forecast.json":
            if bad is None:
                raise FileNotFoundError("sensitive path")
            return bad
        return original(path)

    monkeypatch.setattr(Path, "read_bytes", fake)
    r = client.get("/api/stocks/شپنا/forecast")
    assert r.status_code == 503 and r.json() == {"error": code}


def test_host_restriction():
    assert client.get("/api/stocks", headers={"Host": "invalid.example"}).status_code == 400
