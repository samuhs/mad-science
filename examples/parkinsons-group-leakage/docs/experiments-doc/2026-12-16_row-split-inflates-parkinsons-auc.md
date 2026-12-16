# Row-wise splits inflate Parkinson's voice AUC

Confirmed understanding from `/hypothesys`, written up by `/to-doc`. No further
interview. This file is the contract the rest of the example is scored against.

## Hypothesis

On the UCI Parkinson's Disease Classification voice table, a recording-level
random split inflates discrimination (ROC AUC and balanced accuracy) because
takes from the same subject land in both train and test. The model can
recognize the person. An entity-disjoint split removes that channel. The
inflation is large enough to matter: the paired 95% interval on the
HistGradientBoosting ROC AUC gap (naive minus honest) lies entirely above
+0.02.

This is a claim about the evaluation protocol. It is not a claim that the
fitted model diagnoses Parkinson's disease.

## Premises

- Each subject contributes three sustained-/a/ recordings, and the disease
  label is constant inside a subject. The prediction unit that matches a new
  patient is the subject, not the row.
- Acoustic features of two takes from one person are closer to each other than
  takes from two people. A nearest-neighbour check can show that directly.
- `id` is a group key. It is not a legal feature. Using it would be a second
  leakage path.
- The published table contains one exact duplicate row (subject 37). It is
  kept. Both copies belong to subject 37.
- No hyperparameter search. Both protocols use the same models, the same
  seeds, and the same metrics. The only planned difference is the splitter.
- A prior (most-frequent) dummy is the floor. A model that cannot beat it
  under the honest split has not demonstrated disease signal.

## Baseline & Current State

There is no production model. The baseline is methodological.

- **Trivial floor:** `DummyClassifier(strategy="prior")` on the same out-of-fold
  splits as the real models. Expected ROC AUC is about 0.5.
- **Naive protocol (the practice under test):** `StratifiedKFold`, 5 folds,
  shuffle, seeds 42 through 51, stratified on the recording label.
- **Honest protocol (the contract):** `StratifiedGroupKFold`, 5 folds, shuffle,
  same seeds, grouped by `id`.

The quantity the naive protocol has to beat is not a leaderboard number. It
has to beat the honest protocol by a pre-registered margin, in the direction
of inflation.

## Success Metrics & Goals

Primary endpoint: HistGradientBoosting ROC AUC, out-of-fold, mean of the ten
repeats. Gap = naive minus honest.

Secondary: logistic regression ROC AUC gap; balanced accuracy for both models
and the dummy. Balanced accuracy uses the default 0.5 decision threshold on
`predict`.

- **Offline metrics:** ROC AUC and balanced accuracy. Both are insensitive to
  the 564:192 class imbalance in a way that raw accuracy is not. Accuracy is
  not a goal metric.
- **Online / business metrics:** none. There is no deployment, no clinic, and
  no decision threshold tied to harm. Inventing a business metric would pretend
  this is a product.

**Minimum meaningful gain.** The HGB ROC AUC gap is meaningful only if its
paired subject-bootstrap 95% interval lies entirely above +0.02. A gap whose
interval includes values below +0.02 is not large enough to carry the claim,
even if it excludes zero.

**Falsification.** The hypothesis is refuted if any of these hold:

- the HGB ROC AUC gap interval includes 0 or is entirely negative;
- the HGB ROC AUC gap is not strictly positive in every one of the ten repeats;
- the honest nearest-neighbour same-subject rate is not 0 (the split failed);
- the dummy ROC AUC is far from 0.5, which would mean the metric or the prior
  is mis-wired.

**Uncertainty.** 95% intervals are a subject bootstrap, 2000 resamples, seed
42, percentile method `linear`. Each draw resamples subjects with replacement.
The statistic inside a draw is the mean of the ten repeat scores on that
draw's recordings (a subject's recordings are repeated as many times as the
subject was drawn). The same draws are used for every model and both
protocols. The gap interval is the percentile interval of the paired
differences, not a difference of the two intervals. The interval does not
retrain the models. It is the sampling variability of the fixed out-of-fold
predictions across subjects.

## Experiment Stories

1. As a reviewer, I want the raw UCI zip checked against a recorded SHA-256
   before any row is read, so that a changed archive cannot silently change
   the result.
2. As a reviewer, I want the inner RAR extracted with `unar` or `7z` and the
   CSV read with `header=1`, so that the feature-family banner is not treated
   as a sample.
3. As a data auditor, I want row counts, subject counts, the class balance,
   and the subject-37 duplicate checked in code, so that a wrong file fails
   before modeling.
4. As a data auditor, I want `id` excluded from the feature matrix, so that
   the model cannot split on the subject key.
5. As a data auditor, I want a row-wise stratified split scored for subject
   overlap, so that the leakage is a measured failure and not a hunch.
6. As a data auditor, I want the subject-disjoint split checked for zero
   subject overlap, including the duplicate pair, so that "honest" is an
   invariant and not a label.
7. As a data scientist, I want a prior dummy on both protocols, so that every
   later score has a floor from `/data-audit`.
8. As a data scientist, I want logistic regression with the scaler fit inside
   the training fold only, so that a preprocessing leak is not mistaken for
   disease signal.
9. As a data scientist, I want one unscaled histogram gradient boosting model
   with early stopping off, so that the result is not a tuned leaderboard entry.
10. As a data scientist, I want both protocols repeated on seeds 42 through 51,
    so that one lucky fold assignment cannot carry the gap.
11. As a data scientist, I want ROC AUC and balanced accuracy averaged over
    those repeats, so that the point estimate matches the contract.
12. As a statistician, I want a subject bootstrap that reuses draws across
    protocols, so that the gap interval is paired.
13. As a statistician, I want the gap's lower end compared with +0.02, so that
    the minimum meaningful gain is applied as written and not after the fact.
14. As a reviewer, I want the fraction of test recordings whose nearest
    training neighbour is the same subject, under both protocols, so that the
    inflation has a mechanism and not only a delta.
15. As a reviewer, I want the same comparison inside women and inside men, so
    that one sex cannot be the entire effect.
16. As a reader, I want the terminal summary to say the HGB gap and then the
    sentence that `/data-audit` blocked the row split, in 80 columns and
    without depending on color.

## Data Sources & Target Definition

**Source.** UCI Machine Learning Repository, Parkinson's Disease Classification,
id 470, DOI 10.24432/C5MS4X. The zip member is `pd_speech_features.rar`. The
table is `pd_speech_features.csv`, read with `header=1`. 756 recordings, 252
subjects, 755 columns of which `id` and `class` are not features (753
features, including `gender`).

**Target.** `class = 1` if the source study labeled the subject as Parkinson's
disease, `class = 0` if the subject was a healthy control. The label is
constant across the three recordings of a subject. It is the study's clinical
label, not a label derived from the acoustic features in this table.

**Cohort check (subject level).** Gender code 0 matches the paper's women
(81 with PD, 41 healthy) and gender code 1 matches the men (107 with PD, 23
healthy). Those counts are how this example names the codes. They are not a
new sex adjudication.

## Validation Strategy

One evaluation, two protocols, same rows.

- Unit of splitting for the contract: the subject (`id`).
- Honest splitter: `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=seed)`
  for each seed in 42..51. There is no `RepeatedStratifiedGroupKFold`; the
  loop is the repeat.
- Naive splitter, retained only as a negative control: `StratifiedKFold` with
  the same arguments, ignoring `id`.
- Every recording is scored out of fold exactly once per repeat. Metrics are
  computed on that full out-of-fold vector, then averaged across repeats.
- No held-out external hospital, no time index, no embargo. Temporal lookahead
  does not apply. The absence of an external cohort is a limit on what the
  honest number can mean (see caveats), not a license to use a leaky split.

Checkpoints, in order: schema and duplicate checks, overlap audit, dummy
floor, the two model protocols, the nearest-neighbour mechanism, the
bootstrap, then `/eval-rigor`.

## Implementation Decisions

- Scripts, not a notebook. `/let-it-rip` usually writes a notebook. This
  example's deliverable is a Docker run whose last frame is a terminal
  summary that can be screen-recorded. The science rules (expectation first,
  scaler inside the fold, fixed seeds, pinned versions) are unchanged.
- Python 3.13. Direct pins: numpy 2.5.5, scipy 1.18.1, pandas 3.1.2,
  scikit-learn 1.10.0. The install closure is pinned in `requirements.txt`.
- Logistic regression: L2 (`l1_ratio=0`, `alpha=1.0`, the scikit-learn 1.10
  replacement for `C=1`), `lbfgs`, `max_iter=5000`, inside a `Pipeline` with
  `StandardScaler`. A failure to converge is an error, not a warning. `C` is
  not passed: in 1.10 it warns on every fit.
- HistGradientBoosting: library defaults except `early_stopping=False` and a
  fixed `random_state`. Early stopping is off so a fold does not spend rows
  on an inner validation slice.
- Dummy: `strategy="prior"`.
- `id` is dropped before `fit`. `gender` stays. It is known at prediction time
  and it is not the subject key.
- The duplicate row is not dropped.
- Nearest neighbours use Euclidean distance on features standardized with a
  scaler fit on the training fold only. One neighbour. Ties take the neighbour
  scikit-learn returns.
- Bootstrap weights are integer subject multiplicities. The implementation is
  checked against `roc_auc_score`, `balanced_accuracy_score`, and
  `brier_score_loss` before any model is fit, and the out-of-fold ROC AUC is
  checked again against scikit-learn.
- Aggregate outputs only: `results/summary.csv`, `results/summary.json`,
  `results/mechanism_check.csv`. No per-recording predictions are written.
- The summary is plain text, 80 columns, and does not use color as a signal.
  `--summary-only` reprints it from the saved aggregates.

## Risks, Constraints & Caveats

- **Not a diagnosis.** Nothing here should be used to screen, confirm, or
  rule out Parkinson's disease.
- **No external cohort.** Even the honest AUC is performance on reshuffles of
  this one study. The feature definitions were published with the study. A
  subject-disjoint split closes leakage across rows. It does not by itself
  prove performance on patients recorded elsewhere.
- **Class imbalance.** 188 of 252 subjects are labeled PD. The prior dummy
  exists so a high accuracy cannot be mistaken for skill. We do not report
  accuracy.
- **Threshold.** Balanced accuracy uses 0.5 on the predicted label. No
  threshold was tuned. A tuned threshold would be a second analysis and is
  out of scope.
- **Bootstrap scope.** The interval treats out-of-fold predictions as fixed.
  It does not repeat training inside each resample. Split-to-split stability
  is reported separately by the ten repeat gaps.
- **Duplicate row.** Keeping subject 37's duplicate slightly over-weights that
  take. Dropping it would be a silent edit of the published file. The group
  split keeps both copies on the same side.
- **Compute.** The table is small (756 x 753). The cost is the repeated fits,
  on the order of a few minutes in the pinned image, not a cluster job.
- **Privacy.** The file has no names, contact details, or account identifiers.
  `id` is still a person key inside the file and must not be a feature and
  must not be printed as a row dump.

## Further Notes

Expectation, written here before trusting the run:

- Honest same-subject nearest-neighbour rate = 0.
- Naive same-subject nearest-neighbour rate well above 0.
- HGB and logistic ROC AUC both higher on the naive split than on the honest
  split, gap positive in all ten repeats.
- HGB ROC AUC gap interval entirely above +0.02.
- Dummy ROC AUC near 0.5 on both protocols.

Verification is the Docker run recorded in `results/` and in the example
README. If a figure disagrees with an expectation, the expectation stands and
the verdict changes. Thresholds do not move.

The pinned image (Python 3.13.18, scikit-learn 1.10.0) met every expectation:

- Honest same-subject nearest-neighbour rate was 0. Naive was 60.3%.
- HGB ROC AUC gap was +0.073, interval [+0.051, +0.097], above +0.02, and
  positive in all ten repeats (smallest repeat gap +0.057).
- Logistic regression ROC AUC gap was +0.080, interval [+0.058, +0.104],
  positive in all ten repeats.
- Dummy ROC AUC was 0.496 (naive) and 0.491 (honest). Balanced accuracy was
  0.500 on both. That is the floor, not disease signal.

`/eval-rigor` records the verdict: hypothesis supported for the split claim.

Citation for the recordings and the cohort counts: Sakar et al., Applied Soft
Computing 74 (2019) 255–263, doi:10.1016/j.asoc.2018.10.022. Dataset: UCI
10.24432/C5MS4X, CC BY 4.0.
