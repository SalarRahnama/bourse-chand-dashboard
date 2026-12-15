# Bourse Chand (بورس چند؟)

**Salar Rahnama** · Iranian equities research · CP00–CP03 complete · Independent review pending

[English report](docs/report_EN.md) · [گزارش فارسی](docs/report_FA.md) · [Executed notebook](notebooks/01_acquisition_eda.ipynb) · [Feature definitions](docs/checkpoints/CP03-report.md)

Bourse Chand prepares daily data for studying the next observed trading session of ordinary shares on the Tehran Stock Exchange and Iran Fara Bourse. The research question is whether information available after today's close can help estimate tomorrow's direction, return and official closing price. A future study will compare simple models with naïve forecasts for each stock separately.

![Official price and reference changes for فولاد](results/figures/فولاد/price.png)

## Current evidence

The December 15, 2026 run obtained four real histories through December 14. It produced 1,874 traded sessions, 1,730 usable supervised observations across separate datasets, four inference rows and 40 figures. No model was trained. The counts describe data availability only.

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
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -c requirements-win.lock
python -m pip check
python -m pytest -q
```

The Windows lock records the full installed dependency set. On other platforms use requirements.txt without the Windows constraints. The pipeline uses requests, pandas, NumPy, Matplotlib, seaborn, Jupyter and pytest. SciPy, scikit-learn, XGBoost and joblib are installed for the agreed research stack. FastAPI and React are planned for later work.

## Reproduce

Run at repository root with the environment active. Start with acquisition only when a new snapshot is wanted. A fresh clone requires it because the private daily files are excluded.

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
5. **Paused for independent review.** Later work may compare naïve baselines, logistic and ridge regressions, random forests and XGBoost before dashboard development.

Reference-price changes, variable gaps, class scarcity, source revisions and short listing histories limit interpretation. These selected stocks cannot represent the entire market. Descriptive summaries include protected periods. Preserve their separation during later research.

**Research and educational use only.** No investment advice, trading recommendations or claims of predictive performance.
