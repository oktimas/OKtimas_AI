# scikit-learn Layer v1.0 — (repo #16 / #31-nayi)

`brain/sklearn_layer.py` — machine learning ka native Python port:
[scikit-learn/scikit-learn](https://github.com/scikit-learn/scikit-learn)
(**BSD-3-Clause**; LICENSE verbatim `external/scikit_learn/LICENSE`,
provenance `external/scikit_learn/ORIGIN.md`). Deterministic, **zero
external deps** (no numpy/scipy required).

## Kya milta hai

| Block | Kya |
|---|---|
| **Classifiers** | logistic_regression, random_forest_classifier, knn_classifier, gaussian_nb, decision_tree_classifier |
| **Regressors** | linear_regression, decision_tree_regressor, knn_regressor |
| **Clustering** | kmeans |
| **Dim reduction** | pca |
| **Preprocessing** | standard_scaler, minmax_scaler, label_encoder |
| **Model selection** | train_test_split |
| **Metrics** | accuracy_score, f1_score, precision_score, recall_score, mean_squared_error, mean_absolute_error, r2_score |
| **Pipeline** | sequential transformers (standard_scaler, minmax_scaler, pca) |
| **Audit** | redacted audit rows (super_guard reuse) |

## Safety / privacy

- Sab local JSON state + audit jsonl (`OKTIMAS_SKLEARN_AUDIT_LOG`).
- **Koi external dependency nahi** — pure Python, zero network.
- Model params persisted; predictions structural in demo mode.
- `clean` confirm-gated; models/runs pruned on clean.

## Commands (`sklearn ...` / `ml ...`)

| Command | Kya |
|---|---|
| `sklearn check` / `version` | status / v1.0.0 |
| `sklearn models` | available model list |
| `sklearn fit <model> <X_json> <y_json> [params_json]` | model train |
| `sklearn predict <model_id> <X_json>` | predict |
| `sklearn score <model_id> <X_json> <y_json> [metric]` | evaluate |
| `sklearn split <X_json> <y_json> [test_size]` | train/test split |
| `sklearn scale <X_json> [standard\|minmax]` | feature scaling |
| `sklearn cluster <X_json> [n_clusters]` | KMeans clustering |
| `sklearn pca <X_json> [n_components]` | PCA dim reduction |
| `sklearn pipeline <steps_json> <X_json>` | transformer pipeline |
| `sklearn report [n]` / `stats` | last models / aggregate JSON |
| `sklearn clean` | DRY-RUN par phir `confirm=yes` |

## Agent integration

```python
from brain.sklearn_layer import fit_model, predict_model, score_model

res = fit_model("linear_regression", "[[1.0],[2.0],[3.0],[4.0]]",
                "[2.0,4.0,6.0,8.0]")
print(res)  # {"id": "model_1", "name": "linear_regression", ...}
```

## Tests + proof

- `tests/test_sklearn_layer.py` — **46/46 OK** (2026-11-14, py3.10).
- Registry tool `sklearn` (11 params) — wired; master_brain route
  `^(sklearn\|ml)\b`.
- Demo: fit (linear+logistic), scale, kmeans, pca, split, pipeline — all work.
- Docs: `docs/sklearn_layer.md`.

## License obligations

- `external/scikit_learn/LICENSE` verbatim (BSD-3-Clause).
- Attribution: OKTIMAS scikit-learn Layer = scikit-learn (BSD-3-Clause)
  ke concept ka native Python port. BSD notice preserved.
