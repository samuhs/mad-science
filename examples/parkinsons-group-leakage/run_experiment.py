"""Naive row splits versus subject-disjoint splits on the UCI Parkinson's voices.

Naive protocol: StratifiedKFold on recordings, seeds 42..51.
Honest protocol: StratifiedGroupKFold on subject id, same seeds.
Logistic regression is scaled inside each training fold. HistGradientBoosting
is not scaled. The dummy prior is the mandatory trivial baseline.

Point estimates are the mean of the ten out-of-fold scores. 95% intervals are
a subject-level bootstrap (2000 resamples). Each resample is reused for every
model and both protocols, so the gap interval is paired.

``--summary-only`` reprints the saved aggregate summary and does not train.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys

from config import (
    BOOTSTRAP_SEED,
    DATASET_ID,
    MECHANISM_CSV,
    N_BOOTSTRAP,
    N_SPLITS,
    RESULTS_DIR,
    SEEDS,
    SUMMARY_CSV,
    SUMMARY_JSON,
)

BLOCKED_LINE = (
    "Blocked by /data-audit: recordings of the same subject appear in train and test."
)
HEADER = (
    "Parkinson's voice: subject leakage inflates AUC",
    "756 recordings, 252 subjects, 3 each. Mean of 10x5-fold.",
    "95% CI: paired subject bootstrap, 2000 resamples.",
    "naive = row split. honest = subject-disjoint split.",
)
MAX_COLUMNS = 80
AUC_MODELS = (
    ("hist_gradient_boosting", "HistGradientBoosting"),
    ("logistic_regression", "Logistic regression"),
)
BACC_MODELS = (
    ("hist_gradient_boosting", "HGB"),
    ("logistic_regression", "logreg"),
    ("dummy_prior", "dummy"),
)
CSV_FIELDS = (
    "dataset",
    "model",
    "metric",
    "protocol",
    "estimate",
    "ci_low",
    "ci_high",
    "gap",
    "gap_ci_low",
    "gap_ci_high",
)

if len(BLOCKED_LINE) > MAX_COLUMNS:
    raise RuntimeError(f"Blocked line is {len(BLOCKED_LINE)} columns.")


def _metric_line(label: str, estimate: float, low: float, high: float) -> str:
    return f"  {label:<6} {estimate:6.3f}  [{low:.3f}, {high:.3f}]"


def _gap_line(estimate: float, low: float, high: float) -> str:
    return f"  {'gap':<6} {estimate:+6.3f}  [{low:+.3f}, {high:+.3f}]"


def _bacc_line(name: str, naive: float, honest: float) -> str:
    return f"  {name:<6} naive {naive:.3f}   honest {honest:.3f}"


def _bar_line(label: str, percent: float) -> str:
    slots = 20
    filled = int(round(max(0.0, min(100.0, percent)) / 100.0 * slots))
    bar = "#" * filled + "." * (slots - filled)
    return f"  {label:<6} [{bar}] {percent:5.1f}%"


def format_summary(payload: dict, mechanism: dict[str, float] | None) -> str:
    """Plain-text summary. Every line is at most 80 characters. No color."""
    models = payload["models"]
    lines = list(HEADER)
    lines.append("")
    for key, title in AUC_MODELS:
        block = models[key]["roc_auc"]
        lines.append(f"{title} ROC AUC")
        for protocol in ("naive", "honest"):
            cell = block[protocol]
            lines.append(_metric_line(protocol, cell["estimate"], cell["ci_low"], cell["ci_high"]))
        gap = block["gap"]
        lines.append(_gap_line(gap["estimate"], gap["ci_low"], gap["ci_high"]))
        lines.append("")
    lines.append("Balanced accuracy")
    for key, name in BACC_MODELS:
        block = models[key]["balanced_accuracy"]
        lines.append(
            _bacc_line(name, block["naive"]["estimate"], block["honest"]["estimate"])
        )
    lines.append("")
    if mechanism is not None and "naive" in mechanism and "honest" in mechanism:
        lines.append("Same-subject nearest train neighbour")
        lines.append(_bar_line("naive", mechanism["naive"]))
        lines.append(_bar_line("honest", mechanism["honest"]))
    else:
        lines.append("Same-subject nearest train neighbour: not computed.")
    lines.append("")
    hgb = models["hist_gradient_boosting"]["roc_auc"]["gap"]
    logreg = models["logistic_regression"]["roc_auc"]["gap"]
    lines.append(
        "AUC gap > 0 in repeats: "
        f"HGB {hgb['n_positive']}/{hgb['n_repeats']}, "
        f"logreg {logreg['n_positive']}/{logreg['n_repeats']}."
    )
    lines.append(BLOCKED_LINE)
    text = "\n".join(lines) + "\n"
    for number, line in enumerate(text.splitlines(), start=1):
        if len(line) > MAX_COLUMNS:
            raise SystemExit(f"Summary line {number} is {len(line)} columns: {line}")
    return text


def load_mechanism() -> dict[str, float] | None:
    if not MECHANISM_CSV.exists():
        return None
    with MECHANISM_CSV.open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    return {row["protocol"]: float(row["same_subject_nearest_neighbour_pct"]) for row in rows}


def write_summary_csv(payload: dict) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with SUMMARY_CSV.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for model, _title in (
            ("dummy_prior", ""),
            ("logistic_regression", ""),
            ("hist_gradient_boosting", ""),
        ):
            for metric in ("roc_auc", "balanced_accuracy"):
                block = payload["models"][model][metric]
                gap = block["gap"]
                for protocol in ("naive", "honest"):
                    cell = block[protocol]
                    writer.writerow(
                        {
                            "dataset": payload["dataset"],
                            "model": model,
                            "metric": metric,
                            "protocol": protocol,
                            "estimate": f"{cell['estimate']:.6f}",
                            "ci_low": f"{cell['ci_low']:.6f}",
                            "ci_high": f"{cell['ci_high']:.6f}",
                            "gap": f"{gap['estimate']:.6f}",
                            "gap_ci_low": f"{gap['ci_low']:.6f}",
                            "gap_ci_high": f"{gap['ci_high']:.6f}",
                        }
                    )


def print_saved_summary() -> None:
    if not SUMMARY_JSON.exists():
        raise SystemExit(
            f"Missing {SUMMARY_JSON.name}. Run the experiment before --summary-only."
        )
    payload = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
    sys.stdout.write(format_summary(payload, load_mechanism()))


def _cell(estimate: float, low: float, high: float, per_repeat: list[float]) -> dict:
    return {
        "estimate": estimate,
        "ci_low": low,
        "ci_high": high,
        "per_repeat": per_repeat,
    }


def train() -> dict:
    """Fit every fold, bootstrap subjects, and return aggregate results only."""
    import inspect
    import platform
    import time
    import warnings

    import numpy as np
    from sklearn.dummy import DummyClassifier
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.exceptions import ConvergenceWarning
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import balanced_accuracy_score, brier_score_loss, roc_auc_score
    from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler

    import pandas
    import scipy
    import sklearn

    from dataset import load_recordings

    def weighted_roc_auc(y, score, w) -> float:
        mask = w > 0
        y_m = y[mask]
        score_m = score[mask]
        w_m = w[mask].astype(np.float64, copy=False)
        n_pos = float(np.sum(w_m[y_m == 1]))
        n_neg = float(np.sum(w_m[y_m == 0]))
        if n_pos <= 0.0 or n_neg <= 0.0:
            raise ValueError("both classes are required")
        order = np.argsort(score_m, kind="mergesort")
        y_m = y_m[order]
        score_m = score_m[order]
        w_m = w_m[order]
        change = np.empty(y_m.shape[0], dtype=bool)
        change[0] = True
        if y_m.shape[0] > 1:
            change[1:] = score_m[1:] != score_m[:-1]
        group = np.cumsum(change) - 1
        group_weight = np.bincount(group, weights=w_m)
        before = np.cumsum(group_weight) - group_weight
        avg_rank = before + (group_weight + 1.0) / 2.0
        pos_rank_sum = float(np.sum(avg_rank[group] * w_m * (y_m == 1)))
        return (pos_rank_sum - n_pos * (n_pos + 1.0) / 2.0) / (n_pos * n_neg)

    def weighted_balanced_accuracy(y, pred, w) -> float:
        w = w.astype(np.float64, copy=False)
        w_pos = float(np.sum(w[y == 1]))
        w_neg = float(np.sum(w[y == 0]))
        if w_pos <= 0.0 or w_neg <= 0.0:
            raise ValueError("both classes are required")
        tpr = float(np.sum(w[(y == 1) & (pred == 1)])) / w_pos
        tnr = float(np.sum(w[(y == 0) & (pred == 0)])) / w_neg
        return 0.5 * (tpr + tnr)

    def weighted_brier(y, proba, w) -> float:
        w = w.astype(np.float64, copy=False)
        total = float(np.sum(w))
        if total <= 0.0:
            raise ValueError("empty weights")
        return float(np.sum(w * (proba - y) ** 2) / total)

    def assert_metrics_match_sklearn() -> None:
        rng = np.random.default_rng(0)
        cases = []
        for n in (12, 40, 150):
            for _ in range(8):
                labels = rng.integers(0, 2, size=n)
                if np.unique(labels).size < 2:
                    continue
                scores = rng.random(n)
                # Force some ties, and some zero weights.
                scores[: n // 5] = scores[0]
                weights = rng.integers(0, 4, size=n).astype(np.float64)
                if np.sum(weights[labels == 1]) == 0 or np.sum(weights[labels == 0]) == 0:
                    weights[:] = 1.0
                cases.append((labels, scores, (scores >= 0.5).astype(np.int64), weights))
        if not cases:
            raise SystemExit("Metric self-check generated no cases.")
        for labels, scores, pred, weights in cases:
            auc = weighted_roc_auc(labels, scores, weights)
            auc_ref = float(roc_auc_score(labels, scores, sample_weight=weights))
            bacc = weighted_balanced_accuracy(labels, pred, weights)
            bacc_ref = float(balanced_accuracy_score(labels, pred, sample_weight=weights))
            brier = weighted_brier(labels, scores, weights)
            brier_ref = float(brier_score_loss(labels, scores, sample_weight=weights))
            if max(abs(auc - auc_ref), abs(bacc - bacc_ref), abs(brier - brier_ref)) > 1e-8:
                raise SystemExit(
                    "Fast metric disagreed with scikit-learn: "
                    f"auc {auc} vs {auc_ref}, bacc {bacc} vs {bacc_ref}, "
                    f"brier {brier} vs {brier_ref}."
                )

    def positive_proba(model, features) -> np.ndarray:
        proba = model.predict_proba(features)
        classes = model.classes_ if hasattr(model, "classes_") else model.named_steps["model"].classes_
        return proba[:, list(classes).index(1)]

    def make_dummy(seed: int) -> DummyClassifier:
        return DummyClassifier(strategy="prior", random_state=seed)

    def make_logreg(seed: int) -> Pipeline:
        return Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "model",
                    # sklearn 1.10 regularizes with alpha (alpha=1/C). alpha=1
                    # is L2 at the old C=1 default. Passing C warns on every fit.
                    LogisticRegression(
                        alpha=1.0,
                        l1_ratio=0.0,
                        solver="lbfgs",
                        max_iter=5000,
                        random_state=seed,
                    ),
                ),
            ]
        )

    def make_hgb(seed: int) -> HistGradientBoostingClassifier:
        return HistGradientBoostingClassifier(random_state=seed, early_stopping=False)

    def fit_model(name: str, model, features, labels):
        if name == "logistic_regression":
            with warnings.catch_warnings():
                warnings.simplefilter("error", ConvergenceWarning)
                model.fit(features, labels)
        else:
            model.fit(features, labels)
        return model

    def jsonable(value):
        if isinstance(value, dict):
            return {str(key): jsonable(item) for key, item in value.items()}
        if isinstance(value, (list, tuple)):
            return [jsonable(item) for item in value]
        if isinstance(value, np.generic):
            return value.item()
        if isinstance(value, (str, int, float, bool)) or value is None:
            return value
        return repr(value)

    if "shuffle" not in inspect.signature(StratifiedGroupKFold).parameters:
        raise SystemExit(
            "StratifiedGroupKFold has no shuffle in this scikit-learn. "
            "Repeating it would reuse one identical split."
        )

    assert_metrics_match_sklearn()
    data = load_recordings()
    # Published cohort: 81 women / 107 men with PD, 41 women / 23 men healthy.
    # Those counts are what label gender 0 as female and gender 1 as male.
    _subjects, first_row = np.unique(data.groups, return_index=True)
    cohort: dict[tuple[int, int], int] = {}
    for gender, label in zip(data.gender[first_row], data.y[first_row], strict=True):
        key = (int(gender), int(label))
        cohort[key] = cohort.get(key, 0) + 1
    expected_cohort = {(0, 0): 41, (0, 1): 81, (1, 0): 23, (1, 1): 107}
    if cohort != expected_cohort:
        raise SystemExit(f"Cohort counts {cohort} do not match Sakar et al. 2019.")

    factories = (
        ("dummy_prior", make_dummy),
        ("logistic_regression", make_logreg),
        ("hist_gradient_boosting", make_hgb),
    )
    model_params = {name: jsonable(factory(SEEDS[0]).get_params(deep=True)) for name, factory in factories}
    n_rows = int(data.y.shape[0])
    n_repeats = len(SEEDS)
    protocols = ("naive", "honest")
    proba = {
        name: {protocol: np.empty((n_repeats, n_rows)) for protocol in protocols}
        for name, _factory in factories
    }
    pred = {
        name: {protocol: np.empty((n_repeats, n_rows), dtype=np.int64) for protocol in protocols}
        for name, _factory in factories
    }
    overlap_hits = {protocol: 0 for protocol in protocols}
    overlap_n = {protocol: 0 for protocol in protocols}
    duplicate_separated = 0
    dup_a = int(data.duplicate_rows[0])
    dup_b = int(data.duplicate_rows[1])
    started = time.perf_counter()

    for protocol in protocols:
        for repeat, seed in enumerate(SEEDS):
            print(f"{protocol} seed {seed} ({repeat + 1}/{n_repeats})", file=sys.stderr, flush=True)
            if protocol == "naive":
                folder = StratifiedKFold(n_splits=N_SPLITS, shuffle=True, random_state=seed)
                folds = list(folder.split(data.X, data.y))
            else:
                folder = StratifiedGroupKFold(n_splits=N_SPLITS, shuffle=True, random_state=seed)
                folds = list(folder.split(data.X, data.y, data.groups))
            fold_of = np.full(n_rows, -1, dtype=np.int64)
            for fold_id, (train_idx, test_idx) in enumerate(folds):
                train_subjects = np.unique(data.groups[train_idx])
                test_subjects = np.unique(data.groups[test_idx])
                leaked = np.intersect1d(train_subjects, test_subjects)
                if protocol == "honest" and leaked.size:
                    raise SystemExit(f"Honest split leaked subjects at seed {seed}.")
                overlap_hits[protocol] += int(np.isin(data.groups[test_idx], train_subjects).sum())
                overlap_n[protocol] += int(test_idx.size)
                fold_of[test_idx] = fold_id
                for name, factory in factories:
                    model = fit_model(name, factory(seed), data.X[train_idx], data.y[train_idx])
                    scored = positive_proba(model, data.X[test_idx])
                    guessed = np.asarray(model.predict(data.X[test_idx]), dtype=np.int64)
                    proba[name][protocol][repeat, test_idx] = scored
                    pred[name][protocol][repeat, test_idx] = guessed
            if np.any(fold_of < 0):
                raise SystemExit(f"{protocol} seed {seed} left rows out of every test fold.")
            if protocol == "naive" and fold_of[dup_a] != fold_of[dup_b]:
                duplicate_separated += 1
            if protocol == "honest" and fold_of[dup_a] != fold_of[dup_b]:
                raise SystemExit("Honest split separated the duplicate subject-37 rows.")

    ones = np.ones(n_rows, dtype=np.float64)
    for name, _factory in factories:
        for protocol in protocols:
            for repeat in range(n_repeats):
                scores = proba[name][protocol][repeat]
                guesses = pred[name][protocol][repeat]
                if not np.isfinite(scores).all() or not np.isin(guesses, (0, 1)).all():
                    raise SystemExit(f"Non-finite scores for {name} {protocol}.")
                ref = float(roc_auc_score(data.y, scores))
                got = weighted_roc_auc(data.y, scores, ones)
                if abs(ref - got) > 1e-8:
                    raise SystemExit(f"OOF AUC mismatch for {name} {protocol}: {got} vs {ref}")

    subject_index = np.unique(data.groups, return_inverse=True)[1]
    n_subjects = int(subject_index.max()) + 1
    draws = np.random.default_rng(BOOTSTRAP_SEED).integers(
        0, n_subjects, size=(N_BOOTSTRAP, n_subjects)
    )
    metric_names = ("roc_auc", "balanced_accuracy", "brier")

    def score_repeat(name: str, protocol: str, repeat: int, weights) -> tuple[float, float, float]:
        scores = proba[name][protocol][repeat]
        guesses = pred[name][protocol][repeat]
        return (
            weighted_roc_auc(data.y, scores, weights),
            weighted_balanced_accuracy(data.y, guesses, weights),
            weighted_brier(data.y, scores, weights),
        )

    point: dict = {name: {protocol: {metric: [] for metric in metric_names} for protocol in protocols} for name, _f in factories}
    for name, _factory in factories:
        for protocol in protocols:
            for repeat in range(n_repeats):
                auc, bacc, brier = score_repeat(name, protocol, repeat, ones)
                point[name][protocol]["roc_auc"].append(auc)
                point[name][protocol]["balanced_accuracy"].append(bacc)
                point[name][protocol]["brier"].append(brier)

    boot = {
        name: {
            protocol: {metric: np.empty(N_BOOTSTRAP) for metric in metric_names}
            for protocol in protocols
        }
        for name, _factory in factories
    }
    print(f"bootstrap {N_BOOTSTRAP} subject resamples", file=sys.stderr, flush=True)
    for draw_id, draw in enumerate(draws):
        if draw_id % 500 == 0:
            print(f"  resample {draw_id}/{N_BOOTSTRAP}", file=sys.stderr, flush=True)
        counts = np.bincount(draw, minlength=n_subjects)
        weights = counts[subject_index].astype(np.float64)
        for name, _factory in factories:
            for protocol in protocols:
                aucs = np.empty(n_repeats)
                baccs = np.empty(n_repeats)
                briers = np.empty(n_repeats)
                for repeat in range(n_repeats):
                    aucs[repeat], baccs[repeat], briers[repeat] = score_repeat(
                        name, protocol, repeat, weights
                    )
                boot[name][protocol]["roc_auc"][draw_id] = float(aucs.mean())
                boot[name][protocol]["balanced_accuracy"][draw_id] = float(baccs.mean())
                boot[name][protocol]["brier"][draw_id] = float(briers.mean())

    def ci(samples: np.ndarray) -> tuple[float, float]:
        if not np.isfinite(samples).all():
            raise SystemExit("Bootstrap produced a non-finite metric.")
        low, high = np.quantile(samples, [0.025, 0.975], method="linear")
        return float(low), float(high)

    def pack_metric(name: str, metric: str) -> dict:
        packed = {}
        for protocol in protocols:
            repeats = [float(value) for value in point[name][protocol][metric]]
            low, high = ci(boot[name][protocol][metric])
            packed[protocol] = _cell(float(np.mean(repeats)), low, high, repeats)
        gap_repeats = [
            naive - honest
            for naive, honest in zip(
                packed["naive"]["per_repeat"],
                packed["honest"]["per_repeat"],
                strict=True,
            )
        ]
        gap_samples = boot[name]["naive"][metric] - boot[name]["honest"][metric]
        gap_low, gap_high = ci(gap_samples)
        n_positive = int(sum(value > 0.0 for value in gap_repeats))
        p_value = float((np.sum(gap_samples <= 0.0) + 1) / (gap_samples.size + 1))
        packed["gap"] = {
            "estimate": packed["naive"]["estimate"] - packed["honest"]["estimate"],
            "ci_low": gap_low,
            "ci_high": gap_high,
            "per_repeat": gap_repeats,
            "n_positive": n_positive,
            "n_repeats": n_repeats,
            "one_sided_bootstrap_p": p_value,
        }
        return packed

    models_payload = {}
    for name, _factory in factories:
        models_payload[name] = {
            "roc_auc": pack_metric(name, "roc_auc"),
            "balanced_accuracy": pack_metric(name, "balanced_accuracy"),
        }

    def class_rates(name: str, protocol: str) -> dict[str, float]:
        tpr, tnr = [], []
        for repeat in range(n_repeats):
            guesses = pred[name][protocol][repeat]
            positive = data.y == 1
            negative = data.y == 0
            tpr.append(float(np.mean(guesses[positive] == 1)))
            tnr.append(float(np.mean(guesses[negative] == 0)))
        return {
            "tpr_mean": float(np.mean(tpr)),
            "tnr_mean": float(np.mean(tnr)),
            "fnr_mean": float(1.0 - np.mean(tpr)),
            "fpr_mean": float(1.0 - np.mean(tnr)),
        }

    def gender_auc(name: str) -> dict:
        slices = {}
        for code, label in ((0, "female"), (1, "male")):
            mask = data.gender == code
            slices[label] = {}
            for protocol in protocols:
                repeats = [
                    weighted_roc_auc(data.y[mask], proba[name][protocol][repeat][mask], np.ones(int(mask.sum())))
                    for repeat in range(n_repeats)
                ]
                slices[label][protocol] = {
                    "estimate": float(np.mean(repeats)),
                    "repeat_min": float(np.min(repeats)),
                    "repeat_max": float(np.max(repeats)),
                    "per_repeat": [float(value) for value in repeats],
                }
            naive_reps = slices[label]["naive"]["per_repeat"]
            honest_reps = slices[label]["honest"]["per_repeat"]
            gaps = [naive - honest for naive, honest in zip(naive_reps, honest_reps, strict=True)]
            slices[label]["gap"] = {
                "estimate": slices[label]["naive"]["estimate"] - slices[label]["honest"]["estimate"],
                "n_positive": int(sum(value > 0.0 for value in gaps)),
                "n_repeats": n_repeats,
            }
        return slices

    brier_payload = {}
    for name in ("logistic_regression", "hist_gradient_boosting", "dummy_prior"):
        brier_payload[name] = pack_metric(name, "brier")

    elapsed = time.perf_counter() - started
    print(f"experiment finished in {elapsed:.1f}s", file=sys.stderr, flush=True)
    return {
        "dataset": DATASET_ID,
        "n_rows": n_rows,
        "n_subjects": int(np.unique(data.groups).size),
        "n_features": int(data.X.shape[1]),
        "seeds": list(SEEDS),
        "n_splits": N_SPLITS,
        "n_bootstrap": N_BOOTSTRAP,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "bootstrap": (
            "Subject resample with replacement. Statistic is the mean of the "
            "ten repeat scores. Gap uses the same subject draws for both "
            "protocols. Interval is the 2.5 and 97.5 percentiles (linear)."
        ),
        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "pandas": pandas.__version__,
            "scikit-learn": sklearn.__version__,
        },
        "model_params": model_params,
        "runtime_seconds": elapsed,
        "split_audit": {
            "naive": {
                "test_recordings_with_subject_in_train": overlap_hits["naive"] / overlap_n["naive"],
                "duplicate_pair_separated_repeats": duplicate_separated,
                "n_repeats": n_repeats,
            },
            "honest": {
                "test_recordings_with_subject_in_train": overlap_hits["honest"] / overlap_n["honest"],
            },
        },
        "cohort_subjects": {
            "female_healthy": expected_cohort[(0, 0)],
            "female_pd": expected_cohort[(0, 1)],
            "male_healthy": expected_cohort[(1, 0)],
            "male_pd": expected_cohort[(1, 1)],
        },
        "models": models_payload,
        "diagnostics": {
            "brier": brier_payload,
            "class_rates": {
                name: {protocol: class_rates(name, protocol) for protocol in protocols}
                for name, _factory in factories
            },
            "roc_auc_by_gender": {
                "hist_gradient_boosting": gender_auc("hist_gradient_boosting"),
                "logistic_regression": gender_auc("logistic_regression"),
            },
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--summary-only",
        action="store_true",
        help="Print the saved summary. Does not train or read the dataset.",
    )
    args = parser.parse_args()
    if args.summary_only:
        print_saved_summary()
        return
    payload = train()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    write_summary_csv(payload)
    # The Makefile prints the summary after the width test, as the last frame.
    print(f"wrote {SUMMARY_CSV.name} and {SUMMARY_JSON.name}", file=sys.stderr)


if __name__ == "__main__":
    main()
