# Credit default: SMOTE does not improve the ranking

SMOTE is a common reflex when one class is rare. On the UCI Default of Credit
Card Clients table, it lowers average precision (AP) from 0.553 to 0.537. The
hypothesis, the minimum meaningful gain and the decision rule were committed
before any model was fitted. The result refutes the hypothesis.

**This is a methodology demonstration. It is not a credit scoring model and
must not be used to decide about any person.**

## Run

Docker is the supported path. The image is Python 3.13.

```bash
docker build -t credit-default-smote .
docker run --rm credit-default-smote
```

The run downloads the UCI file, trains, tests, and ends on the summary below.
Training took about three minutes on four processes. To write the results onto
the host:

```bash
docker run --rm -v "$PWD/results:/app/results" credit-default-smote
```

Reprint the summary without the dataset and without training:

```bash
python run_experiment.py --summary-only
```

```text
Credit default: does SMOTE improve the ranking?
29965 clients, 22.1% default. Mean of 5x5-fold.
95% CI: paired client bootstrap, 2000 resamples.

HistGradientBoosting average precision
  baseline 0.553  [0.540, 0.566]
  SMOTE    0.537  [0.525, 0.550]
  gap     -0.015  [-0.019, -0.011]

Logistic regression average precision
  baseline 0.503  [0.490, 0.516]
  SMOTE    0.501  [0.487, 0.514]
  gap     -0.002  [-0.003, -0.001]

HistGradientBoosting            baseline   SMOTE
  Balanced accuracy, cut at 0.5   0.658   0.699
  Balanced accuracy, tuned cut    0.711   0.701
  Brier score (lower is better)   0.135   0.161
  Mean predicted default rate     0.220   0.356

Minimum meaningful gain: +0.01. Verdict: Hypothesis Refuted.
```

## What was measured

Five repeats (seeds 42 to 46) of a 5-fold out-of-fold score. Every arm uses the
same folds. Resampling and scaling are fitted on training rows only. The gap is
SMOTE minus the model on the original data, with a paired bootstrap over
clients.

| Question | Answer |
|---|---|
| Does SMOTE rank defaulters better? | No. With HistGradientBoosting, the AP gap is -0.015 [-0.019, -0.011]; the minimum meaningful gain was +0.01. |
| Does another model agree? | Mostly. Logistic regression loses 0.002 in AP and gains 0.002 in ROC AUC. |
| Then why does it look better in many tutorials? | They cut at 0.5. There, SMOTE gains +0.041 in balanced accuracy. With a cut tuned in training, it loses 0.010. |
| Are the probabilities still usable? | Not as they are. SMOTE predicts a mean risk of 35.6%, against 22.1% observed. |
| Was the imbalance too mild? | At a 5% default rate the AP gap is -0.027 [-0.035, -0.018]. |

One bank, one country, 2005, default model settings, one SMOTE configuration.
This does not show that SMOTE never works.

## Notebooks

| Notebook | Phase |
|---|---|
| [`01_data_audit.ipynb`](notebooks/01_data_audit.ipynb) | The table, the folds and the dummy floor. Ends in `Go`. |
| [`02_experiment.ipynb`](notebooks/02_experiment.ipynb) | Primary result, threshold and calibration. |
| [`03_verdict.ipynb`](notebooks/03_verdict.ipynb) | Checks that try to break the result, and the decision rule. |

`make notebooks` re-executes them. Notebooks 02 and 03 read `results/` and do
not train.

## How this maps to the skills

| Artifact | Skill |
|---|---|
| [`docs/experiments-doc/`](docs/experiments-doc/2026-12-23_smote-improves-credit-default.md) | `/hypothesys` outcome, written up by `/to-doc` |
| [`docs/experiments-pipeline/`](docs/experiments-pipeline/credit-default-smote.md) | `/experiment-pipeline` |
| [`docs/data-audit/`](docs/data-audit/2026-12-23_credit-default.md) and notebook 01 | `/data-audit` |
| Scripts, notebooks and charts | `/let-it-rip` with `/data-science-charts` |
| [`docs/exp-review/`](docs/exp-review/2026-12-23_credit-default-smote.md) | `/exp-review` |
| [`docs/eval-rigor/`](docs/eval-rigor/2026-12-23_smote-credit-default.md) | `/eval-rigor` |

## Data and license

The table is not in this repository. `download_data.py` fetches it and checks
the SHA-256 of the zip and of the XLS; both values are in `config.py`.

Yeh, I. (2009). Default of Credit Card Clients [Dataset]. UCI Machine Learning
Repository. <https://doi.org/10.24432/C55S3H>. Licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This example drops
35 duplicate rows in memory and does not redistribute the table.
