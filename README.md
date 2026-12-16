# Bourse Chand (بورس چند؟)

**Private dashboard copy • Salar Rahnama • December 14, 2026 snapshot**

This copy includes the compiled React dashboard and the verified data for شپنا, فملی, فولاد and فنقره. Keep this repository private. Do not push this branch to the public project or share its files.

## Run on a second Windows computer

Install Git and 64-bit Python 3.11 with the Windows Python launcher. Sign in to GitHub as SalarRahnama when Git prompts you. In PowerShell, run

```powershell
git clone https://github.com/SalarRahnama/bourse-chand-dashboard.git
Set-Location bourse-chand-dashboard
.\dashboard.cmd
```

Open [the dashboard](http://127.0.0.1:8000) once the server starts. Leave the window open. The first run downloads Python dependencies and verifies the snapshot. Later you can double-click **dashboard.cmd** offline. No Node.js installation or market connection is needed. Stop with Ctrl+C. If the port is busy, run `.\dashboard.cmd -Port 8001` and open [port 8001](http://127.0.0.1:8001).

The [health check](http://127.0.0.1:8000/api/health) should report `ok` and `verified`. If installation is interrupted, reconnect and run the launcher again. If a snapshot check fails, clone this private repository into a fresh directory. Do not refresh market data or retrain models to fix a missing file.

### Other operating systems

On Linux or macOS with Python 3.11, use the commands below from the clone. This path has not been tested on another operating system. XGBoost may require the platform's OpenMP runtime.

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dashboard.txt
python -m backend.services && python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

## Contents and scope

The private snapshot adds 24 processed CSVs, four forecast or eligibility responses, six test prediction CSVs and 36 diagnostic figures to the [public v0.1.0 release](https://github.com/SalarRahnama/bourse-chand/releases/tag/v0.1.0). All 76 figures are available. The API reads frozen results. Replaying the original acquisition and model training requires additional raw exchange archives and model files kept on the research computer. The presentation materials and recovery archive also stay there.

## Research overview

[Release notes](docs/RELEASE_NOTES.md) · [Qualification](docs/checkpoints/CP07-report.md) · [راهنمای نمایش](docs/DEMO_GUIDE.md) · [Changelog](CHANGELOG.md)

[English report](docs/report_EN.md) · [گزارش فارسی](docs/report_FA.md) · [Executed notebook](notebooks/01_acquisition_eda.ipynb) · [Feature definitions](docs/checkpoints/CP03-report.md)

Bourse Chand studies whether information available at the close can improve on naïve forecasts of the next observed traded session. The project covers ordinary shares on the Tehran Stock Exchange and Iran Fara Bourse. Each eligible stock has separate models for upward versus non-upward movement and for the simple return used to reconstruct its next official closing price.

The three selected classifiers averaged **67.94% test accuracy** and **0.6495 macro F1**. The return models averaged **1.9170 percentage points of absolute error** and reduced error by **22.16%** on average relative to zero return. A persistence rule still won in two comparisons below. These are historical measurements for three shares.

## Architecture

The offline research pipeline produced versioned CSV and JSON files, checksums and figures. The FastAPI service validates these against the frozen snapshot and serves the production React application on loopback. ECharts displays time in trading order. The last trade closes each candle. A separate series shows the official close, and a single marker represents its next-session estimate. The dashboard neither contacts the exchange nor loads model weights.

The release includes source code and public research documentation. On the prepared computer, the private `deliverables/` directory holds both 16-page reports, two 15-slide presentations, Persian speaking notes, 40 technical questions, a demonstration kit and the recovery archive. See the [API contract](docs/checkpoints/CP05-report.md) and [dashboard walkthrough](docs/checkpoints/CP06-report.md).

Start with شپنا in Stock Overview. Use the symbol menu to explore فملی، فولاد or فنقره. AI Forecast separates the next-session estimate from historical observations. Model Laboratory compares validation selections with test leaders and simple benchmarks. Research explains ten stages and provides the original figures. The short history of فنقره supports exploration only.

## CP04 results

[Executed modeling notebook](notebooks/02_model_training_evaluation.ipynb) · [Research protocol and results](docs/checkpoints/CP04-report.md) · [Application manifest](results/metrics/cp04_manifest.json)

|Stock|Selected classifier|Test macro F1|Last direction F1|Forest return MAE (pp)|Last return MAE (pp)|Zero MAE (pp)|
|---|---|---:|---:|---:|---:|---:|
|شپنا|XGBoost|.6860|.5730|1.8260|1.7847|2.3903|
|فملی|Logistic|.6624|.6036|1.9104|2.3930|2.4929|
|فولاد|Logistic|.6002|.6148|2.0145|2.3881|2.5030|

Validation selected all six champions before test scoring. The forests reduced return MAE against zero on all three shares. Persistence still won on شپنا return MAE and فولاد direction F1. The raw probabilities are uncalibrated. Earlier descriptive work exposed test aggregates. No test score informed selection. The frozen snapshot ends December 14, 2026.

![Official price and reference changes for فولاد](results/figures/فولاد/price.png)

## CP01–CP03 data preparation

The December 15, 2026 run obtained four real histories through December 14. It produced 1,874 traded sessions, 1,730 usable supervised observations across separate datasets, four inference rows and 40 figures. The counts describe data availability before CP04 eligibility checks.

|Symbol|Market|Trades|Usable|Research constraint|
|---|---|---:|---:|---|
|فنقره|IFB|58|22|Short history, no unchanged targets after warm-up|
|فولاد|TSE|583|547|Longest calendar gap of 164 days|
|فملی|TSE|612|576|No unchanged validation or test targets|
|شپنا|TSE|621|585|Only one unchanged label in each held-out period|

## Optional development setup

The launcher is sufficient for dashboard use. For the original research environment, run these additional commands in the private project directory after setup.

```powershell
$env:PYTHONUTF8 = "1"
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -c requirements-win.lock
python -m pip check
python -m pytest -q
```

The Windows lock records the full installed dependency set. On other platforms use requirements.txt without the Windows constraints. The pipeline uses requests, pandas, NumPy, Matplotlib, seaborn, Jupyter and pytest. CPU modeling uses scikit-learn, XGBoost, SciPy, threadpoolctl and joblib.

### Frontend installation and manual startup

With the Python environment activated and the approved snapshot present, install the locked frontend dependencies once. Tested with Node 24.12.0 and npm 11.6.2.

```powershell
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
python -m backend.services
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Run the last command after verification succeeds. FastAPI serves both the API and the built React app on loopback. Keep this unauthenticated service local. In a second terminal, run `npm.cmd --prefix frontend run lint` and `npm.cmd --prefix frontend run test:browser` with Chrome installed. Browser tests save private captures under `screenshots/`. For development, `npm.cmd --prefix frontend run dev` proxies API requests to port 8000.

## Reproduce CP04 offline

A public clone can review the frozen aggregate results without private files. Run the notebook from the project root in the active environment. Omitting `--inplace` keeps the published execution intact.

```powershell
python -m jupyter nbconvert --to notebook --execute --output-dir .venv --ExecutePreprocessor.timeout=180 notebooks/02_model_training_evaluation.ipynb
```

Full reproduction requires the original private CP03 raw and processed directories. **Do not refresh the data for CP04.** The pipeline rejects changed fingerprints. To check the existing local run, use `python -m scripts.verify_cp04` with trusted local models. To regenerate CP04 outputs in a separate working copy with those datasets, run the following. Timings and artifact hashes may vary.

```powershell
python -m scripts.verify
python -m scripts.cp04 all
python -m scripts.repeat_cp04
python -m scripts.verify_cp04
```

The stages are `select`, `evaluate`, `infer` and `plot`. Each selection log covers 67 attempts for one stock. SHA-256 files record selection and evaluation before subsequent phases. The full run replaces CP04 outputs. The repeat command compares the 67 validation results for شپنا without overwriting them.

Local models are separated under `models/<symbol>/evaluation/` and `models/<symbol>/inference/`. Per-session predictions are under `results/predictions/<symbol>/`. The 12 new charts per eligible share are in `results/figures/<symbol>/cp04/`. Each local `results/metrics/<symbol>/forecast.json` can be read without refitting. Check status first. فنقره has insufficient data. These files stay private. The public notebook includes only aggregate outputs.

## Reproduce the earlier data pipeline separately

Use a separate copy for fresh acquisition because it changes the active manifests. These commands produce a new research snapshot and cannot recreate the fixed CP04 dataset.

```powershell
python -m src.data_loader
python -m scripts.pipeline
python -m scripts.verify
python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 notebooks/01_acquisition_eda.ipynb
```

Pass a Persian symbol to each of the first three commands to work with a single stock. The notebook expects all four defaults. For example, run `python -m src.data_loader فملی` and `python -m scripts.pipeline فملی`. For genuine offline data use the [CSV schema and source instructions](docs/checkpoints/CP01-report.md). The optional wrapper comparisons require a separate probe environment.

* **Exact replay** requires the original private data/raw/<symbol>/<snapshot>/ directory and its corresponding manifest under results/metrics/<symbol>/. Skip acquisition and run the pipeline and verifier. Raw bytes are archived before parsing. SHA-256 covers each response, bounded extract and derived CSV.
* **Fresh acquisition** creates a new raw directory and replaces active manifests. Pipeline reruns update derived tables and figures. A rolling window, corrected records or source updates can produce new hashes. Compare with the published commit before replacing results. No redistribution rights for source data are assumed.

## Method and repository map

The official unadjusted close (pClosing, IRR) defines the next price, its fractional return and the return sign. The last trade (pDrCotVal) is a separate observation. Each extract ends with the latest eligible traded session and spans at most three calendar years. Empty dates and zero-trade records create no candles. Suspect traded prices and conflicting duplicates stop processing.

The 18 trailing predictors use price, variability and volume. Partitions are sequential, approximately 60/20/20, with cross-boundary labels removed. Features are computed before splitting using only information through each timestamp. Each stock retains a separate unlabeled row. The [methodology](docs/checkpoints/CP03-report.md) specifies all formulas.

|Path|Contents|
|---|---|
|backend/|FastAPI routes, Pydantic contracts, snapshot checks and API tests|
|frontend/|React, TypeScript, ECharts, bundled fonts, CSS and Playwright checks|
|start.ps1|Offline verification and single-server startup|
|src/|Acquisition, validation, predictors, targets and plotting|
|scripts/|EDA, full pipeline, artifact verification and optional live comparisons|
|tests/|Network-independent fixtures and leakage checks|
|data/raw/ and data/processed/|Local snapshots, cleaned data, full diagnostic history, partitions and inference rows|
|results/metrics/|Per-symbol provenance, hashes, cleaning logs and partition boundaries|
|results/figures/|Ten diagnostics per stock and twelve additional private figures per evaluated stock|
|notebooks/|Executed acquisition, exploration, preprocessing and modeling walkthroughs|
|docs/|Research reports and checkpoint evidence|

## Roadmap and limits

1. [CP00](docs/checkpoints/CP00-protocol.md) records the simplified two-day protocol.
2. [CP01](docs/checkpoints/CP01-report.md) verifies sources and preserves evidence.
3. [CP02](docs/checkpoints/CP02-report.md) validates and explores observed sessions.
4. [CP03](docs/checkpoints/CP03-report.md) prepares causal features and protected chronological partitions.
5. [CP04](docs/checkpoints/CP04-report.md) compares six supervised families and six baselines per eligible stock.
6. [CP05](docs/checkpoints/CP05-report.md) serves verified historical evidence and model outputs through a read-only API.
7. [CP06](docs/checkpoints/CP06-report.md) provides the English and Persian research dashboard.
8. [CP07](docs/checkpoints/CP07-report.md) completes academic reporting, offline demonstration checks and release qualification.

Reference-price changes, variable gaps, class scarcity, source revisions and short listing histories limit interpretation. These selected stocks cannot represent the entire market. Descriptive summaries include protected periods. Preserve their separation during later research.

**Research and educational use only.** Historical measurements provide no guarantee of future performance. No investment advice or trading recommendations.
