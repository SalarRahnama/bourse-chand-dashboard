# Bourse Chand (بورس چند؟) v0.1.0

Salar Rahnama’s educational research project compares next-session direction and return forecasts with simple rules for Iranian equities. The evidence ends on 14 December 2026.

## Measured findings

Four histories yielded 1,874 traded sessions. Three stocks met the modeling criteria. Across those stocks the validation-selected classifiers averaged 67.94% test accuracy and 0.6495 macro F1. The selected regressors averaged 1.9170 percentage points of test return MAE, a mean relative reduction of 22.16% against zero return. The previous direction beat the selected classifier on فولاد. Repeating the previous return beat the selected forest on شپنا.

The study used one chronological split per stock. Earlier checks exposed aggregate test descriptions and eligibility. Direction estimates are uncalibrated. No profitability or significance test was performed.

## Access and verification

The public release points to the source repository and its public documentation. There are no uploaded binary assets. A clone alone cannot run the complete dashboard. It requires the private frozen snapshot, including processed data, per-session predictions, forecasts and modeling figures. Private reports, presentation files and backup archives stay on the presentation computer.

The qualified Windows setup passed 48 Python tests, five Chrome integration scenarios under localhost-only request routing, TypeScript, ESLint, a production build and the research integrity checks. The local backup requires the existing Python environment.

[Setup and methodology](https://github.com/SalarRahnama/bourse-chand/blob/v0.1.0/README.md)

[Persian demonstration guide](https://github.com/SalarRahnama/bourse-chand/blob/v0.1.0/docs/DEMO_GUIDE.md)

[Qualification record](https://github.com/SalarRahnama/bourse-chand/blob/v0.1.0/docs/checkpoints/CP07-report.md)

Research and educational use only. These findings do not establish future performance.
