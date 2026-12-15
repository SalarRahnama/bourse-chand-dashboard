# CP03 · Features, labels and time boundaries

**PASS · 15 December 2026**. Each stock has its own timeline. No model, scaler, imputer or feature selector has been fitted. No optimization, API or UI work was performed.

## Predictor dictionary

All subscripts refer to observed sessions. C is raw official close, L and H are lowest and highest trades, O is open, P is last trade and V is volume. Unless indexed otherwise, values end at t. SMA includes today. EMA(n) starts at its first input with α = 2/(n+1), reporting after n inputs. Wilder W14 starts at the mean of 14 observations and updates with α = 1/14. Values are fractions except RSI and volume ratio.

|Column(s)|Definition|Interpretation|
|---|---|---|
|ret_1, ret_3, ret_5, ret_10|C_t / C_(t−k) − 1 for k = 1, 3, 5, 10|Immediate change and momentum over three longer horizons|
|sma_gap_5, sma_gap_10, sma_gap_20|C / SMA_k(C) − 1 for k = 5, 10, 20|Distance above or below the short, intermediate and longer trailing means|
|rsi_14|G = W14(max(ΔC,0)), D = W14(max(−ΔC,0)), RSI = 100G/(G+D), 50 if both zero|Share of smoothed absolute movement attributable to gains|
|macd|M = EMA12(C) − EMA26(C), feature M/C|Short versus long trend, scaled by the current close|
|macd_signal|EMA9(M) / C|Smoothed trend spread, smoothing before normalization|
|vol_20|Sample standard deviation of 20 ret_1 values, divisor 19|Recent dispersion of observed returns|
|atr_14|W14(max(H−L, abs(H−C_prev), abs(L−C_prev))) / C. First range H−L|Typical movement including gaps|
|log_volume_change|ln(V_t) − ln(V_prev)|Proportional change in trading interest with compressed spikes|
|relative_volume|V / mean(V_(t−20)…V_(t−1))|Activity compared with the previous 20 traded sessions|
|range|(H−L)/O|Intraday amplitude|
|body|(P−O)/O|Signed intraday move from opening to last trade|
|open_gap|O/C_prev − 1|Repricing since the preceding official close|
|last_gap|P/C − 1|Divergence of the last trade from the official benchmark|

This gives 18 columns. Report raw price and identifiers as context only. Use the ordered features list from features.json for later input. Normalization reduces dependence on price level without establishing stationarity. Raw moving averages and additional bands were omitted to limit overlap. Pearson correlations and histograms use training observations only. The training correlation of ret_3 and sma_gap_5 was 0.950 for فولاد, 0.967 for فملی and 0.958 for شپنا. Overlap remains. No columns were selected using the protected periods.

## Labels and exports

Compute labels on the complete cleaned series before excluding warm-up. target_date is the next observed date, target_price = C.shift(−1), target_return = target_price/C − 1, and target_direction = sign(target_return), preserving a missing final label. A positive candle can precede a negative target. The last row of history.csv remains unlabeled. inference.csv stores its identifiers, current close and predictors only. The 33 initial rows have incomplete predictors because the MACD signal requires 26+9−1 observations. No forward-looking repair is used.

For N labeled rows with finite predictors, split at floor(0.6N) and floor(0.8N), then require each earlier target date to precede the next block's first feature date. Two boundary observations per stock were removed from supervised exports. The previous trading history remains available to trailing indicators. The test target can use the last observed close. Do not use history.csv directly as a fitting set.

|Symbol|Ready labeled|Train dates (n)|Validation dates (n)|Test dates (n)|Usable|
|---|---:|---|---|---|---:|
|فنقره|24|2026-11-10 – 2026-11-28 (13)|2026-11-30 – 2026-12-05 (4)|2026-12-07 – 2026-12-13 (5)|22|
|فولاد|549|2024-01-31 – 2025-08-12 (328)|2025-08-16 – 2026-01-21 (109)|2026-01-25 – 2026-12-13 (110)|547|
|فملی|578|2024-01-31 – 2025-10-04 (345)|2025-10-06 – 2026-06-13 (115)|2026-06-15 – 2026-12-13 (116)|576|
|شپنا|587|2024-02-05 – 2025-09-09 (351)|2025-09-14 – 2026-05-20 (116)|2026-05-24 – 2026-12-13 (118)|585|

Each results/metrics/<symbol>/features.json stores exact purged dates, final label dates, class counts, ordered predictors and SHA-256 digests. The ten PNGs per symbol include training-only feature diagnostics, a partition count plot by target class and a session-index timeline. The class charts and CP02 summaries expose held-out descriptive information. These periods must remain isolated from future tuning.

## Verification

From the activated Python 3.11.9 environment, `python -m pytest -q` passed 19 tests. `python -m scripts.pipeline` generated all four sets. `python -m scripts.verify` verified saved hashes, alignment against cleaned prices, prefix invariance, chronological separation, inference rows and 40 images at 300 DPI. No forecast accuracy is claimed. Independent review precedes CP04.
