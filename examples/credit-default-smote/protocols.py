"""Folds, models, resampling arms and the threshold rule."""

from __future__ import annotations

import warnings

import numpy as np
from imblearn.over_sampling import SMOTE, RandomOverSampler
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_curve
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.preprocessing import StandardScaler

from config import N_SPLITS, SMOTE_NEIGHBORS, THRESHOLD_HOLDOUT

MODELS = ("hist_gradient_boosting", "logistic_regression")
ARMS = ("baseline", "smote", "random_oversampling")


def folds(X, y, seed: int):
    return StratifiedKFold(n_splits=N_SPLITS, shuffle=True, random_state=seed).split(X, y)


def make_model(name: str, seed: int):
    if name == "hist_gradient_boosting":
        return HistGradientBoostingClassifier(random_state=seed, early_stopping=False)
    if name == "logistic_regression":
        return LogisticRegression(max_iter=5000, random_state=seed)
    raise ValueError(f"Unknown model {name!r}.")


def resample(arm: str, X, y, seed: int):
    """Balance the classes to 1:1. Call it on training rows only."""
    if arm == "baseline":
        return X, y
    if arm == "smote":
        return SMOTE(k_neighbors=SMOTE_NEIGHBORS, random_state=seed).fit_resample(X, y)
    if arm == "random_oversampling":
        return RandomOverSampler(random_state=seed).fit_resample(X, y)
    raise ValueError(f"Unknown arm {arm!r}.")


def fit(model_name: str, arm: str, X, y, seed: int):
    """Scale, resample and fit on the given training rows. Return a scorer."""
    scaler = StandardScaler().fit(X)
    X_fit, y_fit = resample(arm, scaler.transform(X), y, seed)
    with warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        model = make_model(model_name, seed).fit(X_fit, y_fit)
    return lambda rows: model.predict_proba(scaler.transform(rows))[:, 1]


def tune_threshold(model_name: str, arm: str, X, y, seed: int) -> float:
    """Threshold with the best balanced accuracy on a holdout of the training rows."""
    fit_idx, hold_idx = train_test_split(
        np.arange(len(y)), test_size=THRESHOLD_HOLDOUT, stratify=y, random_state=seed
    )
    score = fit(model_name, arm, X[fit_idx], y[fit_idx], seed)
    fpr, tpr, thresholds = roc_curve(y[hold_idx], score(X[hold_idx]))
    return float(thresholds[np.argmax(tpr - fpr)])
