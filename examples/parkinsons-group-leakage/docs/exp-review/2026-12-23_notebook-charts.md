# Exp-review: notebook charts (Experiment 10)

Reviewed the chart changes in `notebooks/` and `notebook_charts.py`. One
reviewer covered both axes, not two parallel sub-agents. The models, the
splits and the canonical run were not touched, so the 2026-12-16 review still
stands for them.

## Executive Summary

The charts now carry the evidence the contract asks for. The primary result
has a chart: the paired gap with its 95% interval against +0.02. All three
notebooks ran end to end in Docker, and every previously printed line is
unchanged.

## Standards Findings

- The chart style and the per-split dot plot were copied between notebooks.
  Fixed: both moved to `notebook_charts.py`.

## Critical Issues (Blockers)

None. Seeds and splitters are the same. Outputs hold aggregates per fold or
per repeat, with no recording and no subject id. `results/` is unchanged.

## Refactoring & Quality Suggestions

- The pooled-rate line covered the only honest marker in notebooks 01 and 02.
  Fixed: the line is drawn only when the values vary.
- The expectations in notebook 03 come from the contract, but its results were
  already committed. They are not blind predictions.
- The women and men slices in `results/summary.json` have no chart. This is
  outside Experiment 10.

## Approval Status

**Approved to Proceed.**
