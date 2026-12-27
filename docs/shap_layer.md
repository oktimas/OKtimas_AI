# SHAP Layer — docs/shap_layer.md

**Repo adopted:** shap/shap (repo #27 / #42-nayi, Wave 39)
**License:** **MIT License** — LICENSE verbatim in `external/shap/LICENSE`
**Provenance:** `external/shap/ORIGIN.md`
**Layer file:** `brain/shap_layer.py`
**Tests:** `tests/test_shap_layer.py` — **42/42 OK** (py3.10, offline, deterministic)
**Registry tool:** `shap` (12 params)
**Route:** `^(shap)\b` → `handle_shap_command`

## 1. Kya hai ye layer?

SHAP (SHapley Additive exPlanations) ek **Python-based** game theoretic approach hai
ML model ki output explain karne ke liye. Yeh optimal credit allocation ko local explanations
se connect karta hai using classic Shapley values from game theory. Hamara yeh ek
**native Python port** hai — zero external deps (no computation kernel),
deterministic, offline simulation.

## 2. Supported explainer types

| Type | Description |
|------|-------------|
| **tree** | TreeExplainer (tree-based models like XGBoost, LightGBM) |
| **kernel** | KernelExplainer (model-agnostic) |
| **deep** | DeepExplainer (deep learning models) |
| **linear** | LinearExplainer (linear models) |

## 3. Supported plot types

| Plot | Description |
|------|-------------|
| **force** | Force plot (individual explanation) |
| **summary** | Summary plot (global feature importance) |
| **dependence** | Dependence plot (feature vs SHAP value) |
| **decision** | Decision plot (cumulative SHAP values) |
| **waterfall** | Waterfall plot (feature contribution breakdown) |

## 4. Commands (`shap ...`)

```
shap check | version | explainers | plots
shap explainer add <name> <tree|kernel|deep|linear> <model_type> [feature_names]
shap explainer show <name> | explainer list | explainer remove <name>
shap compute <explainer_id> <X_json> [feature_names]
shap importance <explainer_id>
shap force <explainer_id> <X_json> [sample_idx]
shap summary <explainer_id> <X_json>
shap dependence <explainer_id> <X_json> <feature>
shap decision <explainer_id> <X_json>
shap waterfall <explainer_id> <X_json> [sample_idx]
shap report [n] | stats | clean
```

### Examples

```bash
# Layer status
shap check

# Version
shap version

# List explainers
shap explainers

# List available plot types
shap plots

# Add an explainer
shap explainer add my-xgb tree xgboost f1,f2,f3

# Show explainer details
shap explainer show my-xgb

# Remove an explainer
shap explainer remove my-xgb

# Compute SHAP values
shap compute explainer_1 [[1,2,3],[4,5,6]] f1,f2,f3

# Feature importance
shap importance explainer_1

# Force plot
shap force explainer_1 [[1,2,3]] 0

# Summary plot
shap summary explainer_1 [[1,2,3],[4,5,6]]

# Dependence plot
shap dependence explainer_1 [[1,2,3]] f1

# Decision plot
shap decision explainer_1 [[1,2,3]]

# Waterfall plot
shap waterfall explainer_1 [[1,2,3]] 0

# Stats
shap stats

# Report (last N explainers)
shap report 5

# Clean (confirm-gated)
shap clean confirm=yes
```

## 5. Registry tool `shap` (12 params)

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| op | str | "check" | Operation: check, version, explainers, plots, explainer_add, explainer_show, explainer_remove, compute, importance, force, summary, dependence, decision, waterfall, report, stats, clean |
| name | str | "" | Explainer name |
| explainer_type | str | "tree" | tree, kernel, deep, linear |
| model_type | str | "" | Model type (xgboost, sklearn, torch, etc.) |
| feature_names | str | "" | Comma-separated feature names |
| explainer_id | str | "" | Explainer ID for compute/importance/force/etc. |
| X_json | str | "" | Input data as JSON |
| sample_idx | int | 0 | Sample index for force/waterfall plots |
| feature | str | "" | Feature name for dependence plot |
| limit | int | 5 | Report limit |
| confirm | str | "" | Clean confirmation: "yes" or "confirm" |

## 6. Master brain route

Pattern: `^(shap)\b` → `handle_shap_command(text, user_input)`

## 7. Safety / Privacy

- **Sab local:** JSON state file (`shap_state.json`), koi network nahi
- **Audit:** redacted audit rows via super_guard `AuditLog`
- **Clean confirm-gated:** `shap clean` needs `confirm=yes` ya `confirm=confirm`
- **Tool kabhi raise nahi karta:** sab errors caught, string response mein return

## 8. Testing + proof

- `tests/test_shap_layer.py` — **42/42 OK** (py3.10, 2026-11-18)
- Offline + deterministic: tmp state/audit, zero network
- Every command path tested: check, version, explainers, plots, explainer_add/show/remove, compute, importance, force, summary, dependence, decision, waterfall, report, stats, clean

## 9. License obligations

- `external/shap/LICENSE` verbatim (MIT).
- Attribution: OKTIMAS SHAP Layer = shap/shap (MIT)
  ke concept ka native Python port. MIT notice preserved.
