# LightGBM Layer v1.0 — (repo #18 / #33-nayi)

`brain/lightgbm_layer.py` — gradient boosting decision trees ka native
Python port: [microsoft/LightGBM](https://github.com/microsoft/LightGBM)
(**MIT**; LICENSE verbatim `external/lightgbm/LICENSE`,
provenance `external/lightgbm/ORIGIN.md`). Deterministic, **zero external
deps** (no C++/numpy required). **Leaf-wise (best-first) tree growth** —
faster convergence than level-wise for large datasets.

## Kya milta hai

| Block | Kya |
|---|---|
| **LGBMClassifier** | leaf-wise GBDT for classification — log-odds boost + sigmoid threshold |
| **LGBMRegressor** | leaf-wise GBDT for regression — residual boost |
| **Base learner** | Leaf-wise regression tree (splits max-gain leaf first, not level-by-level) |
| **Gradient boosting** | n_estimators rounds, learning rate, Newton step leaf values |
| **Tree growth** | Leaf-wise / best-first (LightGBM's key advantage over level-wise XGBoost) |
| **Regularization** | reg_lambda (L2), min_gain_to_split |
| **Subsampling** | subsample (rows), colsample (columns) |
| **Feature importance** | split-count based importance per feature |
| **Metrics** | accuracy_score, f1_score, mean_squared_error, mean_absolute_error, r2_score |
| **Audit** | redacted audit rows (super_guard reuse) |

## Safety / privacy

- Sab local JSON state + audit jsonl (`OKTIMAS_LIGHTGBM_AUDIT_LOG`).
- **Koi external dependency nahi** — pure Python, zero network, no C++.
- Model params persisted; predictions structural in demo mode.
- `clean` confirm-gated; models/runs pruned on clean.

## Commands (`lightgbm ...` / `lgbm ...`)

| Command | Kya |
|---|---|
| `lightgbm check` / `version` | status / v1.0.0 |
| `lightgbm models` | available model list |
| `lightgbm fit <model> <X_json> <y_json> [params_json]` | GBDT train |
| `lightgbm predict <model_id> <X_json>` | predict |
| `lightgbm score <model_id> <X_json> <y_json> [metric]` | evaluate |
| `lightgbm importance <model_id>` | feature importance |
| `lightgbm report [n]` / `stats` | last models / aggregate JSON |
| `lightgbm clean` | DRY-RUN par phir `confirm=yes` |

## Agent integration

```python
from brain.lightgbm_layer import fit_model, predict_model, score_model

res = fit_model("lgbm_regressor", "[[1.0],[2.0],[3.0],[4.0],[5.0]]",
                "[2.0,4.0,6.0,8.0,10.0]",
                '{"n_estimators":50,"learning_rate":0.1,"num_leaves":31,"max_depth":-1}')
print(res)  # {"id": "model_1", "name": "lgbm_regressor", ...}
```

## Tests + proof

- `tests/test_lightgbm_layer.py` — **30/30 OK** (2026-11-15, py3.10).
- Registry tool `lightgbm` (9 params) — wired; master_brain route
  `^(lightgbm\|lgbm)\b`.
- Demo: classifier + regressor fit, score (accuracy/r2), feature
  importance — all work.
- Docs: `docs/lightgbm_layer.md`.

## License obligations

- `external/lightgbm/LICENSE` verbatim (MIT).
- Attribution: OKTIMAS LightGBM Layer = microsoft/LightGBM (MIT)
  ke concept ka native Python port. MIT notice preserved.
