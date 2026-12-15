# CP02 · Exploratory analysis and cleaning

**PASS · 15 December 2026**. Reproduce with `python -m scripts.eda` or run notebooks/01_acquisition_eda.ipynb. Each results/metrics/<symbol>/eda.json links the extract and cleaned CSV hashes, types, nulls, operation counts, dates of flags, gap lengths and distributions. The notebook reads the same verified bytes by default.

|Symbol|Raw × fields|No trades|Clean|Median close IRR|Median shares|Return min / max|Longest gap, days|
|---|---:|---:|---:|---:|---:|---:|---:|
|فنقره|94 × 12|36|58|29,045|48,559,761.5|−2.99% / +3.00%|5|
|فولاد|719 × 12|136|583|4,213|338,184,233|−30.57% / +6.71%|164|
|فملی|719 × 12|107|612|7,720|147,480,412|−27.41% / +7.32%|83|
|شپنا|719 × 12|98|621|5,210|190,951,238|−39.21% / +6.92%|83|

## Decisions and evidence

1. Preserve original bytes. Normalize Gregorian dates and numeric fields, sort ascending, remove exact duplicate observations and stop on conflicting same-date records. These steps changed no row counts. No nulls occurred in the bounded or cleaned fields. Date, symbol and ID are identifiers. The nine other columns are numeric.
2. All 377 no-trade records had nonpositive price fields and zero activity. Exclude them from the observed-session series. No synthetic data or filling. First actual فنقره trade in the extract was September 22, 2026. Other first observations were December 16, 2023. All end December 14, 2026.
3. Require finite positive prices and low ≤ open and last ≤ high, checking each trade price against both bounds. Flag out-of-range official closes and reject values beyond the combined traded and reference interval. There were 0, 2, 2 and 17 flags respectively. Every flagged day traded at one price, with the official price between that price and the reference. For example, on May 29, 2024 فولاد traded at 4,818 against a 4,724 reference and closed officially at 4,803. Preserve these distinctions. No invalid traded observations remained.
4. Calculate raw official simple returns and 20-session sample volatility. Screen absolute returns ≥8% for review only. Counts were 0, 5, 4 and 4. Every such move coincided with a reference break (0, 5, 5 and 6 breaks respectively). The adjustment feed has 0, 3, 3 and 3 dates within coverage. The dates can precede resumption. Neither feed alone establishes the cause. Retain the tails. Long gaps may reflect suspensions, closures or source coverage, with no causal assignment. A one-observation horizon can span months.
5. The 24 EDA PNGs cover price, volume, return histograms, missing data, descriptive statistics and rolling volatility. Charts use 300 DPI. Matplotlib's native Persian rendering was verified visually. Extra reshaping reversed labels and the two unnecessary dependencies were removed.

Fourteen offline tests passed at this stage. The executed notebook contains aggregate outputs, with no raw tables. Its execution used the local Jupyter kernel. Windows reported a selector thread fallback and a TCP transport warning. Execution completed without cell errors.
