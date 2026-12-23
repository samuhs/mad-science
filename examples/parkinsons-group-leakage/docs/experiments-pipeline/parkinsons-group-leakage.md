# Pipeline: Parkinson's subject leakage

Source contract: `docs/experiments-doc/2026-12-16_row-split-inflates-parkinsons-auc.md`.

The naive split is a negative control. It is not a candidate to ship. The
honest split is the only protocol that can support the claim, and only the
methodological claim in the contract.

### Experiment Stage 1

Lock the table and refuse a leaky split before any model score is trusted.

#### Phase 1

Fetch the archive, check it, and read the contract's target.

#### Experiment 1

**title**: Verify and extract the UCI archive
**Goals**: SHA-256 of the zip and the inner RAR match the pins. CSV reads with `header=1` to 756 x 755. Subject 37's duplicate is still present.
**Status**: completed
**Blocked by**: none
**Result**: Zip and inner RAR hashes matched the pins. The CSV is 756 by 755. Subject 37's duplicate row is present and was kept.

#### Experiment 2

**title**: Schema, cohort, and PII gate
**Goals**: 252 subjects, three rows each, class constant within subject, no missing values, `id` not a feature, no direct identifiers in the columns.
**Status**: completed
**Blocked by**: Experiment 1
**Result**: 252 subjects, three recordings each, class constant within subject, no missing values. 753 features after dropping `id` and `class`. Cohort counts match the paper's sex split. No direct identifiers.

#### Phase 2

Score the split itself, then put a dummy on it.

#### Experiment 3

**title**: Subject overlap of the row split versus the group split
**Goals**: Fraction of test recordings whose subject also appears in train. Honest rate must be 0. The duplicate pair must not be separated by the honest split.
**Status**: completed
**Blocked by**: Experiment 2
**Result**: Under the row split, 96.5% of test recordings had their subject in train, and the subject-37 duplicate pair landed in different folds in 8 of 10 repeats. Under the group split the overlap was 0 and the duplicate pair stayed together. `/data-audit` verdict: Fix-before-modeling for the row split.

#### Experiment 4

**title**: Prior dummy on both protocols
**Goals**: ROC AUC and balanced accuracy of `DummyClassifier(strategy="prior")` on the locked repeats. This is the floor from `/data-audit`.
**Status**: completed
**Blocked by**: Experiment 3
**Result**: Balanced accuracy 0.500 on both protocols. ROC AUC 0.496 naive and 0.491 honest. The floor is in place.

### Experiment Stage 2

Quantify the inflation and name the mechanism. Same models, same seeds, splitter only.

#### Phase 3

Fit the pre-registered models.

#### Experiment 5

**title**: Logistic regression, scaler inside the fold
**Goals**: ROC AUC and balanced accuracy, naive and honest, plus the paired gap and its 95% interval.
**Status**: completed
**Blocked by**: Experiment 4
**Result**: ROC AUC 0.875 [0.843, 0.907] naive versus 0.795 [0.746, 0.843] honest. Gap +0.080 [+0.058, +0.104], positive in 10/10 repeats. Balanced accuracy 0.780 versus 0.710.

#### Experiment 6

**title**: HistGradientBoosting, early stopping off
**Goals**: Primary endpoint. Mean ROC AUC gap, interval above +0.02, gap sign in each of the ten repeats. Balanced accuracy reported alongside.
**Status**: completed
**Blocked by**: Experiment 4
**Result**: ROC AUC 0.958 [0.941, 0.973] naive versus 0.885 [0.847, 0.919] honest. Gap +0.073 [+0.051, +0.097], entirely above +0.02, positive in 10/10 repeats. Balanced accuracy 0.832 versus 0.740.

Experiments 5 and 6 do not depend on each other. They share the folds so the comparison stays paired.

#### Phase 4

Mechanism, not another model.

#### Experiment 7

**title**: Same-subject nearest training neighbour
**Goals**: Percent of test recordings whose nearest standardized training neighbour has the same `id`. Honest must be 0. Naive must be higher.
**Status**: completed
**Blocked by**: Experiment 3
**Result**: 60.3% of naive test recordings had a same-subject nearest training neighbour. Honest was 0.0%.

### Experiment Stage 3

Apply the pre-registered rule. Do not move the +0.02 bar.

#### Phase 5

#### Experiment 8

**title**: Subject bootstrap and slice check
**Goals**: Paired 95% intervals, one-sided bootstrap p-values, ROC AUC inside women and inside men, false-positive and false-negative rates. No per-recording dump.
**Status**: completed
**Blocked by**: Experiment 5, Experiment 6, Experiment 7
**Result**: No paired HGB or logistic ROC AUC draw out of 2000 had a gap at or below 0 (one-sided p = 1/2001). The HGB gap stayed positive inside women (+0.063) and inside men (+0.096), in every repeat. Honest HGB false-positive rate was 0.477 against 0.315 on the row split.

#### Experiment 9

**title**: `/eval-rigor` verdict
**Goals**: Supported, inconclusive, or refuted, using the falsification rule in the contract.
**Status**: completed
**Blocked by**: Experiment 8
**Result**: Hypothesis supported. The row split inflates AUC by more than the pre-registered +0.02. This is not a diagnostic claim.

### Experiment Stage 4

Make the notebook charts carry the evidence. No refit of the canonical run, no new metric, no change to the +0.02 bar.

#### Phase 6

#### Experiment 10

**title**: Rework the notebook charts with `/data-science-charts`
**Goals**: Every chart in `notebooks/` meets the skill's *Done when* list. The primary result (naive and honest scores, and the paired gap with its 95% interval against +0.02) is readable from a chart in notebook 03. All printed numbers stay equal to the committed ones, and `results/` is unchanged.
**Status**: completed
**Blocked by**: Experiment 9
**Result**: Notebook 03 now has a chart of the primary result: naive and honest ROC AUC per model, and the paired gap with its 95% interval against +0.02 (HGB +0.073 [+0.051, +0.097]). The repeat-gap bars became dots on one shared axis. The two-bar charts in notebooks 01 and 02 became dots per fold and per repeat: naive subject overlap was 90.1% to 100.0% in the 50 folds, and the naive same-subject neighbour rate was 57.7% to 63.8% in the ten repeats. The neighbour chart in notebook 03 repeated the one in notebook 02 and was dropped. All expectations matched. Previously printed numbers and `results/` are unchanged.
