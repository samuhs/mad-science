---
name: data-audit
description: "Audit dataset quality, PII exposure, split integrity, and data leakage, and establish a mandatory trivial baseline before modeling. Use after /to-doc or /experiment-pipeline and before /let-it-rip, or when the user wants to inspect data readiness before training."
mode: true
icon: crown
color: yellow
---

# Data Audit

Run this gate **before `/let-it-rip`** (once the experiment contract in `docs/experiments-doc/` and pipeline in `docs/experiments-pipeline/` are settled) to verify that the dataset is sound, splits are leak-free, PII is handled, and a real empirical floor is established before spending modeling iterations.

## Prerequisites

- Read the experiment contract (`docs/experiments-doc/`) and pipeline (`docs/experiments-pipeline/`) to anchor the audit to the agreed data sources, target definition, validation splits, and goal metric(s).
- Use the repository's `GLOSSARY.md` terminology when present.
- Never modify raw data in place; treat raw datasets as immutable.

## Audit Checklist

### 1. Schema, Quality & PII Audit
* **Schema & Data Types:** Verify expected columns, dtypes, units, and timestamps; flag unexpected mixed types or numeric/date fields stored as raw strings.
* **Missingness & Duplicates:** Quantify null rates per column (overall and broken down by target or time window), exact duplicate rows, and unexpected entity/key duplicates.
* **Outliers & Degenerate Columns:** Flag impossible domain values, sentinel placeholders (`-999`, `0`, `1970-01-01`), extreme outliers, constant/near-constant features, and ultra-high-cardinality categoricals.
* **Target Distribution & Imbalance:** Inspect target balance (classification) or range, skew, and zero-inflation (regression); confirm the empirical target matches the mathematical/logical definition in the experiment doc.
* **PII & Sensitive-Field Detection:** Scan column names and sample values for Personally Identifiable Information (names, emails, phone numbers, national IDs/SSN, addresses, IPs, credentials, free-text identifiers). Flag any raw PII as a blocker requiring anonymization, hashing, or removal before modeling — never print raw PII values into the report.

### 2. Split Integrity & Leakage Audit
* **Split Strategy Alignment:** Verify that the split strategy matches the problem structure — stratified for imbalanced i.i.d. datasets, group/entity-disjoint when entities appear across multiple rows (e.g., users, patients, sessions), or strictly temporal (out-of-time) for time-dependent problems.
* **Train/Val/Test Overlap:** Check for exact row overlap, near-duplicate leakage, or shared entity/group IDs across train, validation, and test splits.
* **Target Leakage:** Audit candidate features for post-outcome information or proxies derived directly/indirectly from the target (including suspiciously high univariate correlation or mutual information with the target).
* **Temporal Lookahead:** For sequential or time-series tasks, confirm strict chronological ordering (`max(train_time) < min(val_time) < min(test_time)`), verify any label-maturation embargo/gap window, and check that lagged/rolling features use strictly past observations.
* **Distribution Shift Across Splits:** Compare key feature distributions and target base rates across train, validation, and test splits; flag substantial covariate or label shift.

### 3. Mandatory Dummy Baseline
* Execute a trivial baseline on the **exact locked split(s) and goal metric(s)** from the experiment contract before any real modeling:
  - **Classification:** `DummyClassifier` (most-frequent / stratified / prior).
  - **Regression:** `DummyRegressor` (mean / median).
  - **Time series / forecasting:** naive heuristic (persistence / last-value or seasonal naive).
  - **Ranking / retrieval:** random or global-popularity baseline.
* Fix the random seed, run end-to-end cleanly, and record the exact baseline metric values. This establishes the **empirical floor** that every subsequent experiment in `/let-it-rip` must beat (alongside any existing production baseline).

## Output & Gate Verdict

Save a concise, evidence-backed Markdown report to `docs/data-audit/<today_date>_<dataset>.md` containing:
1. **Context Summary:** Dataset source/version, shape, target definition, split strategy, and goal metric(s).
2. **Schema, Quality & PII Findings:** Key anomalies, missingness/duplicate counts, target distribution summary, and PII status (redacted).
3. **Split Integrity & Leakage Findings:** Explicit pass/fail table for split alignment, overlap, target leakage, temporal lookahead, and distribution shift.
4. **Mandatory Dummy Baseline Results:** Exact trivial baseline scores on the locked split(s) and goal metric(s).
5. **Gate Verdict:** End with an explicit verdict:
   - **`Go`** — dataset quality, PII hygiene, and split integrity are verified and the dummy baseline floor is recorded; ready to proceed to `/let-it-rip`.
   - **`Fix-before-modeling`** — list concrete blockers that must be resolved and re-audited before running `/let-it-rip`.
