"""Protocol constants shared by the Parkinson's leakage example."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
CSV_PATH = DATA_DIR / "pd_speech_features.csv"
RESULTS_DIR = ROOT / "results"
SUMMARY_JSON = RESULTS_DIR / "summary.json"
SUMMARY_CSV = RESULTS_DIR / "summary.csv"
MECHANISM_CSV = RESULTS_DIR / "mechanism_check.csv"

# Literal plus signs in the UCI filename. Percent-encoding keeps clients
# from turning "+" into a space.
DATA_URL = (
    "https://archive.ics.uci.edu/static/public/470/"
    "parkinson%2Bs%2Bdisease%2Bclassification.zip"
)
ZIP_MEMBER = "pd_speech_features.rar"
ZIP_SHA256 = "f161da296e4d6adbf8cc2f5d78c9b9c924f7dcd290b6f4c27424841df644e991"
RAR_SHA256 = "0bd6e8a6d92bc537a91bf650b020098d1010feef61c7c888e0be7bb984f4b4e3"
CSV_SHA256 = "9495d1100beaa24005ea951d4b6588186091de4c21cc45009b027f38f699b8ab"

# Seeds 42..51 inclusive: ten repeats. There is no RepeatedStratifiedGroupKFold,
# so the honest protocol loops the same seeds.
SEEDS: tuple[int, ...] = tuple(range(42, 52))
N_SPLITS = 5
N_BOOTSTRAP = 2000
BOOTSTRAP_SEED = 42

DATASET_ID = "uci_parkinsons_disease_classification"
N_ROWS = 756
N_SUBJECTS = 252
N_COLUMNS = 755
DUPLICATE_SUBJECT_ID = 37
