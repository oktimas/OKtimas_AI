# XGBoost Layer v1.0 — (repo #17 / #32-nayi)

`brain/xgboost_layer.py` — gradient boosting decision trees ka native
Python port: [dmlc/xgboost](https://github.com/dmlc/xgboost)
(**Apache-2.0**; LICENSE verbatim `external/xgboost/LICENSE`,
provenance `external/xgboost/ORIGIN.md`). Deterministic, **zero external
deps** (no C++/numpy required).

## Kya milta hai

| Block | Kya |
|---|---|
| **XGBClassifier** | GBDT for classification — log-odds boost + sigmoid threshold |
| **XGBRegressor** | GBDT for regression — residual boost |
| **Base learner** | CART-style regression tree (split on feature + threshold) |
| **Gradient boosting** | n_estimators rounds, learning rate, Newton step leaf values |
| **Regularization** | reg_lambda (L2), gamma (split penalty) |
| **Subsampling** | subsample (rows), colsample (columns) |
| **Feature importance** | split-count based importance per feature |
| **Metrics** | accuracy_score, f1_score, mean_squared_error, mean_absolute_error, r2_score |
| **Audit** | redacted audit rows (super_guard reuse) |

## Safety / privacy

- Sab local JSON state + audit jsonl (`OKTIMAS_XGBOOST_AUDIT_LOG`).
- **Koi external dependency nahi** — pure Python, zero network, no C++.
- Model params persisted; predictions structural in demo mode.
- `clean` confirm-gated; models/runs pruned on clean.

## Commands (`xgboost ...` / `xgb ...`)

| Command | Kya |
|---|---|
| `xgboost check` / `version` | status / v1.0.0 |
| `xgboost models` | available model list |
| `xgboost fit <model> <X_json> <y_json> [params_json]` | GBDT train |
| `xgboost predict <model_id> <X_json>` | predict |
| `xgboost score <model_id> <X_json> <y_json> [metric]` | evaluate |
| `xgboost importance <model_id>` | feature importance |
| `xgboost report [n]` / `stats` | last models / aggregate JSON |
| `xgboost clean` | DRY-RUN par phir `confirm=yes` |

## Agent integration

```python
from brain.xgboost_layer import fit_model, predict_model, score_model

res = fit_model("xgb_regressor", "[[1.0],[2.0],[3.0],[4.0],[5.0]]",
                "[2.0,4.0,6.0,8.0,10.0]",
                '{"n_estimators":50,"learning_rate":0.1,"max_depth":3}')
print(res)  # {"id": "model_1", "name": "xgb_regressor", ...}
```

## Tests + proof

- `tests/test_xgboost_layer.py` — **30/30 OK** (2026-11-14, py3.10).
- Registry tool `xgboost` (9 params) — wired; master_brain route
  `^(xgboost\|xgb)\b`.
- Demo: classifier + regressor fit, score (accuracy/r2), feature
  importance — all work.
- Docs: `docs/xgboost_layer.md`.

## License obligations

- `external/xgboost/LICENSE` verbatim (Apache-2.0).
- Attribution: OKTIMAS XGBoost Layer = dmlc/xgboost (Apache-2.0)
  ke concept ka native Python port. Apache notice preserved.
