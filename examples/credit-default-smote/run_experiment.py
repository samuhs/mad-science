"""SMOTE against the same model on the original data, UCI credit default table.

Writes aggregates to results/. ``--summary-only`` reprints them without training.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys

from config import (
    BOOTSTRAP_SEED,
    LOW_PREVALENCE,
    MIN_GAIN,
    N_BOOTSTRAP,
    N_JOBS,
    N_SPLITS,
    RESULTS_DIR,
    SEEDS,
    SUMMARY_CSV,
    SUMMARY_JSON,
)

MODEL_LABELS = {
    "hist_gradient_boosting": "HistGradientBoosting",
    "logistic_regression": "Logistic regression",
}


def verdict(low: float, high: float) -> str:
    """The decision rule of the experiment doc, on the primary interval."""
    if low > MIN_GAIN:
        return "Hypothesis Supported"
    if high < MIN_GAIN:
        return "Hypothesis Refuted"
    return "Inconclusive"


def format_summary(payload: dict) -> str:
    lines = [
        "Credit default: does SMOTE improve the ranking?",
        f"{payload['n_clients']} clients, {100 * payload['default_rate']:.1f}% default. Mean of {len(payload['seeds'])}x{N_SPLITS}-fold.",
        f"95% CI: paired client bootstrap, {payload['n_bootstrap']} resamples.",
    ]
    for model, label in MODEL_LABELS.items():
        arms = payload["main"][model]
        gap = arms["gaps"]["smote"]["average_precision"]
        lines += ["", f"{label} average precision"]
        for arm, name in (("baseline", "baseline"), ("smote", "SMOTE")):
            cell = arms["arms"][arm]["average_precision"]
            lines.append(f"  {name:<9}{cell['estimate']:.3f}  [{cell['ci_low']:.3f}, {cell['ci_high']:.3f}]")
        lines.append(f"  {'gap':<8}{gap['estimate']:+.3f}  [{gap['ci_low']:+.3f}, {gap['ci_high']:+.3f}]")
    hgb = payload["main"]["hist_gradient_boosting"]["arms"]
    lines += ["", "HistGradientBoosting            baseline   SMOTE"]
    for metric, name in (
        ("balanced_accuracy_0.5", "Balanced accuracy, cut at 0.5"),
        ("balanced_accuracy_tuned", "Balanced accuracy, tuned cut"),
        ("brier", "Brier score (lower is better)"),
        ("mean_predicted", "Mean predicted default rate"),
    ):
        values = [hgb[arm][metric]["estimate"] for arm in ("baseline", "smote")]
        lines.append(f"  {name:<30}{values[0]:>7.3f} {values[1]:>7.3f}")
    lines += ["", f"Minimum meaningful gain: {MIN_GAIN:+.2f}. Verdict: {payload['verdict']}."]
    return "\n".join(lines) + "\n"


def write_csv(payload: dict) -> None:
    fields = ("setting", "model", "arm", "metric", "estimate", "ci_low", "ci_high", "gap", "gap_ci_low", "gap_ci_high")
    with SUMMARY_CSV.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(fields)
        for setting in ("main", "low_prevalence"):
            for model, block in payload[setting].items():
                for arm, metrics in block["arms"].items():
                    for metric, cell in metrics.items():
                        gap = block["gaps"].get(arm, {}).get(metric)
                        values = [cell["estimate"], cell["ci_low"], cell["ci_high"]]
                        values += [gap["estimate"], gap["ci_low"], gap["ci_high"]] if gap else [None] * 3
                        writer.writerow(
                            [setting, model, arm, metric]
                            + ["" if value is None else f"{value:.6f}" for value in values]
                        )


def fit_unit(data, rows, model: str, arm: str, repeat: int) -> dict:
    """Out-of-fold scores and labels of one model, arm and repeat."""
    import numpy as np
    from sklearn.metrics import average_precision_score

    from protocols import fit, folds, tune_threshold

    seed = SEEDS[repeat]
    X, y = data.X[rows], data.y[rows]
    score, label = np.full(len(y), np.nan), np.zeros(len(y), dtype=int)
    fold_ap, train_ap, thresholds = [], [], []
    for train, test in folds(X, y, seed):
        threshold = tune_threshold(model, arm, X[train], y[train], seed)
        predict = fit(model, arm, X[train], y[train], seed)
        score[test] = predict(X[test])
        label[test] = score[test] >= threshold
        fold_ap.append(float(average_precision_score(y[test], score[test])))
        train_ap.append(float(average_precision_score(y[train], predict(X[train]))))
        thresholds.append(threshold)
    if np.isnan(score).any():
        raise SystemExit("A client was left out of every test fold.")
    return {"rows": rows, "score": score, "label": label, "fold_ap": fold_ap, "train_ap": train_ap, "thresholds": thresholds}


def bootstrap_unit(unit: dict, y_all, groups: dict) -> dict:
    """Metrics per draw: row 0 is the full sample, the rest are resamples of clients."""
    import numpy as np

    from metrics import weighted_metrics

    rng = np.random.default_rng(BOOTSTRAP_SEED)
    n, rows = len(y_all), unit["rows"]
    out: dict[str, list] = {name: [] for name in groups}
    batch = 50
    for start in range(0, N_BOOTSTRAP + 1, batch):
        size = min(batch, N_BOOTSTRAP + 1 - start)
        weights = np.array([
            np.ones(n) if start + i == 0 else np.bincount(rng.integers(0, n, n), minlength=n) for i in range(size)
        ])[:, rows].astype(float)
        for name, member in groups.items():
            keep = np.flatnonzero(member[rows])
            values = weighted_metrics(y_all[rows][keep], unit["score"][keep], unit["label"][keep], weights[:, keep])
            mean_predicted = weights[:, keep] @ unit["score"][keep] / weights[:, keep].sum(axis=1)
            out[name].append(np.column_stack([values, mean_predicted]))
    return {name: np.vstack(parts) for name, parts in out.items()}


def summarize(per_repeat) -> dict:
    """Mean over repeats, with the percentile interval of the resamples."""
    import numpy as np

    mean = np.mean(per_repeat, axis=0)
    low, high = np.percentile(mean[1:], [2.5, 97.5])
    return {
        "estimate": float(mean[0]),
        "ci_low": float(low),
        "ci_high": float(high),
        "per_repeat": [float(values[0]) for values in per_repeat],
    }


def calibration(units: list[dict], y) -> list[dict]:
    """Ten bins with equal counts, pooled over repeats. Aggregates only."""
    import numpy as np

    score = np.concatenate([unit["score"] for unit in units])
    truth = np.concatenate([y[unit["rows"]] for unit in units])
    return [
        {"mean_predicted": float(score[part].mean()), "observed_rate": float(truth[part].mean()), "n": int(part.size)}
        for part in np.array_split(np.argsort(score, kind="stable"), 10)
    ]


def dummy_floor(data) -> dict:
    """Prior dummy on the locked folds: the score a model gets without learning."""
    import numpy as np
    from sklearn.dummy import DummyClassifier
    from sklearn.metrics import average_precision_score, roc_auc_score

    from protocols import folds

    scores: dict[str, list[float]] = {"average_precision": [], "roc_auc": []}
    for seed in SEEDS:
        for train, test in folds(data.X, data.y, seed):
            dummy = DummyClassifier(strategy="prior").fit(data.X[train], data.y[train])
            score = dummy.predict_proba(data.X[test])[:, 1]
            scores["average_precision"].append(average_precision_score(data.y[test], score))
            scores["roc_auc"].append(roc_auc_score(data.y[test], score))
    return {metric: float(np.mean(values)) for metric, values in scores.items()}


def train() -> dict:
    import time

    import numpy as np
    from joblib import Parallel, delayed

    from dataset import load_clients
    from metrics import METRICS, check_against_sklearn
    from protocols import ARMS, MODELS

    check_against_sklearn()
    started = time.perf_counter()
    data = load_clients()
    n = len(data.y)
    everyone = np.arange(n)
    names = (*METRICS, "mean_predicted")

    tertile = np.digitize(data.credit_limit, np.quantile(data.credit_limit, [1 / 3, 2 / 3]), right=True)
    slices = {
        "sex: male": data.sex == 1,
        "sex: female": data.sex == 2,
        "credit limit: low": tertile == 0,
        "credit limit: middle": tertile == 1,
        "credit limit: high": tertile == 2,
    }

    # 5% check: keep every non-defaulter and a random part of the defaulters.
    negatives, positives = np.flatnonzero(data.y == 0), np.flatnonzero(data.y == 1)
    n_keep = round(len(negatives) * LOW_PREVALENCE / (1 - LOW_PREVALENCE))
    low_rows = [
        np.sort(np.concatenate([negatives, np.random.default_rng(seed).choice(positives, n_keep, replace=False)]))
        for seed in SEEDS
    ]

    jobs = [("main", m, a, r, everyone) for m in MODELS for a in ARMS for r in range(len(SEEDS))]
    jobs += [("low_prevalence", MODELS[0], a, r, low_rows[r]) for a in ARMS[:2] for r in range(len(SEEDS))]
    print(f"fitting {len(jobs)} units", file=sys.stderr, flush=True)
    with Parallel(n_jobs=N_JOBS) as pool:
        units = pool(delayed(fit_unit)(data, rows, m, a, r) for _s, m, a, r, rows in jobs)
        print(f"bootstrap {N_BOOTSTRAP} resamples", file=sys.stderr, flush=True)
        groups = [
            {"all": np.ones(n, bool), **(slices if s == "main" and m == MODELS[0] and a != ARMS[2] else {})}
            for s, m, a, _r, _rows in jobs
        ]
        draws = pool(delayed(bootstrap_unit)(u, data.y, g) for u, g in zip(units, groups, strict=True))
    by_key = {job[:4]: (unit, draw) for job, unit, draw in zip(jobs, units, draws, strict=True)}

    def cells(setting, model, arm, group="all", minus=None) -> dict:
        repeats = range(len(SEEDS))
        values = [by_key[setting, model, arm, r][1][group] for r in repeats]
        if minus:
            values = [v - by_key[setting, model, minus, r][1][group] for v, r in zip(values, repeats, strict=True)]
        return {name: summarize([v[:, i] for v in values]) for i, name in enumerate(names)}

    def block(setting, model, arms) -> dict:
        def units_of(arm):
            return [by_key[setting, model, arm, r][0] for r in range(len(SEEDS))]

        return {
            "arms": {arm: cells(setting, model, arm) for arm in arms},
            "gaps": {arm: cells(setting, model, arm, minus="baseline") for arm in arms if arm != "baseline"},
            "fold_average_precision": {arm: [u["fold_ap"] for u in units_of(arm)] for arm in arms},
            "train_average_precision": {arm: float(np.mean([u["train_ap"] for u in units_of(arm)])) for arm in arms},
            "thresholds": {arm: [u["thresholds"] for u in units_of(arm)] for arm in arms},
            "calibration": {arm: calibration(units_of(arm), data.y) for arm in arms},
        }

    payload = {
        "dataset": "uci_default_of_credit_card_clients",
        "n_clients": n,
        "n_features": data.X.shape[1],
        "default_rate": float(data.y.mean()),
        "seeds": list(SEEDS),
        "n_bootstrap": N_BOOTSTRAP,
        "min_gain": MIN_GAIN,
        "dummy": dummy_floor(data),
        "main": {model: block("main", model, ARMS) for model in MODELS},
        "low_prevalence": {MODELS[0]: block("low_prevalence", MODELS[0], ARMS[:2])},
        "low_prevalence_clients": int(len(low_rows[0])),
        "slices": {
            name: {
                "n": int(member.sum()),
                "default_rate": float(data.y[member].mean()),
                "baseline": cells("main", MODELS[0], "baseline", name)["average_precision"],
                "gap": cells("main", MODELS[0], "smote", name, minus="baseline")["average_precision"],
            }
            for name, member in slices.items()
        },
    }
    primary = payload["main"][MODELS[0]]["gaps"]["smote"]["average_precision"]
    payload["verdict"] = verdict(primary["ci_low"], primary["ci_high"])
    payload["runtime_seconds"] = round(time.perf_counter() - started, 1)
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary-only", action="store_true", help="reprint the saved results")
    if not parser.parse_args().summary_only:
        payload = train()
        RESULTS_DIR.mkdir(exist_ok=True)
        SUMMARY_JSON.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
        write_csv(payload)
    if not SUMMARY_JSON.exists():
        raise SystemExit("No saved results. Run the experiment before --summary-only.")
    sys.stdout.write(format_summary(json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))))


if __name__ == "__main__":
    main()
