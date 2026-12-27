"""Bounded, optional runtime adapter for the official scikit-learn package."""
from __future__ import annotations

from typing import Any

from brain.official_ml_validation import parse_matrix, parse_targets, plain

_MODEL_NAMES = {
    "decision_tree_classifier",
    "knn_classifier",
    "linear_regression",
    "logistic_regression",
    "random_forest_classifier",
}


def _load_models(training_rows: int):
    try:
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.linear_model import LinearRegression, LogisticRegression
        from sklearn.neighbors import KNeighborsClassifier
        from sklearn.tree import DecisionTreeClassifier
    except (ImportError, OSError) as exc:
        raise RuntimeError(
            "Official scikit-learn runtime is unavailable; install the optional "
            "`sklearn-official` extra"
        ) from exc
    return {
        "decision_tree_classifier": lambda: DecisionTreeClassifier(
            max_depth=10, random_state=42
        ),
        "knn_classifier": lambda: KNeighborsClassifier(
            n_neighbors=min(5, training_rows)
        ),
        "linear_regression": LinearRegression,
        "logistic_regression": lambda: LogisticRegression(
            max_iter=200, random_state=42
        ),
        "random_forest_classifier": lambda: RandomForestClassifier(
            n_estimators=25, max_depth=10, n_jobs=1, random_state=42
        ),
    }


def sklearn_official_tool(
    op: str = "info",
    model_name: str = "",
    X_json: str = "",
    y_json: str = "",
    predict_X_json: str = "",
) -> dict[str, Any]:
    """Run one bounded official sklearn fit/predict without saving its model."""
    if op == "info":
        return {
            "name": "scikit-learn official runtime",
            "repo": "https://github.com/scikit-learn/scikit-learn",
            "license": "BSD-3-Clause",
            "optional_extra": "sklearn-official",
            "network": "not used",
            "model_persistence": False,
            "models": sorted(_MODEL_NAMES),
        }
    if op != "fit_predict":
        raise ValueError("op must be one of: info, fit_predict")
    if model_name not in _MODEL_NAMES:
        raise ValueError(f"model_name must be one of: {', '.join(sorted(_MODEL_NAMES))}")
    training = parse_matrix(X_json, "X_json", min_rows=2)
    targets = parse_targets(
        y_json,
        len(training),
        classification=model_name != "linear_regression",
    )
    prediction_input = parse_matrix(predict_X_json, "predict_X_json")
    if len(prediction_input[0]) != len(training[0]):
        raise ValueError("predict_X_json must have the same number of features as X_json")
    if model_name == "knn_classifier":
        if len(set(targets)) < 2:
            raise ValueError("knn_classifier requires at least two target classes")
    model_factories = _load_models(len(training))
    model = model_factories[model_name]()
    model.fit(training, targets)
    predictions = [plain(value) for value in model.predict(prediction_input)]
    return {
        "model": model_name,
        "predictions": predictions,
        "training_rows": len(training),
        "prediction_rows": len(prediction_input),
        "features": len(training[0]),
        "random_state": 42 if model_name in {
            "decision_tree_classifier", "logistic_regression",
            "random_forest_classifier",
        } else None,
        "network": "not used",
        "model_persistence": False,
    }


__all__ = ["sklearn_official_tool"]
