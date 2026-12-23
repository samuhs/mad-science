---
name: data-science-charts
description: "Guidelines for relevant, honest and readable charts in Python (matplotlib, seaborn). Use when writing or fixing a plot in a notebook or experiment, choosing a chart type, or preparing a figure for a report or paper."
---

# Data Science Charts

Every chart is **evidence**: it answers a question the experiment asks. Follow the steps for each chart, using the reference sections below.

## Steps

1. **State the question and the expectation.** In the Markdown cell above the plot, write the question and what you expect to see. Skip the chart when no answer to the question would change a conclusion or a next step, or when another chart already answers it. Two or three exact values go in the text or a table; to earn a chart, show what is behind them (folds, seeds, subjects). When the result is already known, take the expectation from the experiment doc and say so.
2. **Choose the form** from the table below, placing the comparison that matters on a shared position axis.
3. **Plot it**, applying *Honesty*, *Colour and text* and *Python*.
4. **Render and look at the image itself**, not only the code. Fix it until every item in *Done when* holds.
5. **Record the reading.** Below the plot, state what it shows, quoting numbers a cell prints, and whether it matches the expectation. A mismatch is a finding: investigate it before moving on.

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
- When colour is not already encoding a condition, highlight the series that carries the message and draw the context in grey. When it is, colour the compared condition and put the rest on position.
- Pair colour with marker shape or line style, and choose colours of different lightness, so the chart survives greyscale.
- Label series directly when there is room; otherwise order the legend like the marks.
- The title states the finding; axes carry name and unit.

## Python

- Use the plotting library the project already pins. The names in the table are seaborn's; with matplotlib alone, build the same form from `ax.plot`, `ax.errorbar` and `ax.scatter`.
- Use the Axes interface: `fig, ax = plt.subplots(layout="constrained")`, and pass `ax=ax` to seaborn. It replaces `tight_layout()`, which turns it off. It does not move `annotate` text or shorten long labels: check those in the image.
- Set the style once, at the top of the notebook, with `sns.set_theme(...)` or `plt.rcParams.update(...)`.
- Compute the numbers and the verdict words ("clears", "beats") in titles and annotations from the data, so a rerun keeps them true.
- One question per cell; panels that answer it together count as one chart. A chart or style used twice becomes a function that takes `ax`, in a module when notebooks share it.
- Save report figures from code: PDF or SVG for papers, PNG at `dpi=300` elsewhere.

```python
# gaps: {model: {"estimate", "ci_low", "ci_high"}}, paired difference vs. the baseline
# MIN_GAIN: minimum meaningful gain from the experiment doc
fig, ax = plt.subplots(figsize=(7, 2.8), layout="constrained")
for row, (model, g) in enumerate(gaps.items()):
    ax.errorbar(g["estimate"], row, fmt="D", capsize=3, color="black" if row == 0 else "0.5",
                xerr=[[g["estimate"] - g["ci_low"]], [g["ci_high"] - g["estimate"]]])
ax.axvline(0, color="0.6", linewidth=1)
ax.axvline(MIN_GAIN, color="black", linewidth=1, linestyle="--")
ax.annotate(f"minimum gain {MIN_GAIN:+.2f}", (MIN_GAIN, 1), xycoords=("data", "axes fraction"),
            xytext=(4, -2), textcoords="offset points", va="top")
ax.set_yticks(range(len(gaps)), list(gaps))
ax.set_ylim(len(gaps) - 0.5, -0.8)
name, g = next(iter(gaps.items()))
verdict = "clears" if g["ci_low"] > MIN_GAIN else "does not clear"
ax.set_title(f"{name}: {g['estimate']:+.3f} AUC, {verdict} {MIN_GAIN:+.2f}", loc="left")
ax.set_xlabel("Paired ROC AUC gain over baseline (bar: 95% CI)")
```

## Done when

- [ ] The question is above the chart and the reading is below it.
- [ ] The main comparison is readable without looking up a legend or doing arithmetic.
- [ ] Every mark is visible: none hidden under a line, label or identical points (state the count instead).
- [ ] Raw data or its distribution is visible, or n is stated.
- [ ] Bars start at zero, and each interval is named.
- [ ] Axes have names and units; no label is cut off or overlapping in the rendered image.
- [ ] It still reads in greyscale.
