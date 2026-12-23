# Pipeline: SMOTE on credit default

Source contract: `docs/experiments-doc/2026-12-23_smote-improves-credit-default.md`.

The verdict depends only on the primary endpoint in Experiment 4.

### Experiment Stage 1

Lock the table and the floor before any real model.

#### Phase 1

Data.

#### Experiment 1

**title**: Verify and load the UCI file
**Goals**: SHA-256 of the zip and the XLS match the pins. 30,000 rows, unique `ID`, no missing values. Exact duplicates dropped.
**Status**: not-implemented
**Blocked by**: none

#### Experiment 2

**title**: Data audit
**Goals**: Schema, target rate, sensitive fields, fold overlap and target leakage. `/data-audit` ends in `Go` or `Fix-before-modeling`.
**Status**: not-implemented
**Blocked by**: Experiment 1

#### Experiment 3

**title**: Prior dummy
**Goals**: AP and ROC AUC of the dummy on the locked folds.
**Status**: not-implemented
**Blocked by**: Experiment 2

### Experiment Stage 2

Compare SMOTE with the baseline on the same folds.

#### Phase 2

Fits. Experiments 4 and 5 can run in parallel.

#### Experiment 4

**title**: HistGradientBoosting: baseline, SMOTE, random oversampling
**Goals**: Primary endpoint: AP gap, SMOTE minus baseline, with its paired 95% interval against +0.01.
**Status**: not-implemented
**Blocked by**: Experiment 3

#### Experiment 5

**title**: Logistic regression: the same three arms
**Goals**: AP gap with its interval. Secondary.
**Status**: not-implemented
**Blocked by**: Experiment 3

#### Phase 3

What SMOTE changes, if not the ranking.

#### Experiment 6

**title**: Threshold and calibration
**Goals**: Balanced accuracy at 0.5 and at the tuned threshold. Brier score and mean predicted probability against the default rate.
**Status**: not-implemented
**Blocked by**: Experiment 4, Experiment 5

### Experiment Stage 3

Try to break the result.

#### Phase 4

Experiments 7 and 8 can run in parallel.

#### Experiment 7

**title**: 5% default rate
**Goals**: AP gap at 5% prevalence, HistGradientBoosting.
**Status**: not-implemented
**Blocked by**: Experiment 4

#### Experiment 8

**title**: Slices
**Goals**: AP gap by sex and by credit limit tertile.
**Status**: not-implemented
**Blocked by**: Experiment 4

#### Phase 5

Decide with the rule in the contract.

#### Experiment 9

**title**: `/exp-review` and `/eval-rigor`
**Goals**: Reviewed notebooks, and a verdict from the decision rule.
**Status**: not-implemented
**Blocked by**: Experiment 6, Experiment 7, Experiment 8
