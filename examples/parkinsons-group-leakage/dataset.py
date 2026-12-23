"""Load the UCI Parkinson's voice table. Raw rows are never rewritten."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from config import (
    CSV_PATH,
    CSV_SHA256,
    DUPLICATE_SUBJECT_ID,
    N_COLUMNS,
    N_ROWS,
    N_SUBJECTS,
)
from download_data import sha256


@dataclass(frozen=True)
class Recordings:
    """One row per voice recording. `id` is a group key, not a feature."""

    X: np.ndarray
    y: np.ndarray
    groups: np.ndarray
    gender: np.ndarray
    duplicate_rows: np.ndarray
    feature_names: tuple[str, ...]


def load_recordings(path=CSV_PATH) -> Recordings:
    """Read the UCI CSV (second row is the header) and check its contract.

    The published file has two header rows. ``header=1`` keeps the names and
    drops the feature-family banner. Subject 37 contributes one exact duplicate
    recording; it stays in the table and in that subject's group.
    """
    if not path.exists():
        raise SystemExit(
            f"Missing {path}. Run download_data.py first (needs unar or 7z)."
        )
    if sha256(path) != CSV_SHA256:
        raise SystemExit(
            f"{path} is not the published table. Run download_data.py to extract it again."
        )

    frame = pd.read_csv(path, header=1)
    if frame.shape != (N_ROWS, N_COLUMNS):
        raise SystemExit(
            f"Expected shape {(N_ROWS, N_COLUMNS)}, got {frame.shape} from {path}."
        )
    if "id" not in frame.columns or "class" not in frame.columns:
        raise SystemExit("CSV is missing id or class. Was it read with header=1?")
    if frame.isna().any().any():
        raise SystemExit("Unexpected missing values. The UCI table has none.")

    frame["id"] = frame["id"].astype(int)
    frame["class"] = frame["class"].astype(int)
    frame["gender"] = frame["gender"].astype(int)

    groups = frame["id"].to_numpy()
    y = frame["class"].to_numpy()
    if set(np.unique(y).tolist()) != {0, 1}:
        raise SystemExit(f"class must be 0/1, got {sorted(set(y.tolist()))}.")
    if np.unique(groups).size != N_SUBJECTS:
        raise SystemExit(f"Expected {N_SUBJECTS} subjects, got {np.unique(groups).size}.")
    _, counts = np.unique(groups, return_counts=True)
    if not np.all(counts == 3):
        raise SystemExit("Every subject should have exactly 3 recordings.")

    # Disease label is a property of the person, not of one take.
    for subject in np.unique(groups):
        labels = y[groups == subject]
        if np.unique(labels).size != 1:
            raise SystemExit(f"Subject {int(subject)} has mixed class labels.")

    duplicate_rows = np.flatnonzero(frame.duplicated(keep=False).to_numpy())
    if duplicate_rows.size != 2:
        raise SystemExit(
            f"Expected one duplicated recording (2 rows), found {duplicate_rows.size}."
        )
    dup = frame.iloc[duplicate_rows]
    if not (dup["id"].eq(DUPLICATE_SUBJECT_ID).all() and dup["class"].eq(1).all()):
        raise SystemExit(
            "The duplicate row is no longer subject "
            f"{DUPLICATE_SUBJECT_ID} class 1. Refusing to drop or relabel it."
        )

    feature_frame = frame.drop(columns=["id", "class"])
    features = feature_frame.apply(pd.to_numeric, errors="raise")
    return Recordings(
        X=features.to_numpy(dtype=np.float64),
        y=y.astype(np.int64),
        groups=groups.astype(np.int64),
        gender=frame["gender"].to_numpy(dtype=np.int64),
        duplicate_rows=duplicate_rows.astype(np.int64),
        feature_names=tuple(features.columns.astype(str)),
    )
