"""Archive source bytes, resolve exact instruments and replay a bounded extract."""
import argparse
import hashlib
import io
import json
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
METRICS = ROOT / "results/metrics"
SYMBOLS = ("فنقره", "فولاد", "فملی", "شپنا")
BASE = "https://cdn.tsetmc.com/api/"
FIELDS = {
    "dEven": "date", "insCode": "instrument_id", "priceFirst": "open",
    "priceMax": "high", "priceMin": "low", "pDrCotVal": "last",
    "pClosing": "close", "qTotTran5J": "volume", "qTotCap": "value",
    "zTotTran": "transactions", "priceYesterday": "reference",
}
REQUIRED = ["date", "instrument_id", "symbol", "open", "high", "low", "last", "close", "volume"]


def normalize_symbol(value):
    text = unicodedata.normalize("NFKC", value).translate(str.maketrans("يىك", "ییک"))
    text = re.sub(r"[\s\u200b-\u200f\ufeffـ\u064b-\u065f]", "", text)
    if not re.fullmatch(r"[\u0621-\u063a\u0641-\u064aپچژگکی]+", text):
        raise ValueError(f"Expected a Persian share symbol: {value!r}")
    return text


def completed_cutoff(now):
    """Conservative Tehran publication guard for ordinary daily equities."""
    local = now.astimezone(ZoneInfo("Asia/Tehran"))
    return pd.Timestamp(local.date()) - pd.Timedelta(days=int(local.hour < 18))


def three_year_window(frame, cutoff):
    dates = pd.to_datetime(frame.date.astype(str).str.strip(), format="ISO8601")
    if dates.isna().any():
        raise ValueError("Missing date")
    traded = pd.to_numeric(frame.volume, errors="coerce").gt(0)
    if "transactions" in frame:
        traded &= frame.transactions.isna() | pd.to_numeric(frame.transactions, errors="coerce").gt(0)
    end = dates[traded & dates.le(pd.Timestamp(cutoff))].max()
    if pd.isna(end):
        raise ValueError("No completed trades")
    keep = dates.gt(end - pd.DateOffset(years=3)) & dates.le(end)
    return frame.assign(date=dates).loc[keep].reset_index(drop=True)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                    encoding="utf-8", newline="\n")


def decode(data, symbol, csv=False):
    if csv:
        frame = pd.read_csv(io.BytesIO(data), dtype={"instrument_id": str})
        if "symbol" not in frame or not frame.symbol.map(normalize_symbol).eq(symbol).all():
            raise ValueError("Wrong CSV symbol")
    else:
        # The API also sends a boolean named 'last'. Only pDrCotVal is a price.
        frame = pd.DataFrame(json.loads(data)["closingPriceDaily"])
        frame = frame.loc[:, frame.columns.intersection(FIELDS)].rename(columns=FIELDS)
        frame["symbol"] = symbol
    missing = set(REQUIRED) - set(frame)
    if missing:
        raise ValueError(f"Missing required fields: {sorted(missing)}")
    frame["symbol"] = symbol
    return frame.reindex(columns=["symbol", *FIELDS.values()])


def acquire(symbol, csv_path=None, source=None):
    symbol = normalize_symbol(symbol)
    now = datetime.now(timezone.utc)
    cutoff = completed_cutoff(now)
    folder = RAW / symbol / now.strftime("%Y%m%dT%H%M%S%fZ")
    folder.mkdir(parents=True, exist_ok=False)
    files = {}

    def archive(name, data, url):
        with (folder / name).open("xb") as file:
            file.write(data)
        files[name] = dict(source=url, sha256=sha(data), bytes=len(data),
                           retrieved_utc=datetime.now(timezone.utc).isoformat())

    if csv_path:
        if not source:
            raise ValueError("Supply a public source description with --source")
        data = Path(csv_path).read_bytes()
        archive("daily.csv", data, source)
        frame = decode(data, symbol, csv=True)
        code = str(frame.instrument_id.iloc[0])
        identity = {"verification": "CSV, eligibility requires independent review"}
    else:
        with requests.Session() as session:
            retry = Retry(total=2, backoff_factor=0.6, status_forcelist=[429, 502, 503, 504])
            session.mount("https://", HTTPAdapter(max_retries=retry))

            def fetch(name, endpoint):
                response = session.get(BASE + endpoint, timeout=(6, 25))
                response.raise_for_status()
                archive(name, response.content, BASE + endpoint)
                return response.content

            results = json.loads(fetch("search.json", "Instrument/GetInstrumentSearch/" + symbol))
            matches = [r for r in results["instrumentSearch"] if r["flow"] in (1, 2)
                       and r["lastDate"] == 1 and
                       normalize_for_match(r["lVal18AFC"]) == symbol]
            if len(matches) != 1:
                raise ValueError(f"Expected one current exact match, got {len(matches)}")
            code = str(matches[0]["insCode"])
            info = json.loads(fetch("identity.json", "Instrument/GetInstrumentInfo/" + code))["instrumentInfo"]
            if (str(info["insCode"]) != code or normalize_symbol(info["lVal18AFC"]) != symbol
                    or (info["flow"], str(info["yVal"])) not in {(1, "300"), (2, "303")}
                    or not re.fullmatch(r"IRO[13][A-Z0-9]{4}0001", info["instrumentID"])):
                raise ValueError("Unverified ordinary equity or unsupported market")
            identity = {k: info[k] for k in ("instrumentID", "cIsin", "lVal30", "flow",
                                             "flowTitle", "cgrValCotTitle", "yVal")}
            frame = decode(fetch("daily.json", f"ClosingPrice/GetClosingPriceDailyList/{code}/0"), symbol)
            try:
                events = json.loads(fetch("adjustments.json", "ClosingPrice/GetPriceAdjustList/" + code))
                identity["adjustment_records_all_dates"] = len(events["priceAdjust"])
            except (requests.RequestException, ValueError, KeyError) as exc:
                identity["adjustment_error"] = type(exc).__name__

    if not code.isdigit() or not frame.instrument_id.astype(str).eq(code).all():
        raise ValueError("Invalid or mixed instrument identifiers")
    raw = three_year_window(frame, cutoff)
    manifest = dict(symbol=symbol, instrument_id=code, identity=identity,
                    provider="CSV" if csv_path else "TSETMC", files=files,
                    snapshot=folder.name, cutoff_tehran=str(cutoff.date()),
                    source_rows=len(frame), raw_rows=len(raw), start=str(raw.date.min().date()),
                    end=str(raw.date.max().date()), missing_fields=raw.columns[raw.isna().all()].tolist(),
                    adjustment="none; raw pClosing in IRR; pDrCotVal is last trade",
                    extract_sha256=sha(raw.to_csv(index=False, lineterminator="\n").encode()))
    write_json(folder / "manifest.json", manifest)
    write_json(METRICS / symbol / "manifest.json", manifest)
    return raw, manifest


def normalize_for_match(value):
    try:
        return normalize_symbol(value)
    except ValueError:  # decorated rights and option tickers
        return None


def replay(symbol):
    symbol = normalize_symbol(symbol)
    meta = json.loads((METRICS / symbol / "manifest.json").read_text(encoding="utf-8"))
    folder = RAW / symbol / meta["snapshot"]
    for name, item in meta["files"].items():
        if sha((folder / name).read_bytes()) != item["sha256"]:
            raise ValueError(f"Checksum mismatch: {name}")
    csv = meta["provider"] == "CSV"
    data = (folder / ("daily.csv" if csv else "daily.json")).read_bytes()
    raw = three_year_window(decode(data, symbol, csv), meta["cutoff_tehran"])
    if sha(raw.to_csv(index=False, lineterminator="\n").encode()) != meta["extract_sha256"]:
        raise ValueError("Extract checksum mismatch")
    return raw, meta


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("symbols", nargs="*", default=SYMBOLS)
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--source")
    args = parser.parse_args()
    if args.csv and len(args.symbols) != 1:
        parser.error("Import one symbol per CSV")
    for ticker in args.symbols:
        _, m = acquire(ticker, args.csv, args.source)
        replay(ticker)
        print(ticker, m["instrument_id"], m["start"], m["end"], m["raw_rows"], "verified")
