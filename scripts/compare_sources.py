"""Optional live integration probe. Install the two wrappers in a separate venv."""
import sys
from unittest.mock import patch
import pandas as pd
import requests
from src.data_loader import SYMBOLS, replay


def compare(symbol, provider):
    raw, meta = replay(symbol)
    if provider == "pytse":
        import pytse_client
        data = pytse_client.download(symbols=symbol, adjust=False)[symbol]
        columns = ["date", "adjClose", "close"]
    else:
        import finpy_tse
        # This wrapper otherwise makes unbounded synchronous HTTP calls.
        original = requests.get

        def bounded(*args, **kwargs):
            kwargs.setdefault("timeout", (6, 15))
            return original(*args, **kwargs)

        with patch.object(requests, "get", bounded):
            data = getattr(finpy_tse, provider)(stock=symbol, ignore_date=True,
                                                adjust_price=True, double_date=True)
        if data is None:
            raise RuntimeError(f"No response from {provider} for {symbol}")
        columns = ["Date", "Final", "Close"]
    actual = data[columns].copy()
    actual.columns = ["date", "close", "last"]
    actual.date = pd.to_datetime(actual.date)
    expected = raw.loc[raw.volume.gt(0), actual.columns].sort_values("date")
    actual = actual[actual.date.between(expected.date.min(), expected.date.max())]
    print(symbol, provider, len(data), len(actual), len(expected), flush=True)
    pd.testing.assert_frame_equal(actual.sort_values("date").reset_index(drop=True),
                                  expected.reset_index(drop=True), check_dtype=False, check_exact=True)


if __name__ == "__main__":
    for ticker in sys.argv[2:] or SYMBOLS:
        compare(ticker, sys.argv[1])
