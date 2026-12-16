# A row-wise split inflates ROC AUC on the UCI Parkinson's voice table

**methodology demo, not a diagnostic tool**

**UCI Parkinson's Disease Classification, CC BY 4.0**

This file is a methodology demonstration article for the mad-science example
`examples/parkinsons-group-leakage`. It is not peer-reviewed. The register
follows an ACM sigconf section order so a reader can move from the question
to the table without a TeX build.

## Abstract

We measured how a recording-level cross-validation split inflates
discrimination on the UCI Parkinson's Disease Classification, CC BY 4.0.
The table holds 756 sustained vowel recordings from 252 subjects, three
recordings each. We scored the same models under `StratifiedKFold` on rows
and under `StratifiedGroupKFold` on subject id, using ten repeats with seeds
42 through 51. For histogram gradient boosting, the area under the receiver
operating characteristic curve (ROC AUC) is 0.958 [0.941, 0.973] on the
row split and 0.885 [0.847, 0.919] on the subject split. The paired gap is
+0.073 [+0.051, +0.097]. That interval lies above the pre-registered bar of
+0.02, and the gap is positive in 10 of 10 repeats. Logistic regression
moves in the same direction: 0.875 versus 0.795, gap +0.080 [+0.058, +0.104].
A nearest-neighbour check finds the same subject for 60.3% of row-split test
recordings and for 0.0% under the group split. The data-audit gate stops the
row split, because 96.5% of its test recordings have their subject in train.
methodology demo, not a diagnostic tool.

## Keywords

group cross-validation; data leakage; subject-disjoint split; ROC AUC;
Parkinson's voice recordings

## Introduction

A row-wise random split of this voice table trains and tests on the same
person. We use the mad-science flow to catch that mistake before we treat a
score as a result about disease.

Kaufman, Rosset, Perlich, and Stitelman define leakage as target information
that the modeling goal does not allow the learner to use, including cases
where rows are not independent [1]. Saeb, Lonini, Jayaraman, Mohr, and
Kording show the clinical version of the same mistake: record-wise
cross-validation overestimates accuracy when the use case is a new subject,
and subject-wise cross-validation is the split that matches that use case
[2]. The recordings here come from Sakar and colleagues, who collected three
sustained /a/ takes from each of 252 subjects and published the feature
table [3, 4].

Our question is narrower than a diagnostic study. We ask whether the row
split on this public table inflates ROC AUC relative to a subject-disjoint
split, and whether `/data-audit` blocks the row split before `/let-it-rip`
would treat the inflated score as the answer. The flow we followed is
`/hypothesys`, `/to-doc`, `/experiment-pipeline`, `/data-audit`,
`/let-it-rip`, then `/exp-review` and `/eval-rigor`. The contract, the
pipeline, and the gate reports live next to this article in `docs/`.

The pre-registered claim is methodological. HistGradientBoosting ROC AUC
under the row split exceeds the subject-disjoint split by a paired 95%
interval whose lower end is above +0.02. If that interval includes 0, or if
any of the ten repeats has a negative gap, the claim fails. We do not
estimate screening performance, and we do not set a clinical threshold.

## Related work

Kaufman and colleagues give the general account we use [1]. Leakage is not
only a column that copies the label. It is also dependence among rows that
lets a learner see the same entity on both sides of the split. Their remedy
is an explicit modeling goal, then a separation between what the learner may
fit and what it may be scored on.

Saeb and colleagues make that goal concrete for repeated measures on people
[2]. When the decision is about a newly recruited subject, subject-wise
cross-validation is the evaluation that matches the decision. Record-wise
cross-validation has no such reading, because another record from the same
person can sit in the training fold. They report large optimistic gaps on
wearable recordings. We cite that design choice. We do not reuse their
activity-recognition error rates.

Sakar and colleagues built the voice table this example scores [3]. They
compare speech-feature families, including the tunable Q-factor wavelet
transform, on 188 subjects with Parkinson's disease and 64 healthy controls,
three recordings each. The UCI deposit of that table is the file we
download [4]. We do not rerun their classifier comparison, and we do not
treat their published accuracies as a baseline for our gap.

The splitters, the dummy prior, logistic regression, and
`HistGradientBoostingClassifier` are the scikit-learn 1.10.0 implementations
described by Pedregosa and colleagues [5]. `StratifiedGroupKFold` keeps each
`id` on one side of a fold. There is no `RepeatedStratifiedGroupKFold` in
this version, so the ten honest repeats are an explicit loop over seeds 42
through 51, the same seeds as the row split (`config.py`).

## Method

We used the UCI Parkinson's Disease Classification table, CC BY 4.0 [4].
`download_data.py` checks the zip SHA-256
`f161da296e4d6adbf8cc2f5d78c9b9c924f7dcd290b6f4c27424841df644e991` and the
inner RAR SHA-256
`0bd6e8a6d92bc537a91bf650b020098d1010feef61c7c888e0be7bb984f4b4e3`, then
extracts `pd_speech_features.csv`. `dataset.py` reads that CSV with
`header=1`. The contract shape is 756 rows, 252 subjects, and 753 features
after `id` and `class` are removed (`results/summary.json`). Class 1 marks
the source study's Parkinson's label (564 recordings, 188 subjects). Class 0
marks the healthy controls (192 recordings, 64 subjects). One extra exact
copy of a row is kept. Under the row split that duplicate pair falls in
different folds in 8 of 10 repeats. Under the group split it stays together
(`results/summary.json`, `split_audit`).

The naive protocol is `StratifiedKFold(n_splits=5, shuffle=True)` on
recordings. The honest protocol is `StratifiedGroupKFold(n_splits=5,
shuffle=True)` on `id`. Both protocols repeat seeds 42, 43, 44, 45, 46, 47,
48, 49, 50, and 51. Each recording is scored once per repeat, out of fold.

We fit three models inside each training fold, with no hyperparameter
search. `DummyClassifier(strategy="prior")` is the floor required by
`/data-audit`. Logistic regression is L2 with `alpha=1.0`, `l1_ratio=0.0`,
solver `lbfgs`, and `max_iter=5000`, behind a `StandardScaler` fit on the
training fold only. `HistGradientBoostingClassifier` uses `loss="log_loss"`,
`learning_rate=0.1`, `max_iter=100`, `max_leaf_nodes=31`,
`min_samples_leaf=20`, and `early_stopping=False`. Those parameters are the
resolved `model_params` in `results/summary.json`. The library versions for
the recorded run are Python 3.13.18, numpy 2.5.5, scipy 1.18.1, pandas
3.1.2, and scikit-learn 1.10.0.

The point estimate is the mean of the ten out-of-fold scores. The metrics
are ROC AUC and balanced accuracy. The gap is the naive score minus the
honest score. Uncertainty is a subject bootstrap with 2000 resamples, seed
42. Each draw resamples subjects with replacement. The statistic inside a
draw is the mean of the ten repeat scores on that draw. The same draws are
used for both protocols. The interval is the 2.5 and 97.5 percentiles with
the linear method (`results/summary.json`, field `bootstrap`). The script
`run_experiment.py` is the run that wrote `results/summary.csv`. It recorded
a runtime of 373.3018358940001 seconds.

The mechanism check asks a separate question. For each test recording, after
a `StandardScaler` fit on the training fold, is the nearest training
neighbour in Euclidean distance the same subject? `mechanism_check.py`
writes only the two aggregate percentages in `results/mechanism_check.csv`.

`/data-audit` runs before those scores are treated as an answer. Its
recorded verdict on the row split is Fix-before-modeling
(`docs/data-audit/2026-12-16_parkinsons-voice.md`). `/exp-review` then
accepts the honest protocol for publication of the gap, with status
Approved to Proceed
(`docs/exp-review/2026-12-16_parkinsons-group-leakage.md`). `/eval-rigor`
applies the +0.02 rule and records Hypothesis Supported
(`docs/eval-rigor/2026-12-16_parkinsons-group-leakage.md`).

## Results

Table 1 reports every ROC AUC and balanced-accuracy entry in
`results/summary.csv`. Displayed values are those CSV fields rounded to
three decimal places, which is the rounding `run_experiment.py` prints.
The CSV itself stores six decimal places.

| Model | Metric | Naive | Honest | Gap (naive − honest) |
|---|---|---|---|---|
| HistGradientBoosting | ROC AUC | 0.958 [0.941, 0.973] | 0.885 [0.847, 0.919] | +0.073 [+0.051, +0.097] |
| HistGradientBoosting | Balanced accuracy | 0.832 [0.793, 0.870] | 0.740 [0.693, 0.787] | +0.092 [+0.070, +0.114] |
| Logistic regression | ROC AUC | 0.875 [0.843, 0.907] | 0.795 [0.746, 0.843] | +0.080 [+0.058, +0.104] |
| Logistic regression | Balanced accuracy | 0.780 [0.743, 0.817] | 0.710 [0.666, 0.756] | +0.071 [+0.051, +0.090] |
| Dummy prior | ROC AUC | 0.496 [0.483, 0.510] | 0.491 [0.466, 0.516] | +0.006 [−0.023, +0.036] |
| Dummy prior | Balanced accuracy | 0.500 [0.500, 0.500] | 0.500 [0.500, 0.500] | +0.000 [+0.000, +0.000] |

Table 1. Canonical scores from `results/summary.csv`. Intervals are paired
subject-bootstrap 95% intervals.

The HistGradientBoosting ROC AUC gap is positive in 10 of 10 repeats
(`results/summary.json`, `models.hist_gradient_boosting.roc_auc.gap`,
`n_positive` 10). The logistic regression ROC AUC gap is positive in 10 of
10 repeats (`models.logistic_regression.roc_auc.gap`, `n_positive` 10).
The recorded one-sided bootstrap probability for each of those two gaps is
0.0004997501249375312.

Figure 1 is the terminal summary of that same run.

![Terminal summary printed by run_experiment.py --summary-only](../../../../docs/assets/summary.png)

Figure 1. Canonical terminal summary. Source file:
`docs/assets/summary.png`.

`results/mechanism_check.csv` records
`same_subject_nearest_neighbour_pct` of 60.304233 on the naive protocol and
0.000000 on the honest protocol. Rounded to one decimal place for display,
those rates are 60.3% and 0.0%. Figure 2 plots that pair.

![Same-subject nearest training neighbour, naive versus honest](../../../../docs/assets/mechanism_nearest_neighbour.svg)

Figure 2. Mechanism check. Source file:
`docs/assets/mechanism_nearest_neighbour.svg`.

On the row split, the fraction of test recordings whose subject also appears
in train is 0.9650793650793651 (`results/summary.json`, `split_audit.naive`).
The data-audit report states that rate as 96.5%. The honest fraction is 0.0.

The dummy prior balanced accuracy is 0.500 on both protocols. Its ROC AUC
stays within 0.01 of 0.5 (Table 1).

## Discussion

The row split's higher ROC AUC lines up with a concrete channel. In 96.5%
of its test recordings the subject is also in train, and for 60.3% of test
recordings the nearest training neighbour is that same subject. The group
split removes the channel: overlap 0.0, nearest-neighbour rate 0.0. The
HistGradientBoosting gap interval [+0.051, +0.097] clears +0.02, which is
the falsification rule written in the experiment contract before these
scores were accepted. `/eval-rigor` therefore records Hypothesis Supported
for the split claim. `/data-audit` still records Fix-before-modeling for
anyone who would publish the row-split AUC as the performance of a disease
detector.

`/exp-review` records Approved to Proceed for the honest protocol and for
reporting the gap. The naive scores stay in Table 1 as the negative control
the gate rejected.

Two limits sit next to that verdict. The bootstrap resamples subjects on
fixed out-of-fold predictions. It does not refit the models inside each
draw, so it does not carry training noise. The ten repeat signs are the
check we have for split-to-split stability. There is also no second
hospital in the file. Sakar and colleagues defined the feature set on this
cohort [3]. A subject-disjoint split closes leakage across rows of this
table. It does not measure a new recording site.

methodology demo, not a diagnostic tool. Nothing in Table 1 is a
sensitivity, a screening threshold, or a claim about a person.

## Conclusion

We can reproduce a large, paired ROC AUC gap on this public table by
changing only the splitter. The mad-science gate stops the row split first:
`/data-audit` names Fix-before-modeling when 96.5% of test recordings have
their subject in train, and the later rigor check accepts the gap only
against the pre-registered +0.02 bar. The honest numbers are the ones the
contract allows. They remain a statement about cross-validation on
UCI Parkinson's Disease Classification, CC BY 4.0, not a diagnostic result.

A later study that wants a clinical reading needs an external cohort and a
decision threshold chosen without looking at that cohort's labels. This
example does not contain either.

## References

[1] Shachar Kaufman, Saharon Rosset, Claudia Perlich, and Ori Stitelman.
2012. Leakage in data mining: Formulation, detection, and avoidance.
*ACM Transactions on Knowledge Discovery from Data* 6, 4, Article 15.
<https://doi.org/10.1145/2382577.2382579>.

[2] Sohrab Saeb, Luca Lonini, Arun Jayaraman, David C. Mohr, and Konrad P.
Kording. 2017. The need to approximate the use-case in clinical machine
learning. *GigaScience* 6, 5, 1–9.
<https://doi.org/10.1093/gigascience/gix019>.

[3] C. Okan Sakar, Gorkem Serbes, Aysegul Gunduz, Hunkar C. Tunc, Hatice
Nizam, Betul Erdogdu Sakar, Melih Tutuncu, Tarkan Aydin, M. Erdem Isenkul,
and Hulya Apaydin. 2019. A comparative analysis of speech signal processing
algorithms for Parkinson's disease classification and the use of the
tunable Q-factor wavelet transform. *Applied Soft Computing* 74, 255–263.
<https://doi.org/10.1016/j.asoc.2018.10.022>.

[4] C. Sakar, G. Serbes, A. Gunduz, H. Nizam, and B. Sakar. 2018.
Parkinson's Disease Classification. UCI Machine Learning Repository.
<https://doi.org/10.24432/C5MS4X>.
UCI Parkinson's Disease Classification, CC BY 4.0.

[5] Fabian Pedregosa, Gaël Varoquaux, Alexandre Gramfort, Vincent Michel,
Bertrand Thirion, Olivier Grisel, Mathieu Blondel, Peter Prettenhofer, Ron
Weiss, Vincent Dubourg, Jake Vanderplas, Alexandre Passos, David
Cournapeau, Matthieu Brucher, Matthieu Perrot, and Édouard Duchesnay. 2011.
Scikit-learn: Machine Learning in Python. *Journal of Machine Learning
Research* 12, 2825–2830.
<https://doi.org/10.5555/1953048.2078195>.
