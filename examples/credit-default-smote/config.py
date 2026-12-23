"""Constants of the SMOTE credit default example. Set by the experiment doc."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
ZIP_PATH = DATA_DIR / "default-of-credit-card-clients.zip"
XLS_PATH = DATA_DIR / "default-of-credit-card-clients.xls"
RESULTS_DIR = ROOT / "results"
SUMMARY_JSON = RESULTS_DIR / "summary.json"
SUMMARY_CSV = RESULTS_DIR / "summary.csv"

DATA_URL = (
    "https://archive.ics.uci.edu/static/public/350/"
    "default+of+credit+card+clients.zip"
)
ZIP_MEMBER = "default of credit card clients.xls"
ZIP_SHA256 = "56c885f84457f6680f8438f02bfcdac9579323d8a94465ee5f26e32baa727602"
XLS_SHA256 = "30c6be3abd8dcfd3e6096c828bad8c2f011238620f5369220bd60cfc82700933"

N_ROWS = 30000
N_DUPLICATES = 35
TARGET = "default payment next month"
SENSITIVE = ("SEX", "EDUCATION", "MARRIAGE", "AGE")

SEEDS: tuple[int, ...] = (42, 43, 44, 45, 46)
N_SPLITS = 5
THRESHOLD_HOLDOUT = 0.2
SMOTE_NEIGHBORS = 5
LOW_PREVALENCE = 0.05
N_BOOTSTRAP = 2000
BOOTSTRAP_SEED = 42
MIN_GAIN = 0.01
N_JOBS = 4
