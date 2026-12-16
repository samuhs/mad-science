# Download the UCI archive, measure both split protocols, then print the
# 80-column summary last so a screen recording ends on the result.
PYTHON ?= python3

export OMP_NUM_THREADS := 1
export OPENBLAS_NUM_THREADS := 1
export MKL_NUM_THREADS := 1
export NUMEXPR_NUM_THREADS := 1

.PHONY: run download mechanism experiment summary test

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
	$(PYTHON) -m unittest tests/test_summary_width.py
