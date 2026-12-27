"""Optional local CatBoost training for bounded numeric datasets."""

from __future__ import annotations

import math
from typing import Any

_CATBOOST_AVAILABLE = False
_CATBOOST_IMPORT_ERROR = None
try:
    from catboost import CatBoostClassifier, CatBoostRegressor
    _CATBOOST_AVAILABLE = True
except (ImportError, OSError) as exc:
    CatBoostClassifier = None
    CatBoostRegressor = None
    _CATBOOST_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"

_MAX_ROWS = 5000
_MAX_FEATURES = 256
_MAX_ITERATIONS = 500
_MAX_DEPTH = 10
_MAX_PREDICTIONS = 1000


def _catboost_components():
    if not _CATBOOST_AVAILABLE:
        raise RuntimeError("CatBoost is unavailable; install the optional `catboost` extra")
    return CatBoostClassifier, CatBoostRegressor


def _plain_value(value: Any) -> Any:
    if hasattr(value, "item"):
        value = value.item()
    return value


def catboost_tool(
    op: str = "info",
    X: list[list[int | float]] | None = None,
    y: list[Any] | None = None,
    task: str = "regression",
    iterations: int = 100,
    depth: int = 6,
) -> dict[str, Any]:
    """Fit a bounded local CatBoost model and return in-sample predictions."""
    if op == "info":
        return {
            "name": "CatBoost",
            "repo": "https://github.com/catboost/catboost",
            "license": "Apache-2.0",
            "available": _CATBOOST_AVAILABLE,
            "import_error": _CATBOOST_IMPORT_ERROR,
            "network": "not used",
            "capabilities": ["fit_predict"],
        }
    if op != "fit_predict":
        raise ValueError("op must be one of: info, fit_predict")
    if not isinstance(task, str) or task not in {"classification", "regression"}:
        raise ValueError("task must be classification or regression")
    if isinstance(iterations, bool) or not isinstance(iterations, int) or not 1 <= iterations <= _MAX_ITERATIONS:
        raise ValueError(f"iterations must be an integer from 1 to {_MAX_ITERATIONS}")
    if isinstance(depth, bool) or not isinstance(depth, int) or not 1 <= depth <= _MAX_DEPTH:
        raise ValueError(f"depth must be an integer from 1 to {_MAX_DEPTH}")
    if not isinstance(X, list) or not 2 <= len(X) <= _MAX_ROWS:
        raise ValueError(f"X must contain 2 to {_MAX_ROWS} feature rows")
    if not isinstance(y, list) or len(y) != len(X):
        raise ValueError("y must be a label/target list matching X")

    feature_count = None
    matrix: list[list[float]] = []
    for row_index, row in enumerate(X):
        if not isinstance(row, list) or not 1 <= len(row) <= _MAX_FEATURES:
            raise ValueError(f"X row {row_index} must have 1 to {_MAX_FEATURES} numeric features")
        if feature_count is None:
            feature_count = len(row)
        elif len(row) != feature_count:
            raise ValueError("all X rows must have the same number of features")
        if any(
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            for value in row
        ):
            raise ValueError(f"X row {row_index} contains a non-finite numeric feature")
        matrix.append([float(value) for value in row])

    if task == "regression":
        if any(
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            for value in y
        ):
            raise ValueError("regression targets must be finite numeric values")
        targets = [float(value) for value in y]
    else:
        if any(not isinstance(value, (str, int, bool)) for value in y):
            raise ValueError("classification labels must be strings, integers, or booleans")
        if len(set(y)) < 2:
            raise ValueError("classification requires at least two distinct labels")
        targets = y

    classifier, regressor = _catboost_components()
    estimator_class = classifier if task == "classification" else regressor
    estimator = estimator_class(
        iterations=iterations,
        depth=depth,
        verbose=False,
        allow_writing_files=False,
        thread_count=1,
        random_seed=42,
    )
    estimator.fit(matrix, targets)
    raw_predictions = estimator.predict(matrix)
    predictions = []
    for prediction in raw_predictions[:_MAX_PREDICTIONS]:
        if hasattr(prediction, "__len__") and not isinstance(prediction, (str, bytes)):
            prediction = prediction[0]
        predictions.append(_plain_value(prediction))
    importance = estimator.get_feature_importance()
    return {
        "task": task,
        "rows_trained": len(matrix),
        "feature_count": feature_count,
        "evaluation": "in-sample only; not a generalization score",
        "predictions": predictions,
        "predictions_truncated": len(matrix) > _MAX_PREDICTIONS,
        "feature_importance": [
            {"feature_index": index, "importance": float(score)}
            for index, score in enumerate(importance)
        ],
    }


__all__ = ["catboost_tool"]
