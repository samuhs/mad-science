"""Load the UCI credit table and check its contract."""

from __future__ import annotations

import warnings
from dataclasses import dataclass

import numpy as np
import pandas as pd

from config import N_DUPLICATES, N_ROWS, SENSITIVE, TARGET, XLS_PATH, XLS_SHA256
from download_data import sha256


@dataclass(frozen=True)
class Clients:
    """One row per client, exact duplicates removed. `sex` is for slices only."""

    X: np.ndarray
    y: np.ndarray
    sex: np.ndarray
    credit_limit: np.ndarray
    feature_names: tuple[str, ...]


def read_table() -> pd.DataFrame:
    """The published table, unchanged."""
    if not XLS_PATH.exists() or sha256(XLS_PATH) != XLS_SHA256:
        raise SystemExit("Missing or changed XLS. Run download_data.py first.")
    with warnings.catch_warnings():
        # The pinned pandas warns that xlrd support will end in a later version.
        warnings.simplefilter("ignore")
        frame = pd.read_excel(XLS_PATH, header=1, engine="xlrd")
    if len(frame) != N_ROWS or not frame["ID"].is_unique or frame.isna().any().any():
        raise SystemExit("The table does not match the contract (rows, ID or missing values).")
    if set(frame[TARGET].unique()) != {0, 1}:
        raise SystemExit("The target must be 0 or 1.")
    return frame


def load_clients() -> Clients:
    frame = read_table().drop(columns="ID")
    unique = frame.drop_duplicates()
    if len(frame) - len(unique) != N_DUPLICATES:
        raise SystemExit(f"Expected {N_DUPLICATES} duplicate rows.")
    features = unique.drop(columns=[TARGET, *SENSITIVE])
    return Clients(
        X=features.to_numpy(dtype=np.float64),
        y=unique[TARGET].to_numpy(dtype=np.int64),
        sex=unique["SEX"].to_numpy(dtype=np.int64),
        credit_limit=unique["LIMIT_BAL"].to_numpy(dtype=np.float64),
        feature_names=tuple(features.columns),
    )
