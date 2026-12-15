# Bourse Chand (بورس چند؟)

**Salar Rahnama** · Iranian equities research · CP00–CP04 complete · Independent review pending

[English report](docs/report_EN.md) · [گزارش فارسی](docs/report_FA.md) · [Executed notebook](notebooks/01_acquisition_eda.ipynb) · [Feature definitions](docs/checkpoints/CP03-report.md)

Bourse Chand studies whether information available at the close can improve on naïve forecasts of the next observed traded session. The project covers ordinary shares on the Tehran Stock Exchange and Iran Fara Bourse. Each eligible stock has separate models for upward versus non-upward movement and for the simple return used to reconstruct its next official closing price.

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

## Install

Tested on Windows with Python 3.11.9, Git and PowerShell. Use a project-local environment. No GPU is required.

```powershell
git clone https://github.com/SalarRahnama/bourse-chand.git
Set-Location bourse-chand
$env:PYTHONUTF8 = "1"
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -c requirements-win.lock
python -m pip check
python -m pytest -q
```

The Windows lock records the full installed dependency set. On other platforms use requirements.txt without the Windows constraints. The pipeline uses requests, pandas, NumPy, Matplotlib, seaborn, Jupyter and pytest. CPU modeling uses scikit-learn, XGBoost, SciPy, threadpoolctl and joblib.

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
|src/|Acquisition, validation, predictors, targets and plotting|
|scripts/|EDA, full pipeline, artifact verification and optional live comparisons|
|tests/|Network-independent fixtures and leakage checks|
|data/raw/ and data/processed/|Local snapshots, cleaned data, full diagnostic history, partitions and inference rows|
|results/metrics/|Per-symbol provenance, hashes, cleaning logs and partition boundaries|
|results/figures/|Ten 300 DPI diagnostics per symbol|
|notebooks/|Executed acquisition, exploration and preprocessing walkthrough|
|docs/|Research reports and checkpoint evidence|

## Roadmap and limits

1. [CP00](docs/checkpoints/CP00-protocol.md) records the simplified two-day protocol.
2. [CP01](docs/checkpoints/CP01-report.md) verifies sources and preserves evidence.
3. [CP02](docs/checkpoints/CP02-report.md) validates and explores observed sessions.
4. [CP03](docs/checkpoints/CP03-report.md) prepares causal features and protected chronological partitions.
5. [CP04](docs/checkpoints/CP04-report.md) compares six supervised families and six baselines per eligible stock. **Paused for independent review** before FastAPI or React work.

Reference-price changes, variable gaps, class scarcity, source revisions and short listing histories limit interpretation. These selected stocks cannot represent the entire market. Descriptive summaries include protected periods. Preserve their separation during later research.

**Research and educational use only.** Historical measurements provide no guarantee of future performance. No investment advice or trading recommendations.
