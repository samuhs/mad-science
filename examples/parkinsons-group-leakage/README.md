# Parkinson's voice: a row split learns the person

A row-wise random split of the UCI Parkinson's Disease Classification
recordings puts the same subject in train and test, so a model can recognize
the voice instead of the disease. `/data-audit` is the gate that blocks that
split. An entity-disjoint split does not.

**This is a methodology demonstration. It is not a diagnostic tool, not a
medical device, and not evidence that any person has or does not have
Parkinson's disease.**

Article: [`docs/article/article.md`](docs/article/article.md).

## Run

Docker is the supported path. The image is Python 3.13 and installs `unar`
because the UCI download is a zip whose only member is a RAR.

```bash
docker build -t parkinsons-group-leakage .
docker run --rm parkinsons-group-leakage
```

The last thing printed is an 80-column summary (no color required). To write
the aggregate tables onto the host:

```bash
docker run --rm -v "$PWD/results:/app/results" parkinsons-group-leakage
```

`results/summary.csv` and `results/mechanism_check.csv` are the only data
files this folder commits. They hold metrics, not recordings. `data/` is
gitignored.

Reprint the summary without training:

```bash
python run_experiment.py --summary-only
```

Check that every summary line fits in 80 columns:

```bash
python -m unittest tests/test_summary_width.py
```

## Continuous integration

[`.github/workflows/examples.yml`](../../.github/workflows/examples.yml) runs
on pull requests and on pushes to `main` when `examples/**`, that workflow,
or its checker scripts change. The job's token is `contents: read`. It builds this image, then runs
`python run_experiment.py --summary-only` with `docker run --network none`,
`NO_COLOR=1`, and no TTY, so the job cannot download the UCI dataset.

The check rejects any line longer than 80 columns and any ANSI color code.
It reads `results/summary.csv` in the job and requires the printed ROC AUC
and balanced-accuracy figures to match that file (three decimal places).
`pytest` also runs `tests/test_summary_width.py`, which only reprints the
saved summary.

On a machine that already has Python 3.13, `unar` (or `7z`), and the pins in
`requirements.txt`: `make run` does the same steps.

## Notebooks: exploration -> experiment -> review -> promotion

The script is the final version. The notebooks are the phases before it:

`/hypothesys` -> `/to-doc` -> `/experiment-pipeline` -> `/let-it-rip` (notebooks) -> `/exp-review` -> `run_experiment.py`

| Notebook | Phase |
|---|---|
| [`notebooks/01_exploration.ipynb`](notebooks/01_exploration.ipynb) | Expectation, then the table. `/data-audit` ends at Fix-before-modeling (96.5% of naive test recordings have their subject in train). |
| [`notebooks/02_experiment.ipynb`](notebooks/02_experiment.ipynb) | Pre-registered contract, one-seed fits, nearest-neighbour check (60.3% vs 0.0%). The one-seed scores are not canonical. |
| [`notebooks/03_review_and_promotion.ipynb`](notebooks/03_review_and_promotion.ipynb) | Paired intervals from `results/summary.json`, `/exp-review` and `/eval-rigor` verdicts, and which code moved into the scripts. |

Re-execute all three inside Docker, including the UCI download:

```bash
make notebooks
```

That target is local. CI does not download the dataset and does not execute the notebooks. `tests/test_notebooks_no_raw_data.py` only scans the committed notebook JSON.

Notebook 02 uses seed 42 alone so the exploration stays short. Cite `results/summary.csv` (HGB ROC AUC 0.958 vs 0.885, gap +0.073; logistic regression gap +0.080). The last cell of notebook 03 prints those CSV metrics as one JSON object.

## What was measured

Ten repeats (seeds 42 through 51), each a 5-fold out-of-fold score.

| Protocol | Split |
|---|---|
| naive | `StratifiedKFold` on recordings |
| honest | `StratifiedGroupKFold` on subject `id` |

Scaling for logistic regression is fit on the training fold only.
HistGradientBoosting is unscaled. The dummy classifier uses the training
prior. The point estimate is the mean of the ten repeat scores. The 95%
interval is a subject bootstrap with 2000 resamples; the same draws are used
for both protocols, so the gap interval is paired. The gap is naive minus
honest.

The figures below are the Docker run committed in this folder (Python 3.13.18,
scikit-learn 1.10.0). `run_experiment.py` took 373 seconds. `results/summary.csv`
stores six decimal places. The summary rounds to three.

| Model | Metric | Naive | Honest | Gap (naive − honest) |
|---|---|---|---|---|
| HistGradientBoosting | ROC AUC | 0.958 [0.941, 0.973] | 0.885 [0.847, 0.919] | +0.073 [+0.051, +0.097] |
| HistGradientBoosting | Balanced accuracy | 0.832 [0.793, 0.870] | 0.740 [0.693, 0.787] | +0.092 [+0.070, +0.114] |
| Logistic regression | ROC AUC | 0.875 [0.843, 0.907] | 0.795 [0.746, 0.843] | +0.080 [+0.058, +0.104] |
| Logistic regression | Balanced accuracy | 0.780 [0.743, 0.817] | 0.710 [0.666, 0.756] | +0.071 [+0.051, +0.090] |
| Dummy prior | ROC AUC | 0.496 [0.483, 0.510] | 0.491 [0.466, 0.516] | +0.006 [−0.023, +0.036] |
| Dummy prior | Balanced accuracy | 0.500 | 0.500 | 0.000 |

`make run` ends on this block. Every line is at most 80 columns, and the
claims do not depend on color:

```text
Parkinson's voice: subject leakage inflates AUC
756 recordings, 252 subjects, 3 each. Mean of 10x5-fold.
95% CI: paired subject bootstrap, 2000 resamples.
naive = row split. honest = subject-disjoint split.

HistGradientBoosting ROC AUC
  naive   0.958  [0.941, 0.973]
  honest  0.885  [0.847, 0.919]
  gap    +0.073  [+0.051, +0.097]

Logistic regression ROC AUC
  naive   0.875  [0.843, 0.907]
  honest  0.795  [0.746, 0.843]
  gap    +0.080  [+0.058, +0.104]

Balanced accuracy
  HGB    naive 0.832   honest 0.740
  logreg naive 0.780   honest 0.710
  dummy  naive 0.500   honest 0.500

Same-subject nearest train neighbour
  naive  [############........]  60.3%
  honest [....................]   0.0%

AUC gap > 0 in repeats: HGB 10/10, logreg 10/10.
Blocked by /data-audit: recordings of the same subject appear in train and test.
```

The audit line is a single 80-character row, which is the limit the width
test enforces.

Same-subject nearest training neighbour (standardized features, same folds):
60.3% naive, 0.0% honest.

The honest rate is an invariant: a subject cannot sit on both sides of
`StratifiedGroupKFold`, so the nearest training neighbour is never that
subject. The naive rate is the mechanism. Many test recordings are closest to
another take from the same person.

One published duplicate row (subject 37, class 1) is kept and stays in that
subject's group.

## How this maps to the skills

| Artifact | Skill |
|---|---|
| [`docs/experiments-doc/2026-12-16_row-split-inflates-parkinsons-auc.md`](docs/experiments-doc/2026-12-16_row-split-inflates-parkinsons-auc.md) | `/hypothesys` outcome, written up by `/to-doc` |
| [`docs/experiments-pipeline/parkinsons-group-leakage.md`](docs/experiments-pipeline/parkinsons-group-leakage.md) | `/experiment-pipeline` |
| [`docs/data-audit/2026-12-16_parkinsons-voice.md`](docs/data-audit/2026-12-16_parkinsons-voice.md) | `/data-audit` |
| [`notebooks/`](notebooks/) | `/let-it-rip` exploration and experiment, then review |
| `download_data.py`, `protocols.py`, `run_experiment.py`, `mechanism_check.py` | Final version promoted from the notebooks |
| [`notebook_charts.py`](notebook_charts.py) and the charts in [`notebooks/`](notebooks/) | `/let-it-rip` with `/data-science-charts` |
| [`docs/exp-review/2026-12-16_parkinsons-group-leakage.md`](docs/exp-review/2026-12-16_parkinsons-group-leakage.md) | `/exp-review` |
| [`docs/exp-review/2026-12-23_notebook-charts.md`](docs/exp-review/2026-12-23_notebook-charts.md) | `/exp-review` of the charts |
| [`docs/eval-rigor/2026-12-16_parkinsons-group-leakage.md`](docs/eval-rigor/2026-12-16_parkinsons-group-leakage.md) | `/eval-rigor` |
| [`docs/article/article.md`](docs/article/article.md) | `/to-article` |

## Data and license

The recordings are not in this repository. `download_data.py` fetches the UCI
zip and checks SHA-256 before extracting. `dataset.py` checks the CSV hash on
every load.

| File | SHA-256 |
|---|---|
| UCI zip | `f161da296e4d6adbf8cc2f5d78c9b9c924f7dcd290b6f4c27424841df644e991` |
| Inner RAR | `0bd6e8a6d92bc537a91bf650b020098d1010feef61c7c888e0be7bb984f4b4e3` |
| Extracted CSV | `9495d1100beaa24005ea951d4b6588186091de4c21cc45009b027f38f699b8ab` |

The CSV is read with `header=1` (the first row is a feature-family banner).

**Dataset.** Sakar, C., Serbes, G., Gunduz, A., Nizam, H., and Sakar, B. (2018).
Parkinson's Disease Classification [Dataset]. UCI Machine Learning Repository.
<https://doi.org/10.24432/C5MS4X>. Licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No changes were
made to the raw table. This example only splits and scores it.

**Paper.** Sakar, C. O., Serbes, G., Gunduz, A., Tunc, H. C., Nizam, H.,
Sakar, B. E., Tutuncu, M., Aydin, T., Isenkul, M. E., and Apaydin, H. (2019).
A comparative analysis of speech signal processing algorithms for Parkinson's
disease classification and the use of the tunable Q-factor wavelet transform.
*Applied Soft Computing*, 74, 255–263.
<https://doi.org/10.1016/j.asoc.2018.10.022>.
