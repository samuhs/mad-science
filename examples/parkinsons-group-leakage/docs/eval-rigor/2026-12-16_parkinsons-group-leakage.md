# Eval rigor: does the row split inflate AUC?

Contract: `docs/experiments-doc/2026-12-16_row-split-inflates-parkinsons-auc.md`.
Audit: `docs/data-audit/2026-12-16_parkinsons-voice.md`.
Code review: `docs/exp-review/2026-12-16_parkinsons-group-leakage.md`.

The hypothesis under test is methodological. Supporting it does not clear a
diagnostic claim.

## 1. Contract Recap

- **Hypothesis.** A recording-level split inflates ROC AUC relative to a
  subject-disjoint split, because the same person appears on both sides.
- **Baseline.** Prior dummy, plus the honest split as the protocol the naive
  split must be compared with.
- **Primary metric.** HistGradientBoosting ROC AUC, mean of ten out-of-fold
  repeats. Gap = naive minus honest.
- **Minimum meaningful gain.** The paired 95% interval on that gap lies
  entirely above +0.02.
- **Falsification.** Interval includes 0 or is negative; the gap is not
  positive in every repeat; the honest nearest-neighbour rate is not 0; the
  dummy is far from 0.5.

The +0.02 bar was written in the contract before this run's numbers were
filled in. It is not moved.

## 2. Uncertainty & Significance Table

Intervals are subject bootstraps (B=2000, seed 42), paired across protocols.
The one-sided p-value is `(#{gap <= 0} + 1) / (B + 1)` on those paired draws.
It is not a p-value on ten independent experiments. The ten repeats share the
same people.

| Model | Metric | Naive | Honest | Gap (naive − honest) | One-sided p |
|---|---|---|---|---|---|
| HistGradientBoosting | ROC AUC | 0.958 [0.941, 0.973] | 0.885 [0.847, 0.919] | +0.073 [+0.051, +0.097] | 0.0005 |
| HistGradientBoosting | Balanced accuracy | 0.832 [0.793, 0.870] | 0.740 [0.693, 0.787] | +0.092 [+0.070, +0.114] | 0.0005 |
| Logistic regression | ROC AUC | 0.875 [0.843, 0.907] | 0.795 [0.746, 0.843] | +0.080 [+0.058, +0.104] | 0.0005 |
| Logistic regression | Balanced accuracy | 0.780 [0.743, 0.817] | 0.710 [0.666, 0.756] | +0.071 [+0.051, +0.090] | 0.0005 |
| Dummy prior | ROC AUC | 0.496 [0.483, 0.510] | 0.491 [0.466, 0.516] | +0.006 [−0.023, +0.036] | 0.37 |
| Dummy prior | Balanced accuracy | 0.500 | 0.500 | 0.000 | 1 |

The primary gap interval [+0.051, +0.097] lies entirely above +0.02. None of
the 2000 paired draws for HGB or logistic regression had a ROC AUC gap at or
below zero, so the plus-one p-value is 1/2001 ≈ 0.0005. The dummy gap interval
includes zero. The dummy is not a model under test.

Multiple comparisons: two models were named in the contract, not picked from
a search. The primary endpoint is one gap (HGB ROC AUC). Logistic regression
is secondary. No hyperparameter was chosen on these scores. A Holm correction
across two pre-specified models would not change a result whose bootstrap
mass sits far from zero; the primary rule does not need it.

## 3. Ablations & Sensitivity Findings

The only difference between the two protocols is the splitter. Same features,
same seeds, same estimators, scaler inside the fold for logistic regression
only. That is the ablation the hypothesis asked for.

The nearest-neighbour rate is the mechanism check, not a third model.
60.3% of naive test recordings were closest to another take of the same
subject. The honest rate was 0.0%, which is what a subject-disjoint split
requires.

Repeat signs: every HGB ROC AUC gap was positive. The ten gaps were +0.071,
+0.061, +0.085, +0.066, +0.072, +0.064, +0.095, +0.057, +0.064, +0.093.
Logistic regression was positive in all ten repeats as well (smallest +0.062).

## 4. Error & Slice Analysis

Balanced accuracy is already an average of the two class recalls. Class-wise
rates (threshold 0.5, mean over repeats):

HistGradientBoosting, threshold 0.5, mean over the ten repeats:

| Protocol | True positive rate | True negative rate | False negative rate | False positive rate |
|---|---|---|---|---|
| Naive | 0.979 | 0.685 | 0.021 | 0.315 |
| Honest | 0.957 | 0.523 | 0.043 | 0.477 |

The row split mostly inflates the healthy-control rejection (true negative
rate 0.685 versus 0.523). The model has heard that person before. Logistic
regression shows the same pattern at a lower level (true negative rate 0.659
naive versus 0.554 honest).

Gender slices use the cohort coding checked in the audit (0 = female, 1 =
male). ROC AUC inside each sex, mean over the ten repeats, with the repeat
range. This range is split-seed dispersion, not the subject-bootstrap interval.

HistGradientBoosting ROC AUC by sex. The range is the min and max across the
ten split seeds.

| Slice | Naive | Honest | Gap | Repeats with gap > 0 |
|---|---|---|---|---|
| Female (gender 0) | 0.952 (0.946–0.958) | 0.889 (0.864–0.908) | +0.063 | 10/10 |
| Male (gender 1) | 0.959 (0.944–0.969) | 0.863 (0.845–0.883) | +0.096 | 10/10 |

Logistic regression gaps were +0.070 (female) and +0.100 (male), also positive
in every repeat. The inflation is not one sex.

Worst rows are not listed. The contract forbids a per-recording dump in the
committed results. The class rates above are the failure summary: which class
the threshold misses.

## 5. Generalization & Diagnostics

There is no untouched external cohort and no time axis. The honest-versus-naive
gap is a generalization check of a specific kind: performance when the person
in the test fold was seen during training, versus when they were not. It is
not performance in a new clinic.

Brier score (lower is better), mean over repeats, with a paired subject
interval on the gap:

| Model | Naive | Honest | Gap |
|---|---|---|---|
| HistGradientBoosting | 0.074 | 0.126 | −0.052 [−0.066, −0.039] |
| Logistic regression | 0.132 | 0.181 | −0.049 [−0.063, −0.036] |
| Dummy prior | 0.190 | 0.190 | 0.000 |

Brier score is a secondary diagnostic (lower is better). Its gap is still
naive minus honest, so a negative Brier gap means the naive scores are more
confidently right, which is what leakage predicts. It is not a second primary
endpoint.

The bootstrap does not refit inside each resample. Training noise is only
visible across the ten seeds. Those ten gaps are the stability check.

## 6. Verdict

**Hypothesis Supported**

The primary gap interval is entirely above +0.02, the gap is positive in every
repeat, the honest nearest-neighbour rate is 0, and the dummy sits on the
floor. None of the falsification rules fired. The row-wise split inflates
discrimination on this table. The honest numbers are the ones the contract
allows, and they are still not a diagnostic result.

What this does **not** support: using either AUC to screen or diagnose
Parkinson's disease, choosing a clinical threshold, or claiming the honest
number will hold on recordings from a new site. The feature set was published
with this cohort. Entity-disjoint cross-validation closes leakage across rows.
It does not replace an external test.
