# wandb Layer — docs/wandb_layer.md

**Repo adopted:** wandb/wandb (repo #29 / #44-nayi, Wave 41)
**License:** **MIT** — LICENSE verbatim in `external/wandb/LICENSE`
**Provenance:** `external/wandb/ORIGIN.md`
**Layer file:** `brain/wandb_layer.py`
**Tests:** `tests/test_wandb_layer.py` — **66/66 OK** (py3.10, offline, deterministic)
**Registry tool:** `wandb` (16 params)
**Route:** `^(wandb)\b` → `handle_wandb_command`

## 1. Kya hai ye layer?

wandb (Weights & Biases) ek **experiment tracking aur model management** tool hai
jo ML practitioners ko experiments, hyperparameters, metrics, models aur artifacts
track karne mein madad karta hai. Yeh MLOps workflows, reproducibility, model
registry, hyperparameter sweeps aur visualization dashboards provide karta hai.
Hamara yeh ek **native Python port** hai — zero external deps (no real wandb
server/API binding), deterministic, offline simulation.

## 2. Core capabilities

| Capability | Description |
|------------|-------------|
| **Experiment registry** | Experiments ko naam + project + description ke saath register/list/show/remove karo |
| **Run management** | Run start karo config ke saath, show karo, stop karo, list karo |
| **Metric logging** | Scalar/histogram metrics ko step ke saath log karo |
| **Artifact management** | Dataset/model/report/other artifacts register karo versioning ke saath |
| **Sweep coordination** | Hyperparameter sweep config define karo, max_runs set karo |
| **Model registry** | Model versions + artifact paths register karo |
| **Views** | check / stats / report / clean (confirm-gated) |

## 3. Artifact types

| Type | Description |
|------|-------------|
| **dataset** | Dataset artifact |
| **model** | Model artifact |
| **report** | Report artifact |
| **other** | Other artifact |

## 4. Commands (`wandb ...`)

```
wandb check | version | experiments | runs | artifacts | models | sweeps
wandb experiment add <name> <project> [description]
wandb experiment show <name> | experiment remove <name>
wandb run add <experiment_name> <run_name> [config_json]
wandb run show <experiment_name> <run_name>
wandb run stop <experiment_name> <run_name>
wandb run list <experiment_name>
wandb runs <experiment_name>
wandb metric log <experiment_name> <run_name> <metric_name> <value> [step]
wandb metric list <experiment_name> <run_name>
wandb artifact add <name> <type> <path> [version]
wandb artifact show <name> | artifact remove <name>
wandb sweep add <name> <sweep_config_json> [max_runs]
wandb sweep show <name> | sweep remove <name>
wandb model add <name> <version> <artifact_path>
wandb model show <name> | model remove <name>
wandb report [n] | stats | clean
```

## 5. Example workflow

```
wandb experiment add mnist-cnn vision-project "MNIST CNN baseline"
wandb run add mnist-cnn run-1 {"lr": 0.01, "epochs": 10}
wandb metric log mnist-cnn run-1 accuracy 0.95 10
wandb metric log mnist-cnn run-1 loss 0.12 10
wandb artifact add mnist-data dataset /data/mnist.csv v1
wandb sweep add mnist-sweep {"method": "random", "lr": [0.001, 0.1]} 20
wandb model add mnist-cnn v1 /models/mnist-cnn.pt
wandb report
wandb stats
```

## 6. State aur privacy

- State: `brain/wandb_state.json` (env `OKTIMAS_WANDB_STATE` se override)
- Audit: `brain/data/wandb_audit.jsonl` (super_guard `AuditLog` reuse, redacted)
- Sab local — zero network, tool kabhi raise nahi karta
- `clean` confirm-gated hai (dry-run pehle, phir `confirm=yes`)

## 7. Tests

`tests/test_wandb_layer.py` — 66 tests (experiment/run/metric/artifact/sweep/
model/stats/report/dispatcher/never-raises), sab offline + deterministic, state
tmp dir mein. Result: **66/66 OK**.
