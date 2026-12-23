---
name: data-science-charts
description: "Guidelines for relevant, honest and readable charts in Python (matplotlib, seaborn). Use when writing or fixing a plot in a notebook or experiment, choosing a chart type, or preparing a figure for a report or paper."
---

# Data Science Charts

Every chart is **evidence**: it answers a question the experiment asks. Follow the steps for each chart, using the reference sections below.

## Steps

1. **State the question and the expectation.** In the Markdown cell above the plot, write the question and what you expect to see. Skip the chart when no answer to the question would change a conclusion or a next step; use a table when the reader needs a few exact values.
2. **Choose the form** from the table below, placing the comparison that matters on a shared position axis.
3. **Plot it**, applying *Honesty*, *Colour and text* and *Python*.
4. **Render and look at the image itself**, not only the code. Fix it until every item in *Done when* holds.
5. **Record the reading.** Below the plot, state what it shows, with the number, and whether it matches the expectation. A mismatch is a finding: investigate it before moving on.

## Choose the form

| Question | Start with | Check |
|---|---|---|
| How is a variable distributed? | `histplot`, `ecdfplot` | Vary `binwidth`; a KDE looks smooth even when the data is not |
| Do groups or models differ? | `stripplot` + `pointplot`; `boxplot` when n is large | Raw points visible for small n (folds, seeds) |
| How large is the gain over the baseline? | Paired difference with its interval, and a line at 0 | Mark the minimum meaningful gain from the experiment doc |
| Are two variables related? | `scatterplot`; `hexbin` or 2-D `histplot` when dense | Overplotting |
| How does it change over time? | `lineplot` with a band | Beyond about 5 lines, use small multiples or highlight one |
| Which category is larger? | Dot plot or horizontal bars, sorted by value | Bars start at zero |
| What is the pattern in a matrix? | `heatmap`, annotated when small | Row-normalize a confusion matrix when classes are imbalanced |

Position is read most precisely, then length, then area and angle, then colour intensity. This is why dots and lines replace pies, 3-D charts and stacked bars when values must be compared.

**Model diagnostics:**

- Classifier: ROC and precision-recall together, with prevalence as the PR baseline and the operating threshold marked.
- Predicted probabilities: calibration curve plus a histogram of the scores.
- Regression: residuals vs. predicted.
- Over/underfitting: train and validation learning curves on the same axes.
- Robustness: metric per slice, with n per slice.

## Honesty

- Bars start at zero, because their length encodes the value. Dots and lines may use a cropped range chosen from the effect size that matters.
- Compared panels share axes (`sharex`, `sharey`).
- Name every interval and its n on the chart or in the caption: `sd` and `pi` show the spread of the data; `se` and `ci` show the uncertainty of the estimate.
- To claim a difference, plot the interval of the paired difference. Two overlapping 95% CIs do not show that a difference is absent.
- CV folds and repeated measurements are not independent. Label their SD as spread, and leave significance to `/eval-rigor`.
- State any filtering, clipping, smoothing or log scale on the chart.

## Colour and text

- Each colour carries a meaning, and a model or class keeps the same colour across the whole notebook.
- Categories: `"colorblind"`. Ordered values: `"viridis"` or `"cividis"`. Values around a midpoint: `"vlag"` with `center=` set.
- Highlight the series that carries the message and draw the context in grey.
- Label series directly when there is room; otherwise order the legend like the marks.
- The title states the finding once it is confirmed; axes carry name and unit.

## Python

- Use the Axes interface: `fig, ax = plt.subplots(layout="constrained")`, and pass `ax=ax` to seaborn. `layout="constrained"` replaces `tight_layout()`; calling both turns it off.
- Set the style once, at the top of the notebook, with `sns.set_theme(...)`.
- Compute the numbers quoted in titles and annotations from the data, so a rerun keeps them true.
- One chart per cell. A chart drawn twice becomes a function that takes `ax`.
- Save report figures from code: PDF or SVG for papers, PNG at `dpi=300` elsewhere.

```python
# folds: one row per (model, CV fold), with columns "model" and "auc"
means = folds.groupby("model")["auc"].mean().sort_values(ascending=False)
best = means.index[0]
colors = {m: "#0072B2" if m == best else "0.6" for m in means.index}

fig, ax = plt.subplots(figsize=(6, 2.8), layout="constrained")
sns.stripplot(data=folds, x="auc", y="model", hue="model", order=means.index,
              palette=colors, alpha=0.5, legend=False, ax=ax)
sns.pointplot(data=folds, x="auc", y="model", order=means.index, errorbar="sd",
              color="black", linestyle="none", markers="D", markersize=5, ax=ax)
ax.set_title(f"{best}: +{means[best] - means['Baseline']:.2f} mean AUC over baseline", loc="left")
ax.set(xlabel="ROC AUC (dots: CV folds; diamond: mean ± 1 SD)", ylabel="")
sns.despine(ax=ax)
```

## Done when

- [ ] The question is above the chart and the reading is below it.
- [ ] The main comparison is readable without looking up a legend or doing arithmetic.
- [ ] Raw data or its distribution is visible, or n is stated.
- [ ] Bars start at zero, and each interval is named.
- [ ] Axes have names and units; no label is cut off or overlapping in the rendered image.
- [ ] It still reads in greyscale.
