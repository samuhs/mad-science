---
name: exp-review
description: "Review experiment code and Jupyter notebooks on two axes in parallel sub-agents: standards (does the code follow the repo's documented coding standards?) and quality (reproducibility, fixed seeds, data leakage, security, scalability, error handling, charts). Use when the user wants to review an experiment, notebook or ML pipeline before moving on."
---

Run the review across **two axes in parallel sub-agents**, then merge their findings into a single consolidated report:

- **Axis 1 — `standards`**: Check whether the notebook and supporting code follow the repository's documented coding standards.
- **Axis 2 — `quality`**: Check whether the experiment meets the scientific and engineering quality rules below.

## Axis 1: Standards

Review the code against the repository's documented conventions (`CLAUDE.md` / `AGENTS.md`, `GLOSSARY.md`, linter/formatter configs, and `/developing-data-science-notebooks` rules when applicable):
* **Repo & Style Conventions:** Does the code follow the project's documented style rules, PEP8 formatting, naming conventions, and typing guidelines?
* **Domain Vocabulary:** Do variable names, metrics, and headings match the project's domain glossary?
* **Notebook Structure:** Are imports isolated at the top, parameters centralized, and cells focused on one meaningful step?

## Axis 2: Quality

Review the experiment notebook and supporting code against the following checklist:

### 1. Reproducibility
* **Clean Top-to-Bottom Execution:** Can the notebook run end-to-end without errors after a full kernel restart (`Restart & Run All`), with no hidden cell-order state?
* **Dependency Management:** Are the libraries and exact versions documented/pinned (e.g., `pyproject.toml`, `uv.lock`, `requirements.txt`)?
* **Artifact & Data Versioning:** Are data paths and model artifacts versioned or relative to the project/data store rather than relying on local, machine-specific hardcoded paths (`C:/user/data.csv`)?
* **Fixed Seeds:** Is the `random_state` or `seed` fixed across all stochastic processes (data splits, sampling, weight initializations, ML algorithms) to guarantee deterministic results?

### 2. Data Leakage
* **Train/Val/Test Split Leakage:** Are all stateful preprocessing steps (imputation, scaling, encoding, feature selection, resampling) fitted strictly on the training split and only transformed on validation/test splits?
* **Target Leakage:** Do any features directly or indirectly encode information derived from the target variable or unavailable at prediction time?
* **Temporal Leakage:** For time-dependent or sequential data, are splits strictly time-ordered, and do rolling/lagged features avoid lookahead from future observations?

### 3. Security
* **Credential Leakage:** Are there any hardcoded passwords, API keys, access tokens, or DB URIs? Flag them and instruct moving secrets to environment variables or secret managers.
* **Sensitive Data (PII):** Does the notebook expose or print Personally Identifiable Information (e.g., SSN, names, emails) in cell outputs or logs? Ensure sensitive fields are anonymized or hashed.
* **Query Sanitization:** If the code dynamically queries databases, is it parameterized and protected against SQL injection?

### 4. Scalability & Compute Efficiency
* **Memory Optimization:** Are data types appropriate (e.g., `float32` instead of `float64`, `category` instead of `object` in Pandas)? Will the experiment break if data volume grows?
* **Vectorization:** Flag unnecessary row-wise Python loops (e.g., `for` loops or `iterrows`) over datasets and suggest vectorized NumPy/Pandas operations.
* **Framework & Runtime Suitability:** Does the data volume warrant out-of-core or distributed processing (e.g., DuckDB/Polars/Spark/Dask), and are expensive experiment steps cached or bounded sensibly?

### 5. Code Quality & Modularity
* **Modularization:** Identify stable or reused feature engineering, preprocessing, and training logic that should be extracted into modular `.py` scripts so the notebook stays concise and readable.
* **Notebook Hygiene:** Request removal of dead code, abandoned scratchpad cells, and stray debug prints (`df.head()`, `df.describe()`), while **preserving intentional evidence, diagnostic, and analysis plots** that support the experiment's findings.
* **Maintainability & Typing:** Encourage clear function signatures, type hints on extracted modules, and descriptive markdown narrative explaining experimental choices.

### 6. Robustness & Error Handling
* **Edge Cases & Exceptions:** Does the pipeline explicitly handle missing values (`NaN`), infinite values, empty slices, or unseen categorical levels during validation and evaluation?
* **Structured Output & Logging:** Flag noisy, stray `print()` debugging statements and recommend concise structured summaries or `logging` for reusable modules.

### 7. Charts
Load `/data-science-charts` and check every chart against its *Done when* list. Judge the rendered image: decode the `image/png` outputs of the notebook to a temporary folder, open them, zoom into dense areas and view them in greyscale. Clipped text and hidden marks do not show in the code. A chart without a saved output is a finding.
* **Relevance:** Does each chart answer a question stated above it, and does the reading below it match both the image and the printed numbers? Suggest removing charts that repeat another one.
* **Expectation:** Does the expectation come from the experiment doc, or say that it was written after the result was known?
* **Evidence:** Does the main claim of the experiment have a chart that shows its uncertainty, or a stated reason for a table instead?
* **Severity:** A chart is a blocker when a reader who sees only the image would conclude something the data does not support (e.g., bars that do not start at zero, compared panels whose rendered ranges differ, a title the data contradicts). Any other failed chart check is **should fix**, including a main claim without its uncertainty and a reading that cites something the image does not show.

## Output Format

For every review, consolidate both parallel sub-agent axes into one report with the following sections. Cite the notebook and cell id of each finding.
1. **Executive Summary:** A brief assessment of the experiment's validity, reproducibility, and readiness to proceed.
2. **Standards Findings:** Violations or deviations from the repository's documented coding standards and conventions.
3. **Critical Issues (Blockers):** Data leakage, reproducibility failures (broken top-to-bottom execution, unfixed seeds), security flaws, or misleading charts. Leakage in a labelled negative control is not a blocker while its scores are kept out of the conclusion.
4. **Refactoring & Quality Suggestions:** Specific recommendations for modularity, scalability, notebook hygiene, robustness, and charts, including concrete examples. Mark each one **should fix** (it fails a check above) or **optional** (polish). For charts, include one row per chart: notebook and cell id, whether the reading matches, and the verdict.
5. **Approval Status:** State clearly whether the experiment is **"Approved to Proceed"**, **"Requires Minor Revisions"**, or **"Needs Major Refactoring"**. Any blocker means Major, any "should fix" means Minor, and only optional items means Approved. Say whether the notebook was executed or judged from its saved outputs.