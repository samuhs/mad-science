# Experiment review: SMOTE on credit default

`/exp-review` with two independent sub-agents, standards and quality. They
judged the notebooks from saved outputs. The quality reviewer also refitted one
repeat and recomputed its interval with separate code.

## 1. Executive Summary

No blockers. The reviewers found no leakage, and the code follows the contract.
All "should fix" items were about reporting, charts and notebook conventions.
They were applied without changing a result.

## 2. Standards Findings

| Finding | Severity | Status |
|---|---|---|
| Pipeline statuses were stale | should fix | Fixed |
| "Audited before any real model was fitted" was not exact: one fold had been fitted to measure time | should fix | Fixed. The audit report states the order. |
| Notebooks 02 and 03 had no parameters cell | should fix | Fixed |
| Unused and misplaced imports | should fix | Fixed |
| CI did not cover the example | should fix | Fixed |
| Missing results raised a raw error; counts were hardcoded in the summary; columns were picked by position | optional | Fixed |
| `train()` is long; type hints are partial; some notebook lines are long; only direct dependencies are pinned | optional | Open |

## 3. Critical Issues (Blockers)

None.

## 4. Refactoring & Quality Suggestions

| Finding | Severity | Status |
|---|---|---|
| ROC AUC was missing from the notebooks, and it rises slightly for logistic regression | should fix | Fixed. Shown in notebooks 02 and 03. |
| The spread across repeats was not reported | should fix | Fixed |
| Three sentences claimed more than the data shows | should fix | Fixed |
| CSV test did not cover every interval column | optional | Fixed |
| `max_iter=5000` for logistic regression is not the library default the contract names | optional | Kept. The solver converged in 28 iterations on the full table. |

| Chart | Reading matches | Verdict |
|---|---|---|
| 01 `aud-leak` | Yes | Pass |
| 02 `exp-primary` | Yes | Fixed: the axis crossed the gap labels |
| 02 `exp-threshold` | Yes | Fixed: the paired interval was not shown |
| 02 `exp-calibration` | Yes | Pass. The caption now says that repeats are pooled. |
| 03 `ver-robust` | Yes | Fixed: the sample size of the 5% row was misleading |

## 5. Approval Status

Reviewers' status: **Requires Minor Revisions**.

After the fixes, the author re-executed the notebooks and checked the rendered
charts. No "should fix" item is open: **Approved to Proceed**. The reviewers did
not run a second time.
