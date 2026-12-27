"""Bounded optional fit/predict adapter for the official XGBoost package."""
from __future__ import annotations

from typing import Any

from brain.official_ml_validation import (
    MAX_FEATURES as _MAX_FEATURES,
    MAX_JSON_CHARS as _MAX_JSON_CHARS,
    MAX_ROWS as _MAX_ROWS,
    parse_matrix as _parse_matrix,
    parse_targets,
    plain as _plain,
)


def _load_models():
    try:
        import xgboost as xgb
    except (ImportError, OSError) as exc:
        raise RuntimeError(
            "Official XGBoost runtime is unavailable; install the optional "
            "`xgboost-official` extra"
        ) from exc
    common = {
        "n_estimators": 25,
        "max_depth": 6,
        "learning_rate": 0.1,
        "n_jobs": 1,
        "random_state": 42,
        "tree_method": "hist",
        "verbosity": 0,
    }
    return {
        "classifier": lambda: xgb.XGBClassifier(
            **common, eval_metric="logloss"
        ),
        "regressor": lambda: xgb.XGBRegressor(
            **common, objective="reg:squarederror"
        ),
    }


def xgboost_official_tool(
    op: str = "info",
    model_name: str = "",
    X_json: str = "",
    y_json: str = "",
    predict_X_json: str = "",
) -> dict[str, Any]:
    """Run bounded official XGBoost fit/predict without persisting a model."""
    if op == "info":
        return {
            "name": "XGBoost official runtime",
            "repo": "https://github.com/dmlc/xgboost",
            "license": "Apache-2.0",
            "optional_extra": "xgboost-official",
            "network": "not used",
            "model_persistence": False,
            "models": ["classifier", "regressor"],
            "bounds": {
                "training_rows": _MAX_ROWS,
                "features": _MAX_FEATURES,
                "json_characters": _MAX_JSON_CHARS,
                "trees": 25,
                "threads": 1,
            },
        }
    if op != "fit_predict":
        raise ValueError("op must be one of: info, fit_predict")
    if model_name not in {"classifier", "regressor"}:
        raise ValueError("model_name must be classifier or regressor")
    training = _parse_matrix(X_json, "X_json", min_rows=2)
    classifier = model_name == "classifier"
    targets = parse_targets(y_json, len(training), classification=classifier)
    if classifier and len(set(targets)) < 2:
        raise ValueError("classifier requires at least two target classes")
    prediction_input = _parse_matrix(predict_X_json, "predict_X_json")
    if len(prediction_input[0]) != len(training[0]):
        raise ValueError("predict_X_json must have the same number of features as X_json")
    factories = _load_models()
    model = factories[model_name]()
    model.fit(training, targets)
    predictions = [_plain(value) for value in model.predict(prediction_input)]
    return {
        "model": model_name,
        "predictions": predictions,
        "training_rows": len(training),
        "prediction_rows": len(prediction_input),
        "features": len(training[0]),
        "random_state": 42,
        "threads": 1,
        "network": "not used",
        "model_persistence": False,
    }


__all__ = ["xgboost_official_tool"]
