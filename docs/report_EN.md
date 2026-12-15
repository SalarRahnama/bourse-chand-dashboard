# Bourse Chand · Research note

Salar Rahnama · 15 December 2026 · [فارسی](report_FA.md)

## CP07 · Final research release

The study started with 2,251 rows in the bounded window. Removing 377 non-traded dates left 1,874 observations. Four series contributed 1,730 usable supervised samples, of which 1,708 belonged to eligible stocks. The team evaluated each stock separately. The experiment logs contain 183 supervised trials and 18 benchmark trials. All 201 finished.

Mean test accuracy was 67.94% across the three selected classifiers. Mean test return MAE was 1.9170 percentage points. The mean reduction of 22.16% uses a separate zero-return denominator per stock. The exceptions below show how changing the benchmark changes the interpretation. No statistical significance or trading profit was established.

The [final verification record](checkpoints/CP07-report.md) covers the academic materials, controls and tests. The private reports and presentation kit require the prepared research machine. The public [release notes](RELEASE_NOTES.md) summarize scope and availability.

## CP05–CP06 · Reading the evidence in the dashboard

After independent review of CP04, we built a local bilingual dashboard around the frozen December 14 snapshot. The [FastAPI service](checkpoints/CP05-report.md) verifies file hashes and model provenance. A [React interface](checkpoints/CP06-report.md) presents four stock histories, three independent model evaluations, 18 features, 201 validation experiments and 76 figures. The research inputs and results remain unchanged.

Start with شپنا and compare the last trade, which closes each candle, with the separate official closing price in rials. An amber marker identifies the next observed trading session’s estimated official close. The direction probabilities are uncalibrated. The model laboratory separates historical evaluation from full-history inference and compares each selection with the best observed test score. فنقره retains its history and displays the reason a forecast is unavailable.

Across the three evaluated stocks, mean test accuracy was 67.94% and macro F1 was 0.6495. Return MAE fell by an average of 22.16% against the zero-return benchmark. Those descriptive averages conceal the persistence wins on فولاد and شپنا discussed below.

The [Windows guide](../README.md) covers installation and offline startup. All 48 Python tests and five Chrome scenarios passed, including Persian tablet navigation and the comparison of displayed forecasts with private source files. The earlier sections below record each research stage at the time it was completed.

## CP04 · Can models improve on persistence?

**The answer depends on the stock and the measure.** The chosen classifiers exceeded last-direction persistence on two of three shares. The chosen return models beat the zero-return forecast on all three. On شپنا, repeating the previous return achieved the lowest test return MAE. These are measurements from a single chronological split.

### Research design

After independent review, we grouped unchanged and negative returns into the non-upward class because unchanged prices were too rare to estimate a third class reliably. We retained the original labels and every unchanged observation. The positive class requires a strictly positive next-session simple return. The decision threshold includes 0.50 in the up class. The regression estimates the same simple return, with the implied price equal to the current official close times one plus that estimate. These are separate predictions. The probability of an increase does not describe the probability of hitting a specific price.

The December 14 snapshot was frozen. Earlier analysis had exposed descriptive test statistics and class counts. We froze the new rules before fitting and withheld test performance from selection. All 18 trailing features remained in place. Each stock required 250/50/50 observations and both binary classes in train, validation and test. فنقره had only 13/4/5. Its local output reports insufficient data.

We compared fixed decisions and recent direction with fitted prevalence, and used zero, historical mean and previous return for regression. Logistic and ridge models apply a penalty to limit unstable coefficients. A random forest averages decision trees that learn combinations of predictors. XGBoost adds trees in sequence to reduce previous errors. Scaling for the linear models was learned from fitting rows only. A seeded CPU search tested eight logistic and five ridge configurations plus 12 draws per tree family and task. Baselines could win. Validation selected macro F1 for classification and minimum return MAE for regression, with Brier and RMSE as secondary measures. The [full report](checkpoints/CP04-report.md) links all 201 attempts, family settings, timings and test diagnostics.

### Measured performance

Return MAE is in percentage points. Values before and after the slash denote validation and test respectively. All selected return models were random forests.

|Share|Classifier|Macro F1|Last direction test F1|Return MAE|Previous return test MAE|Zero test MAE|
|---|---|---:|---:|---:|---:|---:|
|شپنا|XGBoost|.7254 / .6860|.5730|1.8839 / 1.8260|1.7847|2.3903|
|فملی|Logistic|.7330 / .6624|.6036|1.5176 / 1.9104|2.3930|2.4929|
|فولاد|Logistic|.7459 / .6002|.6148|1.5915 / 2.0145|2.3881|2.5030|

Test price MAEs were 211.56, 465.45 and 77.27 IRR respectively. The zero-return benchmark alone achieved price R² above .96 in all three cases. Return R² of the chosen models ranged from .0334 to .2363. The selected classifiers averaged .6495 test macro F1, down from .7348 on validation. The three stocks share market conditions. Their averages are descriptive.

An example of imperfect reliability comes from فملی. Its highest probability bin averaged 86.9% while 77.1% of its 35 cases rose. Its test log loss exceeded historical prevalence. Raw probabilities are uncalibrated. Permutation tests identified last-trade divergence for شپنا, the five-session average gap for فملی and three-session momentum for فولاد as the largest classification dependencies. These diagnostics cannot establish cause.

One reference break and one gap over seven days appeared per test set. Excluding reference breaks changed return MAE to 1.8275, 1.6730 and 1.7377 pp. Excluding long gaps separately gave 1.8016, 1.6730 and 1.7377 pp. Even a single event matters. The primary metrics include those dates. Flags depend on future information, stay out of the model and do not establish the specific cause. Price returns exclude cash payments.

The pre-test refits joined training and validation with both purges preserved. A second set of models used all complete labels only after evaluation was frozen. Their next-session outputs stay local and have no observed outcome in this snapshot. No configuration failed. All 67 primary validation scores reproduced exactly. The [executed modeling notebook](../notebooks/02_model_training_evaluation.ipynb) and [instructions](../README.md) cover the workflow. Independent review precedes application work.

---

# CP01–CP03 · Original data preparation report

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
