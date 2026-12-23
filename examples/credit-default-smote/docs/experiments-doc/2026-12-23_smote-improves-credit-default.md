# SMOTE improves credit default prediction

Outcome of `/hypothesys`, written up by `/to-doc`. The maintainer chose the
dataset, the minimum meaningful gain and the baseline, and approved running
the flow up to the pull request. This file was committed before any model was
fitted.

**This is a methodology demonstration. It is not a credit scoring model and
must not be used to decide about any person.**

## Hypothesis

On the UCI Default of Credit Card Clients table, balancing the training data
with SMOTE improves the ranking of defaulters: average precision (AP) rises by
more than 0.01 over the same model trained on the original data.

**Prediction.** We expect this to be refuted. SMOTE should leave AP about the
same or slightly lower, raise balanced accuracy at the 0.5 threshold, and make
the probabilities too high. Tuning the threshold on the original data should
match SMOTE's balanced accuracy.

## Premises

- One row is one client. The rows cover one period, so there is no time order
  to respect between clients.
- 22% of the clients default. This is a moderate imbalance. A secondary check
  repeats the comparison at 5%.
- SMOTE changes the class balance and also moves the predicted probabilities.
  Judging it only at the 0.5 threshold mixes the two effects.
- SMOTE is fitted inside each training fold. Test folds are never resampled.

## Baseline & Current State

- **Floor:** `DummyClassifier(strategy="prior")`. Its AP is the default rate.
- **Baseline:** the same model on the original data, with the decision
  threshold chosen inside the training fold.

## Success Metrics & Goals

**Primary endpoint.** Gap in AP, SMOTE minus baseline, for
HistGradientBoosting, on out-of-fold predictions, as the mean of five repeats.

**Decision rule**, on the paired 95% interval of that gap:

| Interval | Verdict |
|---|---|
| Entirely above +0.01 | Hypothesis supported |
| Entirely below +0.01 | Hypothesis refuted |
| Contains +0.01 | Inconclusive |

**Secondary metrics.** They describe the result and cannot change the verdict:
ROC AUC, Brier score, mean predicted probability against the observed default
rate, and balanced accuracy at the 0.5 threshold and at the tuned one.

There are no online metrics. Nothing here is deployed.

## Experiment Stories

1. As a data scientist, I want the file checked against a recorded SHA-256, so
   that everybody works on the same table.
2. As a data scientist, I want exact duplicates removed before the split, so
   that a copy cannot sit in both train and test.
3. As a reviewer, I want sensitive attributes kept out of the features, so that
   the example does not teach a harmful practice.
4. As a data scientist, I want a prior dummy on the same folds, so that every
   score has a floor.
5. As a data scientist, I want SMOTE and the baseline on the same folds and
   seeds, so that the gap is paired.
6. As a data scientist, I want random oversampling as an ablation, so that I
   can separate synthetic points from plain rebalancing.
7. As a data scientist, I want logistic regression next to
   HistGradientBoosting, so that the result does not hang on one model family.
8. As a practitioner, I want balanced accuracy at 0.5 and at a tuned threshold,
   so that I can see whether SMOTE does more than move the threshold.
9. As a risk analyst, I want the calibration of each arm, so that I know
   whether a predicted 30% means 30%.
10. As a reviewer, I want the comparison repeated at a 5% default rate, so that
    "the imbalance was too mild" can be checked.
11. As a reviewer, I want the gap by sex and by credit limit, so that an
    average does not hide a group.
12. As a reader, I want a summary that prints without training, so that I can
    check the numbers in seconds.

## Data Sources & Target Definition

- **Source:** UCI Machine Learning Repository, dataset 350, CC BY 4.0.
  <https://doi.org/10.24432/C55S3H>
- **Target:** `default payment next month`, 1 when the client defaulted.
- **Features:** credit limit, six repayment statuses, six bill amounts and six
  payment amounts: 19 columns.
- **Not features:** `ID`, `SEX`, `EDUCATION`, `MARRIAGE` and `AGE`. `SEX` is
  used only for the slice check.

## Validation Strategy

- Drop exact duplicates, ignoring `ID`.
- `StratifiedKFold`, 5 folds, repeated with seeds 42 to 46.
- Threshold: hold out 20% of each training fold, fit on the rest, and take the
  threshold with the best balanced accuracy on the holdout. Then refit on the
  whole training fold. Every arm gets the same treatment, and resampling
  touches only the part used for fitting.
- Interval: bootstrap over clients, 2000 resamples, seed 42, percentile method.
  The same draws serve every arm and repeat. Models are not refitted, so the
  interval does not cover training variation. The spread across repeats is
  reported for that.

Checkpoints: data audit, dummy floor, paired gap, calibration and threshold,
sensitivity and slices, verdict.

## Implementation Decisions

- HistGradientBoosting with library defaults and `early_stopping=False`.
  Logistic regression with library defaults. No hyperparameter search.
- Every arm standardizes the features on the training fold first, because
  SMOTE uses distances.
- SMOTE with 5 neighbours, balancing to 1:1. Random oversampling to 1:1.
- 5% check: drop defaulters at random, per repeat, until 5% remain. Then run
  the baseline and SMOTE with HistGradientBoosting.
- The scripts hold the canonical run. The notebooks read its aggregates.

## Risks, Constraints & Caveats

- Repayment status is an ordered code. SMOTE creates values between codes.
- The status codes -2 and 0 are not described in the source documentation. They
  are kept as published.
- One bank, one country, 2005. The result does not extend to other data.
- One dataset cannot settle whether SMOTE works in general.
- The table describes people. Outputs hold aggregates only.

## Further Notes

Earlier work that shaped the prediction, read as abstracts and search excerpts,
not in full:

- Elor and Averbuch-Elor (2022), To SMOTE, or not to SMOTE?
  <https://arxiv.org/abs/2201.08528>
- van den Goorbergh et al. (2022), The harm of class imbalance corrections for
  risk prediction models. <https://pmc.ncbi.nlm.nih.gov/articles/PMC9382395>
- A counterpoint that reports gains for some models: Do we need rebalancing
  strategies? <https://arxiv.org/abs/2402.03819>
