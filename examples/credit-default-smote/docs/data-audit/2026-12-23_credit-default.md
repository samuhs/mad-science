# Data audit: UCI Default of Credit Card Clients

Executed in [`notebooks/01_data_audit.ipynb`](../../notebooks/01_data_audit.ipynb)
before any model score was computed. The only earlier fits were a timing check
on one fold, which printed seconds and no metric. This report was written after
the experiment had run, from the notebook's output.

## 1. Context Summary

- **Source:** UCI dataset 350, CC BY 4.0, <https://doi.org/10.24432/C55S3H>.
  The zip and the XLS are checked against pinned SHA-256 values.
- **Shape:** 30,000 clients and 25 columns. 29,965 clients after dropping exact
  duplicates.
- **Target:** default in the next month, 22.1%.
- **Split:** `StratifiedKFold`, 5 folds, seeds 42 to 46.
- **Goal metric:** average precision (AP).

## 2. Schema, Quality & PII Findings

- No missing values, and `ID` is unique.
- 35 rows repeat another row in every column except `ID`. They are dropped,
  because a copy could sit in both train and test.
- `PAY_0` holds the codes -2 or 0 in 58.3% of the rows. The source does not
  describe them. They are kept as published.
- No direct identifiers. `SEX`, `EDUCATION`, `MARRIAGE` and `AGE` are sensitive
  and are not features.

## 3. Split Integrity & Leakage Findings

| Check | Result |
|---|---|
| Split matches the problem | Pass. One row per client, one period. |
| Full rows shared by train and test | Pass. 0 |
| Default rate across test folds | Pass. 22.13% in every fold |
| Target leakage | Pass. Strongest single feature is `PAY_0`, ROC AUC 0.690 |
| Temporal lookahead | Not applicable between clients. The features come from the months before the target month. |
| Clients with the same 19 features as someone in train | Accepted. 3.0% of test clients, mostly accounts paid in full or inactive in every month. |

## 4. Mandatory Dummy Baseline Results

`DummyClassifier(strategy="prior")` on the locked folds: AP 0.221, ROC AUC
0.500.

## 5. Gate Verdict

**Go**
