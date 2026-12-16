# Download the UCI archive, measure both split protocols, then print the
# 80-column summary last so a screen recording ends on the result.
PYTHON ?= python3

export OMP_NUM_THREADS := 1
export OPENBLAS_NUM_THREADS := 1
export MKL_NUM_THREADS := 1
export NUMEXPR_NUM_THREADS := 1

.PHONY: run download mechanism experiment summary test notebooks

run: download mechanism experiment test summary

download:
	$(PYTHON) download_data.py

mechanism:
	$(PYTHON) mechanism_check.py

experiment:
	$(PYTHON) run_experiment.py

summary:
	$(PYTHON) run_experiment.py --summary-only

test:
	$(PYTHON) -m unittest tests/test_summary_width.py tests/test_notebooks_no_raw_data.py

# Full re-execution against the UCI download. CI does not run this target.
notebooks: download
	PYTHONPATH=. $(PYTHON) -m jupyter nbconvert --to notebook --execute --inplace \
		notebooks/01_exploration.ipynb \
		notebooks/02_experiment.ipynb \
		notebooks/03_review_and_promotion.ipynb
	$(PYTHON) scripts/strip_notebook_metadata.py notebooks/*.ipynb
