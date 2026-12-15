# Bourse Chand (بورس چند؟) · research protocol

Author — Salar Rahnama

The project directory was empty at inspection. This specification records the supplied two-day scope, which supersedes the original CP00 implementation roadmap. Any original held elsewhere remains unchanged.

## Research question

For one ordinary TSE or Iran Fara Bourse share at a time, what can end-of-session data tell us about the direction, raw official close and simple return at its next observed trading session? Treat negative, unchanged and positive closes as distinct outcomes. A suspension lengthens the horizon. Price return excludes cash distributions.

## Decisions before modeling

1. **CP01** Verify exact identifiers, evidence of completed daily trades and usable price definitions. Prefer فنقره and qualify additional liquid candidates. Limit each research extract to three calendar years. Retain the original response privately and publish provenance and hashes.
2. **CP02** Check completeness, consistency, duplicates, gaps and possible reference-price changes. Preserve extreme observations unless invalidity is established. Use no invented sessions, interpolation or backward fills.
3. **CP03** Compute trailing predictors, align one-observation-ahead labels and reserve the latest row. Split approximately 60/20/20 by time per share. Purge cross-boundary labels. Do no fitting in this batch.
4. **Review gate** Inspect the evidence, short histories, class coverage and event risk independently before CP04. Later work may compare naïve baselines, logistic and ridge regressions, random forests and XGBoost with training-only transformations, validation for choices and a reserved test period. Plan per-class metrics and error in returns and price against persistence. Document exploratory access to held-out distributions.

Later presentation work may use FastAPI and React. No live monitoring, online learning, automated trading, deep learning or additional services are required. This is educational research and provides no investment recommendations.

## CP04 amendment frozen before candidate fitting · 15 December 2026

Independent review authorized CP04. The first three checkpoints remain the historical record. The original three-way direction is descriptive. Unchanged observations are too scarce for reliable three-class evaluation. Retain them as non-upward. The primary target is 1 if next observed raw official close / current close − 1 > 0 and 0 otherwise. Predict up for p(up) ≥ 0.5, including ties. Display p(non-upward) = 1 − p(up). These uncalibrated outputs are distinct from the regression forecast. Fit simple return and reconstruct the official price as current close × (1 + predicted return). Price returns exclude cash distributions. Gaps can span months.

CP03 commit 0c2cd74bd9efc008e499a1b031721f6025a6381b fixes dates, purges and 18 predictors through 2026-12-14. No refreshing, pooling, feature selection or threshold tuning. CP02–03 exposed aggregate test descriptions and class counts. This is a protected evaluation period with prior descriptive exposure, not a fully blind holdout. Require 250/50/50 rows and both binary classes in each block. Exclude فنقره. Run شپنا, فملی and فولاد separately on CPU with seed 42.

1. Compare majority (hard probability, ties up), previous positive return (hard probability) and historical up frequency against standardized logistic, forest and XGBoost classifiers. Compare zero, historical mean and previous return against standardized ridge, forest and XGBoost regressors. All estimates including scaling use only the fitting block.
2. On train alone exhaust logistic C = 0.01, 0.1, 1, 10 crossed with no or balanced weights (2000 iterations), ridge α = 0.01, 0.1, 1, 10, 100. Sample 12 configurations per tree family and task with sklearn ParameterSampler and seed 42. Forest uses 100/200 trees, depth 3/5/8, minimum leaf 3/5/10 and sqrt or all features. XGBoost uses 50/100/200 trees, depth 2/3/4, rates 0.03/0.05/0.1, row and column fractions 0.8/1, L2 = 2 and minimum child weight 3. No early stopping.
3. On validation maximize macro F1 then minimize Brier, or minimize return MAE then RMSE. Exact ties favor listed family order above, then earlier grid draw. Baselines compete. Freeze winners and all family configurations for all stocks before testing. Refit each family on train plus validation with both purges preserved. Evaluate once on test. Report best observed scores descriptively only.
4. Classification reports accuracy, balanced accuracy, per-class and macro precision/recall/F1, MCC, ROC AUC, Brier, log loss (float64 epsilon clipping), confusion counts in [non-up, up] order and five equal-width reliability bins. Undefined precision or recall contributes zero with a flag. Undefined MCC, single-class AUC/balanced accuracy and constant-target R² are null. Regression reports return and IRR MAE/RMSE/R², valid price MAPE, positive versus non-positive directional accuracy and relative return MAE reduction versus zero. Macro summaries weight each stock equally.
5. Keep all test rows. Separately exclude next-reference mismatches against the current close, or gaps over seven calendar days. Record adjustment dates in (current, target] and exact target matches. Realized flags are diagnostic only. Attribute no cause. For each task inspect the best validation supervised family on test with ten independent column shuffles per feature, seed 42, reporting F1 loss or MAE increase. Use 20-observation rolling absolute return error. No revisions from diagnostics.
6. Freeze evaluation outputs before fitting separate inference champions on every complete labeled historical row, including the two previously purged boundary rows now that there is no split. Use the latest unlabeled row once per stock. Flag directional disagreement. Full-history fits provide no out-of-sample evidence.
