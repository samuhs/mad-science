# Data audit: UCI Parkinson's voice recordings

Gate before trusting any model score. Contract:
`docs/experiments-doc/2026-12-16_row-split-inflates-parkinsons-auc.md`.
Pipeline: `docs/experiments-pipeline/parkinsons-group-leakage.md`.

Raw rows were not edited. The duplicate stays.

## 1. Context Summary

- **Source.** UCI Parkinson's Disease Classification, DOI 10.24432/C5MS4X,
  CC BY 4.0. Zip SHA-256
  `f161da296e4d6adbf8cc2f5d78c9b9c924f7dcd290b6f4c27424841df644e991`.
  Inner RAR SHA-256
  `0bd6e8a6d92bc537a91bf650b020098d1010feef61c7c888e0be7bb984f4b4e3`.
- **Shape.** 756 recordings, 755 columns, read with `header=1`. 252 subjects,
  exactly three recordings each. 753 model features after dropping `id` and
  `class`.
- **Target.** `class` 1 = Parkinson's label in the source study (564
  recordings, 188 subjects), `class` 0 = healthy control (192 recordings, 64
  subjects). The label does not vary inside a subject.
- **Split under review.** A recording-level `StratifiedKFold` (the naive
  default) versus the contracted `StratifiedGroupKFold` on `id`.
- **Goal metrics.** ROC AUC (primary) and balanced accuracy. Floor: dummy
  prior.

## 2. Schema, Quality & PII Findings

- Columns match the published header: `id`, `gender`, acoustic features,
  `class`. No duplicate column names. No missing values. No constant check
  failed the loader; zero-variance columns, if a fold produces one, are
  handled by `StandardScaler` (scale replaced by 1).
- **Duplicate.** One extra exact copy of a row. Both copies are subject 37,
  class 1. The subject still has three rows, like every other subject. The
  copy is kept and grouped with subject 37. Under the row split those two
  copies fell in different folds in 8 of 10 repeats. Under the group split
  they stayed together in every repeat.
- **Class balance.** 564 / 756 recordings are class 1 (about 0.746). A
  majority classifier looks strong on accuracy and useless on balanced
  accuracy. Accuracy is not used.
- **Cohort.** Subject-level counts match Sakar et al. 2019: women (gender 0)
  81 PD and 41 healthy; men (gender 1) 107 PD and 23 healthy. That match is
  how the codes are named. It is not a new chart review.
- **PII.** No names, emails, phone numbers, addresses, or free-text notes.
  `id` is a dataset subject index and a quasi-identifier for splitting. It
  is not a feature and it is not printed as a row. No raw identifier appears
  in `results/`.

## 3. Split Integrity & Leakage Findings

| Check | Row `StratifiedKFold` | Subject `StratifiedGroupKFold` |
|---|---|---|
| Strategy matches repeated entities | Fail. Subjects repeat across rows, so the split must be entity-disjoint. | Pass. Groups are `id`. |
| Shared subject ids across train and test | Fail. 96.5% of test recordings had their subject in train. | Pass. Measured rate 0. The run aborts otherwise. |
| Exact duplicate on opposite sides | Fail in 8 of 10 repeats. | Pass. Both subject-37 copies stay in one fold. |
| Target leakage in features | Pass. Features are acoustic measures of the take, plus gender. `class` is not copied into `X`. | Pass. Same matrix. |
| `id` used as a feature | Pass. Dropped. | Pass. Dropped. |
| Temporal lookahead | Not applicable. No timestamp. | Not applicable. |
| Label shift across folds | Stratified on the recording label. | Stratified on the label while keeping subjects intact. |

Across the ten naive repeats, 96.5% of test recordings belonged to a subject
who also had a recording in train. The honest rate was 0. That is the blocker.

Distribution of the target is the study's case mix, not a population
prevalence. Gender slices are reported in the eval-rigor note so a single
sex cannot hide inside the average.

## 4. Mandatory Dummy Baseline Results

`DummyClassifier(strategy="prior")`, same ten repeats, same folds, same
metrics as the real models.

| Protocol | ROC AUC | Balanced accuracy |
|---|---|---|
| Naive row split | 0.496 [0.483, 0.510] | 0.500 [0.500, 0.500] |
| Honest subject split | 0.491 [0.466, 0.516] | 0.500 [0.500, 0.500] |

That is the floor `/let-it-rip` has to beat under the honest split. The prior
predicts the majority class, so balanced accuracy sits on 0.5 when every fold
is majority-PD. ROC AUC of a near-constant score sits on 0.5. Small departures
from 0.5 in the pooled out-of-fold prior are fold-to-fold changes in the
training base rate, not disease signal.

## 5. Gate Verdict

**Fix-before-modeling**

Blocker: a recording-level random split puts the same subject in train and
test. `/data-audit` requires an entity-disjoint split when entities repeat
across rows. The contracted fix is `StratifiedGroupKFold` on `id`, which this
audit measured at zero subject overlap.

Do not read a naive AUC as evidence about Parkinson's disease. The naive
protocol is retained later only as a negative control, to measure how large
the blocked mistake is. The honest protocol is the one allowed through the
gate, and even that number is not a diagnostic claim (no external cohort).
