# Bourse Chand · Research note

Salar Rahnama · 15 December 2026 · [فارسی](report_FA.md)

## What can be studied now?

Four ordinary Iranian shares have reproducible next-session datasets. **شپنا is the strongest presentation example by sample size and class coverage**, with 585 usable cases and all three directions in each partition. Even here, only one validation and one test case have an unchanged close. A three-class demonstration must acknowledge that there is little evidence for evaluating the unchanged class. The originally requested فنقره has just 13 training cases. It is useful for showing how the pipeline handles a recent listing.

|Symbol|First trade in window|Raw|Traded|Train / validation / test|Unchanged by split|
|---|---|---:|---:|---|---|
|فنقره|2026-09-22|94|58|13 / 4 / 5|0 / 0 / 0|
|فولاد|2023-12-16|719|583|328 / 109 / 110|9 / 0 / 0|
|فملی|2023-12-16|719|612|345 / 115 / 116|19 / 0 / 0|
|شپنا|2023-12-16|719|621|351 / 116 / 118|9 / 1 / 1|

## Evidence and price convention

The two-day [protocol](checkpoints/CP00-protocol.md) supersedes the earlier roadmap. No prior document was present in the workspace. Direct TSETMC HTTPS responses preserve original payloads and numeric identifiers. Search and identity confirmed فنقره as ذوب گران رنگین فلز on the second IFB market. It has records from August 2, 2026, including dates without trading. All four series end December 14, the latest observed completed session at retrieval. Each research window starts strictly after the three-year anniversary counted back from its last trade.

The [provider comparison](checkpoints/CP01-report.md) matched both last and official prices against pytse-client on all 1,874 traded dates and against FinPy-TSE for the first two stocks. These sources share an upstream service. One repeat FinPy-TSE call stalled and was stopped. The bounded HTTP retry passed for both symbols. A default urllib search received 403. Availability can vary. Private original bytes and public SHA-256 manifests support auditing and local replay.

At each session t, the unadjusted official close C (IRR) is the benchmark. The observed last trade describes intraday behavior. Retrospective adjustment can rewrite history using later events. Raw prices avoid that particular transformation but expose mechanical jumps around capital changes and cash distributions. They do not measure total economic return. The data are a current historical snapshot, without proof of point-in-time revision history.

## Quality review

The [cleaning log](checkpoints/CP02-report.md) reconciles 2,251 bounded records with 1,874 traded dates. Zero-volume records with no transactions account for all 377 exclusions. No data were filled or winsorized. No duplicate dates or missing fields occurred. All 21 official closes outside the traded range fell between a single traded price and the exchange reference. They were retained. All 13 moves with absolute return of at least 8% coincided with reference changes. The maximum gap was 164 calendar days for فولاد. Time between consecutive observations can vary materially. Reference changes warrant event review and cannot identify the exact corporate action by themselves.

## Design and verification

Eighteen trailing features capture momentum, trend, volatility, trading activity and intraday movement. The [mathematical dictionary](checkpoints/CP03-report.md) specifies smoothing and denominators. The outcomes are the next observed official price, C_(t+1)/C_t − 1 and its sign (−1, 0, +1). They are independent of candle color. Each series has 33 warm-up rows, one final inference record and two purged labels. This leaves 1,730 usable cases across four independent partitions. The test target can end on December 14, with the predictors for that day held separately for later use.

The notebook executed and all 19 offline tests passed. The verifier checked the saved prices, targets, feature prefixes, temporal boundaries, file hashes and 40 plots. Descriptive summaries include future evaluation periods. Later modeling must keep transformations and choices isolated from the test set. No model or performance estimate exists. Before proceeding, independently review class scarcity, the effect of long gaps and how event-related returns should be evaluated. This project is for research and education only.
