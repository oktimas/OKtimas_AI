# DVC Layer Documentation

**Repo:** iterative/dvc — **Apache-2.0** (LICENSE verbatim in `external/dvc/LICENSE`; provenance `external/dvc/ORIGIN.md`)

**Status:** Wave 43 — dvc port (Repo #32). Native Python port, zero external deps, deterministic simulation.

---

## Overview

The `dvc` layer provides a pure Python simulation of [iterative/dvc](https://dvc.org/) data version control. It supports experiment tracking, run management, metric logging, artifact management, pipeline stages, and reproducibility simulation — all local, no network, no real DVC server required.

**Key constraints:**
- Sab local (JSON state files)
- State persisted to disk
- Audit-ready with `super_guard` redaction
- Tool kabhi raise nahi karta (graceful error handling)
- Zero external network deps

---

## Commands

All commands follow the `dvc <subcommand> <args>` pattern.

| Command | Description |
|---|---|
| `dvc check` | Show layer status and health |
| `dvc version` | Show DVC layer version |
| `dvc experiments [add|show|remove]` | Experiment management |
| `dvc run add <exp> <run> [params_json]` | Add a run to an experiment |
| `dvc run show <exp> <run>` | Show run details |
| `dvc run stop <exp> <run>` | Stop a running run |
| `dvc run list <exp>` | List runs in an experiment |
| `dvc metric log <exp> <run> <name> <value> [step]` | Log a metric |
| `dvc metric list <exp> <run>` | List metrics for a run |
| `dvc artifact add <exp> <run> <name> <path>` | Add an artifact |
| `dvc artifact list <exp> <run>` | List artifacts for a run |
| `dvc stage add <name> [params_json]` | Add a pipeline stage |
| `dvc stage show <name>` | Show a stage |
| `dvc stage list` | List all stages |
| `dvc stage remove <name>` | Remove a stage |
| `dvc stage transition <name> <stage>` | Transition stage (none → staging → production → archived) |
| `dvc reproduce <run>` | Simulate `dvc repro` |
| `dvc params compare <run>` | Compare params across runs |
| `dvc metrics diff <run>` | Compare metrics across runs |
| `dvc report` | Show recent experiments |
| `dvc stats` | Show statistics (running/finished counts, etc.) |
| `dvc clean confirm=yes` | Clean all state (confirm-gated) |

---

## Subcommand Details

### `dvc check` / `dvc status`
Returns layer health view with counts of experiments, runs, metrics, artifacts, stages.

### `dvc version`
Returns the version string: `DVC LAYER v1.0.0-oktimas-port`

### `dvc experiments`
- `dvc experiments` — list all experiments
- `dvc experiments add <name> [description]` — add a new experiment
- `dvc experiments show <name>` — show experiment details
- `dvc experiments remove <name>` — remove an experiment

### `dvc run`
- `dvc run add <experiment_name> <run_name> [params_json]` — add a new run
- `dvc run show <experiment_name> <run_name>` — show run details
- `dvc run stop <experiment_name> <run_name>` — mark run as FINISHED
- `dvc run list <experiment_name>` — list all runs in an experiment

### `dvc metric`
- `dvc metric log <experiment_name> <run_name> <metric_name> <value> [step]` — log a metric value
- `dvc metric list <experiment_name> <run_name>` — list all metrics for a run

### `dvc artifact`
- `dvc artifact add <experiment_name> <run_name> <artifact_name> <path>` — add an artifact
- `dvc artifact list <experiment_name> <run_name>` — list artifacts for a run

### `dvc stage`
- `dvc stage add <name> [params_json]` — add a new pipeline stage
- `dvc stage show <name>` — show stage details including params, deps, outs
- `dvc stage list` — list all stages
- `dvc stage remove <name>` — remove a stage
- `dvc stage transition <name> <target_stage>` — transition stage through lifecycle

### `dvc reproduce`
- `dvc reproduce <run_name>` — simulate `dvc repro` for a run

### `dvc params compare <run_name>`
Compares parameters across all runs with the given name.

### `dvc metrics diff <run_name>`
Compares metrics across all runs with the given name.

### `dvc report`
Shows the last N experiments (default 5) with run counts.

### `dvc stats`
Shows overall statistics: experiments, runs (running/finished), metrics, artifacts, stages.

### `dvc clean confirm=yes`
Removes all state (experiments, runs, metrics, artifacts, stages). Requires `confirm=yes`.

---

## State Persistence

- State stored in `brain/dvc_state.json` (path configurable via `OKTIMAS_DVC_STATE` env var)
- Audit log at `brain/data/dvc_audit.jsonl` (path configurable via `OKTIMAS_DVC_AUDIT_LOG` env var)
- Both paths created automatically if missing

---

## Safety & Privacy

- **Local-first:** All data stays on device. No network calls.
- **Audit-ready:** Every operation logged via `super_guard.AuditLog` with redaction.
- **Confirm-gated:** `dvc clean` requires `confirm=yes` to prevent accidental data loss.
- **Tool safety:** `tool_dvc()` and `handle_dvc_command()` never raise exceptions — always return descriptive strings.

---

## API Functions (Python)

Key functions available for import:

```python
from brain.dvc_layer import (
    tool_dvc, handle_dvc_command,
    add_experiment, add_run, log_metric, add_artifact,
    add_stage, transition_stage, compare_params, compare_metrics,
    check_view, stats_view, report_view, clean,
)
```

All functions are designed to be **safe** — they catch parse errors, validate inputs, and return descriptive error strings instead of raising.

---

## Test File

See `tests/test_dvc_layer.py` for the test suite. Tests cover:
- Experiment add/show/remove
- Run add/show/stop/list
- Metric log/list
- Artifact add/list
- Stage add/show/transition/list
- Compare params/metrics
- Reproduce
- Report/stats/clean

---

## Integration

The dvc layer is registered in:
- `brain/master_brain.py` — route handler (`sub match "dvc"`)
- `brain/tool_registry.py` — tool registry entry (`"dvc"` key)
- `tools/test_dvc_import.py` — import verification script

Usage examples:

```python
# Via tool dispatcher
result = handle_dvc_command("dvc check")
# → 📊 DVC LAYER v1.0.0-oktimas-port ... (status view)

result = handle_dvc_command("dvc run add my_exp my_run '{\"lr\": 0.001}'")
# → dvc run my_run add kiya experiment my_exp mein

result = handle_dvc_command("dvc metric log my_exp my_run accuracy 0.92 1")
# → dvc metric accuracy log kiya run my_run mein

result = handle_dvc_command("dvc artifact add my_exp my_run model.pkl /path/to/model.pkl")
# → dvc artifact model add kiya

result = handle_dvc_command("dvc stage add preprocess '{\"input_size\": 224}'")
# → dvc stage preprocess add kiya

result = handle_dvc_command("dvc reproduce my_run")
# → dvc reproduce run my_run complete
```