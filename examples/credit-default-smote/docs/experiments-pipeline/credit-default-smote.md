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
**Status**: completed
**Blocked by**: none
**Result**: Hashes match. 30,000 rows, 35 duplicates dropped, 29,965 clients kept.

#### Experiment 2

**title**: Data audit
**Goals**: Schema, target rate, sensitive fields, fold overlap and target leakage. `/data-audit` ends in `Go` or `Fix-before-modeling`.
**Status**: completed
**Blocked by**: E1
**Result**: `Go`. No shared rows across folds. Strongest single feature `PAY_0`, ROC AUC 0.690.

#### Experiment 3

**title**: Prior dummy
**Goals**: AP and ROC AUC of the dummy on the locked folds.
**Status**: completed
**Blocked by**: E2
**Result**: AP 0.221, ROC AUC 0.500.

### Experiment Stage 2

Compare SMOTE with the baseline on the same folds.

#### Phase 2

Fits. Experiments 4 and 5 can run in parallel.

#### Experiment 4

**title**: HistGradientBoosting: baseline, SMOTE, random oversampling
**Goals**: Primary endpoint: AP gap, SMOTE minus baseline, with its paired 95% interval against +0.01.
**Status**: completed
**Blocked by**: E3
**Result**: AP 0.553 baseline, 0.537 SMOTE. Gap -0.015 [-0.019, -0.011], below +0.01. Random oversampling +0.001 [-0.001, +0.003].

#### Experiment 5

**title**: Logistic regression: the same three arms
**Goals**: AP gap with its interval. Secondary.
**Status**: completed
**Blocked by**: E3
**Result**: AP gap -0.002 [-0.003, -0.001] for SMOTE. ROC AUC gap +0.002 [+0.001, +0.003].

#### Phase 3

What SMOTE changes, if not the ranking.

#### Experiment 6

**title**: Threshold and calibration
**Goals**: Balanced accuracy at 0.5 and at the tuned threshold. Brier score and mean predicted probability against the default rate.
**Status**: completed
**Blocked by**: E4, E5
**Result**: SMOTE gains 0.041 in balanced accuracy at 0.5 and loses 0.010 with a tuned threshold. Mean predicted risk 35.6% against 22.1% observed.

### Experiment Stage 3

Try to break the result.

#### Phase 4

Experiments 7 and 8 can run in parallel.

#### Experiment 7

**title**: 5% default rate
**Goals**: AP gap at 5% prevalence, HistGradientBoosting.
**Status**: completed
**Blocked by**: E4
**Result**: AP gap -0.027 [-0.035, -0.018].

#### Experiment 8

**title**: Slices
**Goals**: AP gap by sex and by credit limit tertile.
**Status**: completed
**Blocked by**: E4
**Result**: The gap is negative for both sexes and in every credit limit tertile, from -0.016 to -0.012.

#### Phase 5

Decide with the rule in the contract.

#### Experiment 9

**title**: `/exp-review` and `/eval-rigor`
**Goals**: Reviewed notebooks, and a verdict from the decision rule.
**Status**: completed
**Blocked by**: E6, E7, E8
**Result**: `/exp-review` found no blockers and its fixes were applied. `/eval-rigor`: Hypothesis Refuted.
