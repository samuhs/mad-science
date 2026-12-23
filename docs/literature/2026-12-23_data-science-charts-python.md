# Good and relevant charts for data science in Python

Researched 2026-12-23. Each claim cites its source; items marked *(judgement)* are
practical advice from this note, not findings from a source.

## Summary

1. A chart is relevant when it answers a question or supports a decision. Write the message first.
2. Show the data (points, distributions) before, or together with, the aggregates.
3. Put the most important comparison on position along a common scale.
4. Show uncertainty and state exactly what the bar or band means.
5. Use colour with a purpose, from perceptually uniform, colour-blind-safe palettes.
6. Library defaults are a starting point, not the final figure.

## 1. Relevance: should this chart exist?

- Identify the audience and the message before designing, and adapt the figure to the medium [1].
- Identical summary statistics can hide very different data: the Datasaurus sets share mean,
  standard deviation and correlation to two decimals [2]. Plot before trusting a summary.
- Viewers read global statistics quickly but make individual comparisons slowly, so design for
  the one comparison that matters: highlight it, annotate it, or plot the difference directly [3].
- *(judgement)* Relevance test: complete "this chart shows that ___, so we will ___". If you
  cannot, keep it as exploration or drop it. For a few exact values, use a table.

## 2. Choosing the form

The table is *(judgement)*, informed by [3], [4], [5] and [8].

| Question | Start with | Watch out for |
|---|---|---|
| How is a variable distributed? | `histplot`, `ecdfplot` | Bin width; KDE always looks smooth |
| Do groups differ? | `stripplot` + `pointplot`; box plot for larger n | Bars of means that hide the data |
| Are two variables related? | `scatterplot`; `histplot(x=, y=)` or hexbin when dense | Overplotting |
| How does it change over time? | `lineplot` with a band | Too many lines: use small multiples |
| Which category is larger? | Sorted dot plot or horizontal bars | Non-zero baseline on bars |
| What pattern is in a matrix? | `heatmap` | Exact values are hard to read from colour |

- Precision for reading a single ratio, highest to lowest: position, length, area/angle,
  intensity [3]. A crowdsourced replication confirmed that position beats length [4].
  The ranking is less settled for other tasks [3].
- With small samples, show the full distribution: many distributions produce the same bar graph [5].
- Avoid pie and 3-D charts for comparing quantities [1].

## 3. Honest charts

- **Bars start at zero.** Truncated bar axes made differences look larger in five studies, even
  after viewers were warned [6].
- **Other marks: judge by effect size.** Exaggeration also occurs beyond bars; choose the range from
  the size of effect that is meaningful, rather than from a blanket rule [7]. Zero is not always
  a relevant baseline, for example temperature in Celsius [3].
- **Name the error bar.** SD and percentile intervals describe data spread; SE and CI describe
  uncertainty of the estimate [8]. Put the type and n in the label or caption.
- **Overlap is not a test.** Non-overlapping 95% CIs imply a difference at alpha = 0.05, but
  overlapping ones do not imply its absence [3]. Plot the (paired) difference with its interval.
- **Check smoothing.** Vary `binwidth` and `bw_adjust`; an ECDF has neither to tune [9].

## 4. Colour and text

| Data | Palette |
|---|---|
| Unordered categories | `"colorblind"`, `"tab10"` |
| Low to high | `"viridis"`, `"cividis"`; seaborn `"rocket"`, `"mako"` |
| Meaningful midpoint | `"vlag"`, `"RdBu"`, with the midpoint set (`center=0`) |

- Avoid rainbow/jet and red-green maps: uneven gradients distort data and exclude readers with
  colour-vision deficiency (about 8% of men and 0.5% of women) [10], [11], [12].
- Prefer direct labels: matching a legend to the marks taxes working memory [3].
- Captions are not optional, and message comes before beauty [1].
- *(judgement)* Put the finding in the title, the units on the axes, and grey out context series.

## 5. Model evaluation

- Pair every metric with the plot that can expose its failure *(judgement)*: residuals vs.
  predicted for regression, a calibration curve for probabilities, metric per slice for robustness,
  learning curves for over/underfitting.
- **ROC or precision-recall?** Sources disagree. Saito and Rehmsmeier argue that ROC can mislead on
  imbalanced data and PR is more informative [13]. McDermott et al. (NeurIPS 2024) dispute that AUPRC
  is generally superior under imbalance; the choice depends on the use case [14].
  *(judgement)* Show both, with prevalence as the PR baseline, and mark the operating threshold.
- scikit-learn `Display` classes offer `from_estimator` and `from_predictions`; the latter avoids
  recomputing predictions [15].

## 6. Python practice

- Use the explicit interface, `fig, ax = plt.subplots()`; matplotlib recommends it for anything
  beyond quick interactive work [16].
- Use `layout="constrained"` to avoid overlaps. Do not also call `tight_layout()`, which turns it off [17].
- *(judgement)* seaborn for statistical plots, matplotlib for final control, Plotly or Altair when
  hover or filtering is really needed. Save PDF/SVG for papers and PNG at 300 dpi elsewhere.

Example, run with Python 3.12, matplotlib 3.11.2, seaborn 0.13.2 and pandas 3.1.2 (synthetic data):

```python
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

# Synthetic data: one AUC per (model, CV fold)
rng = np.random.default_rng(42)
folds = pd.DataFrame(
    {
        "model": np.repeat(["Baseline", "Random forest", "Boosting"], 10),
        "auc": np.concatenate([rng.normal(m, 0.02, 10) for m in (0.71, 0.78, 0.81)]),
    }
)

sns.set_theme(context="paper", style="ticks")
order = folds.groupby("model")["auc"].mean().sort_values(ascending=False).index
colors = {m: "0.6" for m in order} | {order[0]: "#0072B2"}  # highlight one series

fig, ax = plt.subplots(figsize=(6, 2.8), layout="constrained")
sns.stripplot(data=folds, x="auc", y="model", hue="model", order=order,
              palette=colors, alpha=0.5, legend=False, ax=ax)
sns.pointplot(data=folds, x="auc", y="model", order=order, errorbar="sd",
              color="black", linestyle="none", markers="D", markersize=5, ax=ax)

means = folds.groupby("model")["auc"].mean()
gain = means[order[0]] - means["Baseline"]
ax.set_title(f"{order[0]} beats the baseline by {gain:.2f} AUC", loc="left")
ax.set(xlabel="ROC AUC (dots: 10 CV folds; diamond: mean ± 1 SD)", ylabel="")
sns.despine(ax=ax)
fig.savefig("model_comparison.pdf")
fig.savefig("model_comparison.png", dpi=300)
```

The dots do not start at zero on purpose: they encode position, not length.
Fold scores are not independent, so the SD shown is spread, not a significance test.

## 7. Checklist

- [ ] I can state the message in one sentence, and the title says it.
- [ ] The key comparison uses position on a common scale.
- [ ] Raw data or the distribution is visible, or n is large and stated.
- [ ] Bars start at zero; any other cropped axis is justified.
- [ ] The error bar type and n are stated.
- [ ] Colour has a meaning and survives greyscale and colour-blind viewing.
- [ ] Axes have names and units; text is legible at final size.
- [ ] The figure is regenerated by code, with a fixed seed.

## Limits

Read directly: [1], [8], [9], [12], [16], [17] (partly; page truncated), and
selected passages of [3] and [4]. The others were checked through search summaries or abstracts,
not in full; read them before citing them in a paper. Most perception evidence comes from simple
charts and quick judgements, so it may not transfer to expert readers or dense figures.

## Sources

1. Rougier et al. (2014), Ten Simple Rules for Better Figures. https://pmc.ncbi.nlm.nih.gov/articles/PMC4161295 (design advice, not an experiment)
2. Matejka & Fitzmaurice (2017), Same Stats, Different Graphs. https://www.research.autodesk.com/publications/same-stats-different-graphs/
3. Franconeri et al. (2021), The Science of Visual Data Communication. https://www.gwern.net/doc/design/visualization/2021-franconeri.pdf
4. Heer & Bostock (2010), Crowdsourcing Graphical Perception. https://homes.cs.washington.edu/~jheer/files/2010-MTurk-CHI.pdf
5. Weissgerber et al. (2015), Beyond Bar and Line Graphs. https://pmc.ncbi.nlm.nih.gov/articles/PMC4406565
6. Yang et al. (2021), Truncating Bar Graphs Persistently Misleads Viewers. https://www.gwern.net/doc/psychology/cognitive-bias/2021-yang-4.pdf
7. Correll et al. (2020), Truncating the Y-Axis: Threat or Menace? https://arxiv.org/abs/1907.02035
8. seaborn, Statistical estimation and error bars. https://seaborn.pydata.org/tutorial/error_bars.html
9. seaborn, Visualizing distributions. https://seaborn.pydata.org/tutorial/distributions.html
10. Crameri et al. (2020), The misuse of colour in science communication. https://www.nature.com/articles/s41467-020-19160-7
11. matplotlib, Choosing Colormaps. https://matplotlib.org/stable/users/explain/colors/colormaps.html
12. seaborn, Choosing color palettes. https://seaborn.pydata.org/tutorial/color_palettes.html
13. Saito & Rehmsmeier (2015), The Precision-Recall Plot Is More Informative than the ROC Plot. https://pmc.ncbi.nlm.nih.gov/articles/PMC4349800
14. McDermott et al. (2024), A Closer Look at AUROC and AUPRC under Class Imbalance. https://arxiv.org/abs/2401.06091
15. scikit-learn, Visualizations. https://scikit-learn.org/stable/visualizations.html
16. matplotlib, Application Interfaces. https://matplotlib.org/stable/users/explain/figure/api_interfaces.html
17. matplotlib, Constrained Layout Guide. https://matplotlib.org/stable/users/explain/axes/constrainedlayout_guide.html
