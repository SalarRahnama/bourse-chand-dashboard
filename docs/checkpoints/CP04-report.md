# CP04 · Stock-specific prediction and evaluation

## CP04 amendment frozen before candidate fitting · 15 December 2026

Independent review authorized CP04. The first three checkpoints remain the historical record. The original three-way direction is descriptive. Unchanged observations are too scarce for reliable three-class evaluation. Retain them as non-upward. The primary target is 1 if next observed raw official close / current close − 1 > 0 and 0 otherwise. Predict up for p(up) ≥ 0.5, including ties. Display p(non-upward) = 1 − p(up). These uncalibrated outputs are distinct from the regression forecast. Fit simple return and reconstruct the official price as current close × (1 + predicted return). Price returns exclude cash distributions. Gaps can span months.

CP03 commit 0c2cd74bd9efc008e499a1b031721f6025a6381b fixes dates, purges and 18 predictors through 2026-12-14. No refreshing, pooling, feature selection or threshold tuning. CP02–03 exposed aggregate test descriptions and class counts. This is a protected evaluation period with prior descriptive exposure, not a fully blind holdout. Require 250/50/50 rows and both binary classes in each block. Exclude فنقره. Run شپنا, فملی and فولاد separately on CPU with seed 42.

1. Compare majority (hard probability, ties up), previous positive return (hard probability) and historical up frequency against standardized logistic, forest and XGBoost classifiers. Compare zero, historical mean and previous return against standardized ridge, forest and XGBoost regressors. All estimates including scaling use only the fitting block.
2. On train alone exhaust logistic C = 0.01, 0.1, 1, 10 crossed with no or balanced weights (2000 iterations), ridge α = 0.01, 0.1, 1, 10, 100. Sample 12 configurations per tree family and task with sklearn ParameterSampler and seed 42. Forest uses 100/200 trees, depth 3/5/8, minimum leaf 3/5/10 and sqrt or all features. XGBoost uses 50/100/200 trees, depth 2/3/4, rates 0.03/0.05/0.1, row and column fractions 0.8/1, L2 = 2 and minimum child weight 3. No early stopping.
3. On validation maximize macro F1 then minimize Brier, or minimize return MAE then RMSE. Exact ties favor listed family order above, then earlier grid draw. Baselines compete. Freeze winners and all family configurations for all stocks before testing. Refit each family on train plus validation with both purges preserved. Evaluate once on test. Report best observed scores descriptively only.
4. Classification reports accuracy, balanced accuracy, per-class and macro precision/recall/F1, MCC, ROC AUC, Brier, log loss (float64 epsilon clipping), confusion counts in [non-up, up] order and five equal-width reliability bins. Undefined precision or recall contributes zero with a flag. Undefined MCC, single-class AUC/balanced accuracy and constant-target R² are null. Regression reports return and IRR MAE/RMSE/R², valid price MAPE, positive versus non-positive directional accuracy and relative return MAE reduction versus zero. Macro summaries weight each stock equally.
5. Keep all test rows. Separately exclude next-reference mismatches against the current close, or gaps over seven calendar days. Record adjustment dates in (current, target] and exact target matches. Realized flags are diagnostic only. Attribute no cause. For each task inspect the best validation supervised family on test with ten independent column shuffles per feature, seed 42, reporting F1 loss or MAE increase. Use 20-observation rolling absolute return error. No revisions from diagnostics.
6. Freeze evaluation outputs before fitting separate inference champions on every complete labeled historical row, including the two previously purged boundary rows now that there is no split. Use the latest unlabeled row once per stock. Flag directional disagreement. Full-history fits provide no out-of-sample evidence.

## Results and decisions

**PASS · 15 December 2026.** The clean local and remote main branches started at the approved CP03 commit. The first verification was interrupted by a Windows cp1252 console failing to print Persian names. UTF-8 output resolved it. All 19 original tests passed before work began. Checks against the raw archives, the LF-normalized metadata digests, all processed CSV hashes and the CP03 partition dates passed without a live market request.

|Share|Training|Validation|Test|Pre-test refit|Final labeled|Decision|
|---|---:|---:|---:|---:|---:|---|
|شپنا|351|116|118|467|587|Primary|
|فملی|345|115|116|460|578|Eligible|
|فولاد|328|109|110|437|549|Eligible|
|فنقره|13|4|5|—|—|Insufficient data|

### Why these candidates?

A constant majority decision and a fitted up frequency have the same classifications but different probability losses. Hard direction persistence uses ret_1 > 0. A zero return reproduces the current close. The mean estimates historical drift and the previous return tests momentum. Logistic regression and ridge shrink coefficients, useful with correlated price ratios. Forests average nonlinear trees to capture interactions. Boosting fits shallow trees sequentially to correct remaining errors. The last two families also carry greater overfitting risk on short histories. A one-thread CPU limit and a fixed seed apply to every fit. No calibration or resampling was fitted.

### Search record

The pre-fit grid above produced 61 supervised and six baseline attempts per stock. All 201 completed. See the full machine-readable experiments for [شپنا](../../results/metrics/شپنا/experiment_log.json), [فملی](../../results/metrics/فملی/experiment_log.json) and [فولاد](../../results/metrics/فولاد/experiment_log.json). Each draw records varying parameters, validation metrics, failure status, fit and prediction time. Fixed parameters are in the protocol and [training code](../../src/training.py). The [selection hashes](../../results/metrics/cp04_selection.json) preceded test scoring. The [evaluation hashes](../../results/metrics/cp04_evaluation.json) preceded full-history inference.

Forest settings below are trees / depth / minimum leaf. All selected forests use all features. XGB settings are trees / depth / rate / row fraction / column fraction. Bold families won validation.

|Stock|Task|Linear|Forest|XGB|
|---|---|---|---|---|
|شپنا|Up|C 0.01, unweighted|200 / 3 / 5|**100 / 3 / 0.05 / 1 / 1**|
|فملی|Up|**C 0.1, balanced**|100 / 3 / 5|100 / 3 / 0.1 / 1 / 0.8|
|فولاد|Up|**C 1, balanced**|100 / 3 / 5|100 / 3 / 0.03 / 0.8 / 1|
|شپنا|Return|α 0.1|**100 / 3 / 5**|50 / 4 / 0.03 / 1 / 1|
|فملی|Return|α 10|**100 / 8 / 10**|100 / 3 / 0.05 / 1 / 1|
|فولاد|Return|α 1|**100 / 8 / 10**|50 / 4 / 0.05 / 0.8 / 1|

### Direction comparison

Each pair is validation / test macro F1. The chronological test was scored with refitted models. The fitting block's majority can change after validation joins training.

|Family|شپنا|فملی|فولاد|
|---|---:|---:|---:|
|Majority|.2840 / .4040|.2484 / .3626|.2968 / .2763|
|Previous direction|.6037 / .5730|.6463 / .6036|.5863 / .6148|
|Up frequency|.2840 / .4040|.2484 / .3626|.2968 / .2763|
|Logistic|.7107 / .6676|**.7330 / .6624**|**.7459 / .6002**|
|Forest|.7012 / .7241|.7291 / .6881|.7307 / .6421|
|XGBoost|**.7254 / .6860**|.7101 / .6801|.6956 / .6483|

The highest observed test scores belonged to the forest, forest and XGBoost respectively. None of those test rankings changed the choices. On فولاد the chosen model lost to directional persistence. The equal-stock mean selected F1 fell from .7348 to .6495. The corresponding mean test accuracy was .6794.

|Selected classifier|Test balanced accuracy|MCC|AUC|Brier|Log loss|Non-up / up F1|
|---|---:|---:|---:|---:|---:|---:|
|شپنا XGB|.6901|.3732|.7561|.1835|.5496|.5823 / .7898|
|فملی logistic|.6612|.3264|.6906|.2337|.7051|.6042 / .7206|
|فولاد logistic|.5994|.2148|.6698|.2318|.6760|.4658 / .7347|

The فملی logistic model had worse log loss than fitted prevalence (.7051 vs .6904). In its highest bin, 35 forecasts averaged 86.9% up while 77.1% actually rose. The فولاد lowest bin averaged 10.1% against 42.9% realized, with just seven cases. On شپنا the top bin averaged 86.8% with 87.5% realized over 48 cases. Some bins are very sparse. The scores are unsuitable as guarantees. For a constant classifier, MCC is undefined. A missing predicted class gets a zero precision contribution with its definition flag false. See classification.json for both class tables, reliability counts, confusion matrices and full validation/test scores.

### Return comparison

Each pair is validation / test return MAE in percentage points (pp). Divide by 100 for decimal returns.

|Family|شپنا|فملی|فولاد|
|---|---:|---:|---:|
|Zero|2.1660 / 2.3903|2.0638 / 2.4929|1.9547 / 2.5030|
|Mean|2.1981 / 2.3998|2.0556 / 2.4574|2.0019 / 2.5179|
|Previous|2.0965 / 1.7847|1.6037 / 2.3930|1.9001 / 2.3881|
|Ridge|1.9303 / 2.0987|1.6411 / 2.0593|1.6149 / 2.2058|
|Forest|**1.8839 / 1.8260**|**1.5176 / 1.9104**|**1.5915 / 2.0145**|
|XGBoost|1.9853 / 1.8614|1.5661 / 1.9563|1.7339 / 2.1326|

|Selected forest|Test return MAE|RMSE (pp)|Return R²|Price MAE / RMSE (IRR)|Price R²|MAPE|Direction accuracy|MAE reduction vs zero|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|شپنا|.018260|2.0653|.2363|211.56 / 248.04|.9888|1.82%|71.19%|23.61%|
|فملی|.019104|3.3942|.0551|465.45 / 760.62|.9708|2.00%|69.83%|23.36%|
|فولاد|.020145|3.6750|.0334|77.27 / 133.13|.9849|2.13%|63.64%|19.52%|

Mean selected return MAE rose from 1.6643 to 1.9170 pp. The average relative MAE reduction against zero was 22.16%. Previous-return persistence beat the forest on شپنا MAE by 0.0413 pp, although its RMSE was worse at 2.6410 pp. Even the zero-return price R² values were .9846, .9682 and .9837. Price-level fit alone overstates evidence of forecasting ability.

### Retrospective sensitivity and importance

Each cell gives sample count / selected macro F1 / selected return MAE (pp). Exclusions are separate.

|Stock|All|Without target reference break|Gap ≤ 7 days|Longest gap|
|---|---|---|---|---:|
|شپنا|118 / .6860 / 1.8260|117 / .6847 / 1.8275|117 / .6923 / 1.8016|25 days|
|فملی|116 / .6624 / 1.9104|115 / .6682 / 1.6730|115 / .6682 / 1.6730|12 days|
|فولاد|110 / .6002 / 2.0145|109 / .6060 / 1.7377|109 / .6060 / 1.7377|164 days|

Each stock had one reference break, one long gap and one interval containing an archived adjustment date. No adjustment date exactly matched a test target date. The two exclusions remove different observations on شپنا and the same observation on the other stocks. Improvements from excluding a single observation show sensitivity to rare events. Neither flags nor filtered scores were available to the estimator.

|Share|Largest classification F1 loss|Largest regression MAE increase|
|---|---|---|
|شپنا|last_gap .0629|ret_1 .2989 pp|
|فملی|sma_gap_5 .0288|body .1954 pp|
|فولاد|ret_3 .0626|ret_1 .1824 pp|

Short momentum and the divergence between the last trade and official close affected model predictions. Permuting correlated columns can create unrealistic combinations and obscure shared information. These are associations within a fixed test window. No inference of causality or feature selection follows.

### Efficiency and application handoff

|Stock|Search incl. baselines|Selected evaluation fit, classification / regression|Batch prediction, classification / regression|Evaluation champion bytes, classification / regression|
|---|---:|---:|---:|---:|
|شپنا|6.76 s|141.66 / 124.00 ms|1.52 / 6.23 ms|20,294 / 36,095|
|فملی|6.11 s|4.97 / 159.88 ms|1.00 / 6.14 ms|1,603 / 114,935|
|فولاد|6.03 s|6.32 / 156.38 ms|0.78 / 6.32 ms|1,602 / 109,734|

Timings are single-run wall-clock observations. The [manifest](../../results/metrics/cp04_manifest.json) indexes local forecast.json files. First branch on status. For eligible shares the payload contains separate direction probabilities, expected fractional return and reconstructed official price, source timestamp, version, provenance, fitted artifact metadata and historical metrics. All three directions agreed with the respective predicted return signs on the frozen row. No subsequent observation has been used to check the forecasts. Source records, per-session CSVs, model objects, forecast values and daily charts stay local. The executed notebook publishes aggregate tables and five summary charts only.

### Verification and limitations

Use the [README instructions](../../README.md) with the exact archived snapshot. The standalone validation repeat matched all 67 primary-stock scores and decisions exactly, ignoring timing. All 32 offline tests passed. The separate verifier reloaded 36 evaluation objects and six full-history estimators, checked predictions, scores, sensitivity subsets, 36 figures and all four statuses. A local notebook helper initially cleared the previous notebook outputs during generation. The original blob was restored and its Git hash checked. Windows Jupyter emitted selector and local TCP warnings. Six code cells completed without errors.

No candidate failed to fit. Validation ranking reversals, overconfident probability bins and weak return R² are substantive limitations. One temporal split, small samples, shared market shocks, raw price discontinuities, possible retrospective data revisions and prior aggregate exposure limit generalization. No trading profitability, independent cross-stock evidence or calibrated probability claim is made. CP04 stops for review.
