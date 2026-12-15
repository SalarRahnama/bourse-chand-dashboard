# CP05 · Read-only research API

**PASS.** Local and remote main started at d91e217834c2eb54afb8f432db275ed96013ce3c. The original 32 tests, dependency checks and CP03/CP04 verifiers passed before implementation. The application reads the frozen 2026-12-14 snapshot only. It never fits an estimator, loads a joblib object or calls the market provider.

## Run and contract

In the activated Python 3.11 environment set `$env:PYTHONUTF8 = "1"`, install `python -m pip install -r requirements.txt -c requirements-win.lock` once, then run `python -m backend.services` and `python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000`. The same server mounts frontend/dist when built. Development uses a local Vite proxy. Host validation and same-origin access restrict the demo to local use. This unauthenticated service must stay on loopback.

All routes are GET. Below, S represents one normalized Persian symbol among شپنا، فملی، فولاد، فنقره.

|Route|Contents|
|---|---|
|/api/health|Connectivity and verification of presentation inputs|
|/api/project|Coverage, counts and equal-stock summaries|
|/api/stocks|Four instruments, string identifiers, coverage and status|
|/api/stocks/S|Cleaning audit, predictor names, splits and allowed figures|
|/api/stocks/S/history|Ascending clean rows. Optional limit from 1 to 1100 selects the tail|
|/api/stocks/S/features|Date and the 18 CP03 predictors. Warm-up cells are null|
|/api/stocks/S/forecast|Verified full-history estimate, version and historical evidence, or insufficient_data with counts and minima|
|/api/stocks/S/evaluation|Selection, leaderboards, validation and test metrics, importance|
|/api/stocks/S/experiments|Candidate parameters, times, scores and failures|
|/api/stocks/S/predictions|Frozen test rows. task accepts classification or regression (default)|
|/api/stocks/S/sensitivity|All three diagnostic subsets including sample sizes|
|/api/stocks/S/figures/NAME|Allowlisted PNG key from stock detail, with cp04- prefix for modeling figures|

Official close is the forecast target. Last trade closes an observed candle. Prices are IRR, volume is shares and return fields are fractional unless marked pp. The service uses existing normalization, metadata fingerprints, freeze checks and forecast validation. backend/snapshot.json pins the CP04 root manifests, six prediction CSVs and 76 PNGs by SHA-256. These hashes cover the qualified local snapshot. A different run requires separate review. Absolute paths and model files are never served.

Errors include 404 for unsupported symbols or figures, 409 for unavailable evaluation on a short history, 422 for invalid typed parameters and 503 for missing or inconsistent evidence. Health checks the complete set. There is no automatic download or repair.

## Verification

FastAPI 0.168.1, Uvicorn 0.57.0 and Pydantic 2.14.4 installed without changing pre-existing dependency versions. The full suite passed 48 tests, including 16 API cases for identity, scope, prices, forecasts, errors, corruption, JSON and provenance. Snapshot integration cases require the private research files. The dependency check reported no broken requirements.
