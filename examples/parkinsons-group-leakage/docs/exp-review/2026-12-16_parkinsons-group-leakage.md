# Exp-review: Parkinson's subject leakage

Reviewed the scripts in `examples/parkinsons-group-leakage/`, not a notebook.
The contract asked for a Docker run whose last frame is a terminal summary.
That is a deliberate departure from `/let-it-rip`'s usual notebook, recorded
in the experiment doc. The checks below are the same ones `/exp-review` would
apply to a notebook.

## Executive Summary

The honest protocol is fit to run: seeds are fixed, the scaler sits inside the
training fold, `id` is not a feature, versions are pinned, and the honest
split is asserted to be subject-disjoint. The naive protocol is a negative
control. Its scores are not a result to carry forward as disease
discrimination. The summary path does not retrain and does not read the
recordings.

## Standards Findings

- The repository has no `GLOSSARY.md`. Names follow the contract: naive,
  honest, subject, recording, gap.
- The implementation is three scripts plus a loader, with types on the public
  functions and the heavy imports kept inside `train` so `--summary-only`
  stays on the standard library.
- A notebook would have matched `/let-it-rip` more literally. The scripts are
  the right shape for `make run` and for the 80-column recording. No change
  requested.

## Critical Issues (Blockers)

None for the honest protocol.

Checked:

- **Reproducibility.** Seeds 42..51 on both splitters. Bootstrap generator
  seed 42. `early_stopping=False` so a fold does not draw an inner validation
  set. `OMP_NUM_THREADS=1` (and the related BLAS variables) in the image and
  the Makefile. Requirements are exact pins, including the install closure.
- **Scaler leakage.** `StandardScaler` is a pipeline step fit on the training
  indices only. HistGradientBoosting is not scaled. The nearest-neighbour
  check fits its own scaler on the training fold.
- **Target leakage.** Features are the published acoustic measurements plus
  gender. `class` is the label. `id` is dropped. A code assertion rejects a
  file whose shape or duplicate row is not the published one.
- **Group leakage.** The honest loop aborts if any subject appears on both
  sides, and aborts if the two subject-37 copies land in different folds.
  The mechanism check aborts if the honest same-subject neighbour rate is
  not zero.
- **Secrets and PII.** No credentials. The scripts do not print recording
  rows, names, or free text. `id` values are not dumped. Subject 37 is named
  only as the published duplicate key.
- **Split coverage.** Each repeat aborts if any row is missing from the test
  folds.

## Refactoring & Quality Suggestions

- The subject bootstrap is a Python loop over 2000 draws. At 756 rows that
  is the right tool. It does not need a distributed runtime.
- Fast ROC AUC and balanced accuracy are checked against scikit-learn before
  training and again on the real out-of-fold scores. Keep that check. It is
  the reason the bootstrap is allowed to leave the library call.
- `--summary-only` is the recording path. The width test subprocesses it, so
  a formatting regression fails without a refit.

## Approval Status

**Approved to Proceed** for the honest protocol and for publishing the gap
as a leakage measurement.

The naive scores stay in the table as the negative control `/data-audit`
rejected. They are not approved as an estimate of diagnostic performance.
