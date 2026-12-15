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
