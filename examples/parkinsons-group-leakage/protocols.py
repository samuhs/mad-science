"""Split protocols and models shared by the scripts and the notebooks."""

from __future__ import annotations

import warnings

import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from config import N_SPLITS

PROTOCOLS = ("naive", "honest")


def splits(protocol: str, seed: int, X, y, groups):
    """Folds of one repeat. Naive splits recordings; honest splits subjects."""
    if protocol == "naive":
        folder = StratifiedKFold(n_splits=N_SPLITS, shuffle=True, random_state=seed)
        return folder.split(X, y)
    if protocol == "honest":
        folder = StratifiedGroupKFold(n_splits=N_SPLITS, shuffle=True, random_state=seed)
        return folder.split(X, y, groups)
    raise ValueError(f"Unknown protocol {protocol!r}. Use one of {PROTOCOLS}.")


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


MODEL_FACTORIES = (
    ("dummy_prior", make_dummy),
    ("logistic_regression", make_logreg),
    ("hist_gradient_boosting", make_hgb),
)


def fit_model(name: str, model, features, labels):
    """Fit in place. A logistic regression that does not converge is an error."""
    if name == "logistic_regression":
        with warnings.catch_warnings():
            warnings.simplefilter("error", ConvergenceWarning)
            model.fit(features, labels)
    else:
        model.fit(features, labels)
    return model


def positive_proba(model, features) -> np.ndarray:
    """Probability of class 1."""
    proba = model.predict_proba(features)
    classes = model.classes_ if hasattr(model, "classes_") else model.named_steps["model"].classes_
    return proba[:, list(classes).index(1)]
