PYTHON ?= python3

export OMP_NUM_THREADS := 1
export OPENBLAS_NUM_THREADS := 1
export MKL_NUM_THREADS := 1

.PHONY: run download experiment summary test notebooks

run: download experiment test summary

download:
	$(PYTHON) download_data.py

experiment:
	$(PYTHON) run_experiment.py

summary:
	$(PYTHON) run_experiment.py --summary-only

test:
	$(PYTHON) -m unittest discover -s tests -p "test_credit_*.py"

# Notebook 01 needs the UCI file. Notebooks 02 and 03 read results/ only.
notebooks: download
	PYTHONPATH=. $(PYTHON) -m jupyter nbconvert --to notebook --execute --inplace \
		notebooks/01_data_audit.ipynb \
		notebooks/02_experiment.ipynb \
		notebooks/03_verdict.ipynb
	$(PYTHON) scripts/strip_notebook_metadata.py notebooks/*.ipynb
