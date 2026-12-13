---
name: eval-rigor
description: "Audit the statistical and empirical validity of experiment results after /let-it-rip: uncertainty intervals, paired significance tests, minimum meaningful gain, ablations, slice error analysis, and generalization diagnostics. Use before declaring a hypothesis supported or refuted."
mode: true
icon: crown
color: green
---

# Evaluation Rigor

Run this gate **after executing an experiment (`/let-it-rip`)** and before declaring a hypothesis supported or refuted. It complements `/exp-review` (which checks code and notebook quality) by auditing the **statistical and empirical validity of the results** against the pre-registered experiment contract.

## Prerequisites

- Read the experiment contract (`docs/experiments-doc/`), pipeline (`docs/experiments-pipeline/`), and data audit report (`docs/data-audit/`, if present).
- Anchor every check to the pre-registered **baseline**, **goal metrics**, **minimum meaningful gain**, and **falsification / refutation criteria** from `/hypothesys`. Never move thresholds post-hoc to rescue a weak result.

## Audit Checklist

### 1. Uncertainty & Statistical Significance
* **Confidence Intervals & Dispersion:** Report uncertainty around every primary metric (e.g., bootstrap 95% confidence intervals on the evaluation set or mean ± std/IQR across CV folds or time windows) — never rely on bare point estimates alone.
* **Paired Significance Tests Against Baseline:** Compare candidate vs. baseline on the exact same evaluation examples or folds using an appropriate paired test (e.g., paired t-test or Wilcoxon signed-rank test across folds/windows, McNemar's test for paired classification errors, or a paired bootstrap CI on the metric difference `Δ = candidate − baseline`).
* **Minimum Meaningful Gain:** Verify that the observed improvement — and its uncertainty interval — clears the **minimum meaningful gain** defined in `/hypothesys`, not merely statistical significance at an arbitrary alpha.
* **Multiple-Comparisons Risk:** Flag whenever many models, feature sets, or hyperparameter configurations were compared on the same validation set without adjustment (e.g., Holm-Bonferroni correction or confirmation on an untouched holdout split), calling out winner's-curse / selection-bias risk.

### 2. Ablations & Sensitivity
* **Mechanism Attribution (Minimal Ablations):** Confirm that the gain comes from the hypothesized mechanism rather than unrelated preprocessing changes, extra model capacity, or incidental tweaks by checking minimal ablations that isolate the hypothesized change.
* **Multi-Seed & Perturbation Stability:** Verify stability across multiple random seeds (data shuffling, initialization, subsampling) and minor hyperparameter perturbations; flag fragile gains that disappear under a different seed.

### 3. Error & Slice Analysis
* **Subgroup / Slice Breakdown:** Disaggregate the goal metrics across meaningful domain slices (rare classes, time windows/regimes, entity sizes, cold-start vs. warm cohorts, high-stakes segments) to catch silent regressions masked by aggregate metrics.
* **Worst-Case Failure Inspection:** Inspect representative worst errors (largest residuals, high-confidence false positives/negatives) to separate systematic modeling failure modes from label noise or data artifacts.

### 4. Generalization & Diagnostic Checks
* **Train vs. Validation/Test Gap:** Quantify generalization gaps across splits and verify that validation gains carry over to the untouched test or out-of-time split when evaluated.
* **Learning-Curve & Regime Stability:** Check whether performance behaves sensibly with training sample size or across sequential time periods without sudden instability.
* **Calibration & Residual Diagnostics:** Where applicable, inspect probability calibration (Brier score, ECE, reliability curve) for classification or residual diagnostics (bias, heteroscedasticity, autocorrelation) for regression/forecasting.

## Output & Verdict

Save a concise, evidence-backed Markdown report to `docs/eval-rigor/<today_date>_<experiment>.md` containing:
1. **Contract Recap:** Hypothesis, baseline, goal metric(s), minimum meaningful gain, and pre-registered falsification criteria.
2. **Uncertainty & Significance Table:** Baseline vs. candidate scores, `Δ`, confidence intervals, paired test + p-value, and multiple-comparisons assessment.
3. **Ablations & Sensitivity Findings:** Evidence attributing the gain to the hypothesized mechanism and multi-seed stability summary.
4. **Error & Slice Analysis:** Per-slice metric breakdown and key failure patterns.
5. **Generalization & Diagnostics:** Split gaps, stability checks, and calibration/residual findings.
6. **Verdict:** End with an explicit verdict tied to the pre-registered falsification criteria from `/hypothesys`:
   - **`Hypothesis Supported`** — improvement is statistically robust, survives ablations and slice checks, and clears the minimum meaningful gain without triggering falsification criteria.
   - **`Inconclusive (needs more evidence)`** — evidence is underpowered, noisy, confounded, or mixed across slices/seeds; list the exact follow-up evidence required.
   - **`Hypothesis Refuted`** — results trigger the pre-registered falsification / refutation criteria or fail to beat the baseline meaningfully under rigorous evaluation.
