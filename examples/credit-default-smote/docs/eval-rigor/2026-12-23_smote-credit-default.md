# Evaluation rigor: SMOTE on credit default

## 1. Contract Recap

- **Hypothesis:** SMOTE raises the average precision (AP) of
  HistGradientBoosting by more than 0.01.
- **Baseline:** the same model on the original data.
- **Rule:** refuted if the paired 95% interval of the gap lies entirely below
  +0.01.

## 2. Uncertainty & Significance Table

29,965 clients, mean of five repeats, 2000 paired resamples of clients.

| Metric | Baseline | SMOTE | Gap [95% interval] |
|---|---|---|---|
| **AP (primary)** | 0.553 | 0.537 | **-0.015 [-0.019, -0.011]** |
| ROC AUC | 0.778 | 0.766 | -0.012 [-0.014, -0.009] |
| Balanced accuracy at 0.5 | 0.658 | 0.699 | +0.041 [+0.036, +0.045] |
| Balanced accuracy, tuned threshold | 0.711 | 0.701 | -0.010 [-0.013, -0.007] |
| Brier score, lower is better | 0.135 | 0.161 | +0.026 [+0.025, +0.027] |

- The paired bootstrap interval is the test. No p-value is reported.
- One primary endpoint decides, so no correction is needed for it. The other
  rows are descriptive and not adjusted.
- The interval does not refit the models. The gap per repeat goes from -0.018
  to -0.012, and SMOTE loses in 25 of 25 folds.

## 3. Ablations & Sensitivity Findings

- **Synthetic points or rebalancing?** Random oversampling changes AP by +0.001
  [-0.001, +0.003]. For HistGradientBoosting this points to the synthetic
  points. For logistic regression both arms lose 0.002.
- **Threshold.** SMOTE wins at 0.5 and loses once both arms tune the threshold.
- **Stronger imbalance.** At a 5% default rate the AP gap is -0.027
  [-0.035, -0.018].
- **Not tested:** other neighbour counts, partial balancing, SMOTE variants for
  coded columns, and tuned hyperparameters.

## 4. Error & Slice Analysis

| Slice | Clients | AP gap [95% interval] |
|---|---|---|
| Male | 11,874 | -0.014 [-0.021, -0.008] |
| Female | 18,091 | -0.016 [-0.021, -0.009] |
| Low credit limit | 10,793 | -0.012 [-0.018, -0.005] |
| Middle credit limit | 9,564 | -0.015 [-0.024, -0.007] |
| High credit limit | 9,608 | -0.015 [-0.024, -0.006] |

No slice shows a gain. Individual errors were not inspected: the outputs of
this example hold aggregates only.

## 5. Generalization & Diagnostics

- **Training against out-of-fold AP:** 0.701 and 0.553 for the baseline, 0.632
  and 0.537 with SMOTE. Both scores are lower with SMOTE.
- **Calibration:** the baseline predicts a mean risk of 22.0% and SMOTE 35.6%.
  The observed rate is 22.1%.
- **Contrary result:** for logistic regression, SMOTE raises ROC AUC by 0.002
  [+0.001, +0.003]. It is small and outside the decision rule.
- **Reproducibility:** a second run from scratch, on the same machine, gave
  identical results.
- **Scope:** one bank, one country, 2005. No out-of-time data.

## 6. Verdict

**Hypothesis Refuted**

The primary interval lies entirely below +0.01, and also below 0. The result
covers this table, these default models and this SMOTE configuration.
