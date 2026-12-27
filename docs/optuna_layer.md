# Optuna Layer — docs/optuna_layer.md

**Repo adopted:** optuna/optuna (repo #26 / #41-nayi, Wave 38)
**License:** **MIT License** — LICENSE verbatim in `external/optuna/LICENSE`
**Provenance:** `external/optuna/ORIGIN.md`
**Layer file:** `brain/optuna_layer.py`
**Tests:** `tests/test_optuna_layer.py` — **38/38 OK** (py3.10, offline, deterministic)
**Registry tool:** `optuna` (14 params)
**Route:** `^(optuna)\b` → `handle_optuna_command`

## 1. Kya hai ye layer?

Optuna ek **Python-based** automatic hyperparameter optimization framework hai.
Yeh search space definition, sampling algorithms (TPE, CMA-ES, Random, Grid),
pruning algorithms (MedianPruner, HyperbandPruner), study/trial management,
aur best-trial tracking provide karta hai. Hamara yeh ek **native Python port**
hai — zero external deps (no storage backend), deterministic, offline simulation.

## 2. Supported distributions

| Distribution | Description |
|--------------|-------------|
| **uniform** | Uniform distribution |
| **loguniform** | Log-uniform distribution |
| **int** | Integer distribution |
| **categorical** | Categorical distribution |

## 3. Supported samplers

| Sampler | Description |
|---------|-------------|
| **tpe** | Tree-structured Parzen Estimator |
| **cma_es** | Covariance Matrix Adaptation Evolution Strategy |
| **random** | Random search |
| **grid** | Grid search |

## 4. Supported pruners

| Pruner | Description |
|--------|-------------|
| **median** | MedianPruner |
| **hyperband** | HyperbandPruner |
| **nop** | NopPruner (no pruning) |

## 5. Commands (`optuna ...`)

```
optuna check | version | studies | trials
optuna study add <name> <direction> [sampler] [pruner]
optuna study show <name> | study list | study remove <name>
optuna trial add <study_name> <params_json> <value> [status]
optuna trial show <study_name> <trial_id> | trial list <study_name>
optuna trial remove <study_name> <trial_id>
optuna best <study_name>
optuna report [n] | stats | clean
```

### Examples

```bash
# Layer status
optuna check

# Version
optuna version

# List studies
optuna studies

# Add a study
optuna study add my-study minimize tpe median

# Show study details
optuna study show my-study

# Remove a study
optuna study remove my-study

# Add a trial
optuna trial add my-study '{"lr": 0.01, "batch": 32}' 0.5

# List trials for a study
optuna trials my-study

# Show a specific trial
optuna trial show my-study trial_1

# Remove a trial
optuna trial remove my-study trial_1

# Get best trial
optuna best my-study

# Stats
optuna stats

# Report (last N studies)
optuna report 5

# Clean (confirm-gated)
optuna clean confirm=yes
```

## 6. Registry tool `optuna` (14 params)

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| op | str | "check" | Operation: check, version, studies, trials, study_add, study_show, study_remove, trial_add, trial_show, trial_remove, best, report, stats, clean |
| study_name | str | "" | Study name |
| direction | str | "minimize" | minimize, maximize |
| sampler | str | "tpe" | tpe, cma_es, random, grid |
| pruner | str | "median" | median, hyperband, nop |
| params_json | str | "{}" | Trial parameters as JSON |
| value | float | 0.0 | Trial objective value |
| status | str | "COMPLETE" | COMPLETE, PRUNED, FAIL |
| trial_id | str | "" | Trial ID |
| limit | int | 5 | Report limit |
| confirm | str | "" | Clean confirmation: "yes" or "confirm" |

## 7. Master brain route

Pattern: `^(optuna)\b` → `handle_optuna_command(text, user_input)`

## 8. Safety / Privacy

- **Sab local:** JSON state file (`optuna_state.json`), koi network nahi
- **Audit:** redacted audit rows via super_guard `AuditLog`
- **Clean confirm-gated:** `optuna clean` needs `confirm=yes` ya `confirm=confirm`
- **Tool kabhi raise nahi karta:** sab errors caught, string response mein return

## 9. Testing + proof

- `tests/test_optuna_layer.py` — **38/38 OK** (py3.10, 2026-11-18)
- Offline + deterministic: tmp state/audit, zero network
- Every command path tested: check, version, studies, trials, study_add/show/remove, trial_add/show/remove, best, report, stats, clean

## 10. License obligations

- `external/optuna/LICENSE` verbatim (MIT).
- Attribution: OKTIMAS Optuna Layer = optuna/optuna (MIT)
  ke concept ka native Python port. MIT notice preserved.
