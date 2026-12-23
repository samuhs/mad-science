"""Weighted metrics for many bootstrap draws at once, checked against scikit-learn."""

from __future__ import annotations

import numpy as np

METRICS = ("average_precision", "roc_auc", "brier", "balanced_accuracy_0.5", "balanced_accuracy_tuned")


def weighted_metrics(y, score, label, weights) -> np.ndarray:
    """One row per draw in ``weights`` (draws x clients), one column per metric."""
    order = np.argsort(-score, kind="stable")
    ends = np.flatnonzero(np.append(np.diff(score[order]) != 0, True))
    w_sorted = weights[:, order]
    tp = np.cumsum(w_sorted * y[order], axis=1)[:, ends]
    seen = np.cumsum(w_sorted, axis=1)[:, ends]
    n_pos, n_all = tp[:, -1:], seen[:, -1:]
    zero = np.zeros_like(n_pos)
    recall_step = np.diff(tp, axis=1, prepend=zero) / n_pos
    precision = np.divide(tp, seen, out=np.zeros_like(tp), where=seen > 0)
    tpr = np.hstack([zero, tp / n_pos])
    fpr = np.hstack([zero, (seen - tp) / (n_all - n_pos)])
    pos, neg = weights @ y, weights @ (1 - y)

    def balanced(predicted):
        return 0.5 * (weights @ (y * predicted) / pos + weights @ ((1 - y) * (1 - predicted)) / neg)

    return np.column_stack([
        (precision * recall_step).sum(axis=1),
        (np.diff(fpr, axis=1) * (tpr[:, 1:] + tpr[:, :-1]) / 2).sum(axis=1),
        weights @ (score - y) ** 2 / weights.sum(axis=1),
        balanced((score >= 0.5).astype(int)),
        balanced(label),
    ])


def check_against_sklearn() -> None:
    from sklearn.metrics import average_precision_score, balanced_accuracy_score, brier_score_loss, roc_auc_score

    rng = np.random.default_rng(0)
    for n in (30, 200):
        y = rng.integers(0, 2, n)
        score = np.round(rng.random(n), 1)  # rounded, so that ties exist
        label = (score >= 0.3).astype(int)
        weights = rng.integers(0, 4, (4, n)).astype(float)
        got = weighted_metrics(y, score, label, weights)
        for row, w in zip(got, weights, strict=True):
            expected = [
                average_precision_score(y, score, sample_weight=w),
                roc_auc_score(y, score, sample_weight=w),
                brier_score_loss(y, score, sample_weight=w),
                balanced_accuracy_score(y, score >= 0.5, sample_weight=w),
                balanced_accuracy_score(y, label, sample_weight=w),
            ]
            if not np.allclose(row, expected, atol=1e-10):
                raise SystemExit(f"Metric mismatch: {row} vs {expected}")
