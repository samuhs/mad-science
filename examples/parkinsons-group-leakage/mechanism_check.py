"""How often the nearest training recording is the same person.

Features are standardized inside each training fold. The honest (subject)
split cannot place a person on both sides, so its rate is an invariant: zero.
The naive row split can, and same-person takes sit close together in this
feature space.
"""

from __future__ import annotations

import csv
import sys

import numpy as np
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler

from config import MECHANISM_CSV, N_SPLITS, RESULTS_DIR, SEEDS
from dataset import load_recordings


def _splits(protocol: str, seed: int, X, y, groups):
    if protocol == "naive":
        folder = StratifiedKFold(n_splits=N_SPLITS, shuffle=True, random_state=seed)
        return folder.split(X, y)
    folder = StratifiedGroupKFold(
        n_splits=N_SPLITS, shuffle=True, random_state=seed
    )
    return folder.split(X, y, groups)


def _same_subject_hits(X, groups, train_idx, test_idx) -> int:
    scaler = StandardScaler()
    train = scaler.fit_transform(X[train_idx])
    test = scaler.transform(X[test_idx])
    neighbors = NearestNeighbors(n_neighbors=1, algorithm="brute", metric="euclidean")
    neighbors.fit(train)
    nearest = neighbors.kneighbors(test, return_distance=False)[:, 0]
    return int(np.sum(groups[train_idx][nearest] == groups[test_idx]))


def run() -> dict[str, float]:
    data = load_recordings()
    totals = {protocol: {"hits": 0, "n": 0} for protocol in ("naive", "honest")}
    for seed in SEEDS:
        for protocol in ("naive", "honest"):
            for train_idx, test_idx in _splits(
                protocol, seed, data.X, data.y, data.groups
            ):
                hits = _same_subject_hits(data.X, data.groups, train_idx, test_idx)
                totals[protocol]["hits"] += hits
                totals[protocol]["n"] += int(test_idx.size)

    percents: dict[str, float] = {}
    for protocol, counts in totals.items():
        if counts["n"] == 0:
            raise SystemExit(f"No test rows for protocol {protocol}.")
        percents[protocol] = 100.0 * counts["hits"] / counts["n"]

    if percents["honest"] != 0.0:
        raise SystemExit(
            "Honest split produced a same-subject neighbour "
            f"({percents['honest']:.4f}%). Groups were not kept intact."
        )
    if percents["naive"] <= percents["honest"]:
        raise SystemExit("Naive nearest-neighbour rate should exceed the honest rate.")

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with MECHANISM_CSV.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["protocol", "same_subject_nearest_neighbour_pct"])
        for protocol in ("naive", "honest"):
            writer.writerow([protocol, f"{percents[protocol]:.6f}"])
    print(
        "Nearest train neighbour is the same subject: "
        f"naive {percents['naive']:.1f}%, honest {percents['honest']:.1f}%.",
        file=sys.stderr,
    )
    return percents


def main() -> None:
    run()


if __name__ == "__main__":
    main()
