"""mlflow Layer v1.0 — documentation

Repo adopted: mlflow/mlflow (**Apache-2.0** — LICENSE verbatim in
`external/mlflow/LICENSE`; provenance `external/mlflow/ORIGIN.md`).

Native Python port — **deterministic, zero external deps** (no real MLflow
server / tracking URI / REST binding). ML lifecycle simulation: experiments,
runs, params, metric history, artifacts, model registry, serving, projects.

Kya milta hai:
  1. **Experiment registry** — add/list/show/remove (name, desc, tags, status)
  2. **Run management** — add/show/stop/list with params + metrics
  3. **Param compare** — experiment ke runs ki params comparison table
  4. **Metric history** — per-run metric series (name/value/step)
  5. **Artifact log** — per-run artifact registry (name/path/size)
  6. **Model registry** — add/list/show/remove + stage transition
  7. **Serving** — serve start/stop/status simulation
  8. **Projects** — add/run/list simulation
  9. **Report / stats / clean** (confirm-gated)

Commands (`mlflow ...`):
    mlflow check | version | experiments | runs | metrics | params |
    mlflow artifacts | models | serving | projects | report | stats | clean
    mlflow experiment add <name> [description]
    mlflow experiment show <name> | mlflow experiment remove <name>
    mlflow run add <experiment_name> <run_name> [params_json]
    mlflow run show <experiment_name> <run_name>
    mlflow run stop <experiment_name> <run_name>
    mlflow run list <experiment_name>
    mlflow metric log <experiment_name> <run_name> <metric_name> <value> [step]
    mlflow metric list <experiment_name> <run_name>
    mlflow param compare <experiment_name>
    mlflow artifact add <experiment_name> <run_name> <name> <path>
    mlflow artifact list <experiment_name> <run_name>
    mlflow model add <name> <version> [stage]
    mlflow model show <name> | model remove <name> | model transition <name> <stage>
    mlflow serve start <name> <version> [port] | serve stop <name> |
    mlflow serve status <name>
    mlflow project add <name> <entry_point> [params_json]
    mlflow project run <name>

Safety/privacy: sab local (JSON state), state persisted, audit redact,
clean confirm-gated, tool kabhi raise nahi karta.
"""