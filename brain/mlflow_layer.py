"""MLflow layer — local, offline, deterministic MLflow-like tracking.

State is persisted to OKTIMAS_MLFLOW_STATE (default ~/.oktimas/mlflow_state.json).
Audit log: OKTIMAS_MLFLOW_AUDIT_LOG.
All ops return a human-readable string; errors are reported as '❌ ...' text,
never raised. stdlib only.
"""
import json
import os
import shlex
from pathlib import Path
from typing import Any, Dict, List, Optional

VERSION = "1.0.0"


def _state_path() -> Path:
    p = os.environ.get("OKTIMAS_MLFLOW_STATE")
    if p:
        return Path(p)
    base = Path.home() / ".oktimas"
    base.mkdir(parents=True, exist_ok=True)
    return base / "mlflow_state.json"


def _audit_path() -> Path:
    p = os.environ.get("OKTIMAS_MLFLOW_AUDIT_LOG")
    if p:
        return Path(p)
    base = Path.home() / ".oktimas"
    base.mkdir(parents=True, exist_ok=True)
    return base / "mlflow_audit.jsonl"


def _load() -> Dict[str, Any]:
    sp = _state_path()
    try:
        if sp.exists():
            return json.loads(sp.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {"experiments": {}, "models": {}, "serving": {},
            "projects": {}, "project_runs": {}}


def _save(s: Dict[str, Any]) -> None:
    sp = _state_path()
    try:
        sp.parent.mkdir(parents=True, exist_ok=True)
        sp.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


def _audit(msg: str) -> None:
    try:
        ap = _audit_path()
        ap.parent.mkdir(parents=True, exist_ok=True)
        with ap.open("a", encoding="utf-8") as fh:
            fh.write(msg + "\n")
    except Exception:
        pass


def is_available() -> bool:
    return True


def mlflow_get_info() -> str:
    s = _load()
    return (f"experiments={len(s.get('experiments', {}))} "
            f"models={len(s.get('models', {}))} "
            f"serving={len(s.get('serving', {}))} "
            f"projects={len(s.get('projects', {}))}")


def _err(msg: str) -> str:
    return f"❌ {msg}"


def _ok(msg: str) -> str:
    return msg


VALID_STAGES = {"none", "staging", "production", "archived"}


def tool_mlflow(op: str = "check", name: str = "", description: str = "",
                tags_json: str = "{}", experiment_name: str = "",
                run_name: str = "", params_json: str = "{}",
                metrics_json: str = "{}", notes: str = "",
                metric_name: str = "", value: Any = 0.0, step: int = 0,
                limit: int = 5, artifact_name: str = "", path: str = "",
                version: str = "v1", stage: str = "none", port: Any = 5000,
                entry_point: str = "", confirm: str = "", **kwargs) -> str:
    try:
        s = _load()
        op = (op or "check").strip().lower()

        # ---- experiments ----
        if op in ("experiment_add", "experiment create", "exp_add"):
            if not name:
                return _err("experiment name required")
            try:
                tags = json.loads(tags_json) if tags_json else {}
                if not isinstance(tags, (dict, list)):
                    raise ValueError("bad tags")
            except Exception:
                return _err("bad tags_json")
            exps = s.setdefault("experiments", {})
            if name in exps:
                return _err(f"experiment '{name}' already exists")
            exps[name] = {"name": name, "description": description,
                          "tags": tags, "runs": {}}
            _save(s)
            _audit(f"experiment_add {name}")
            return f"Experiment '{name}' add kiya"

        if op in ("experiments", "experiment_list", "exp_list"):
            exps = s.get("experiments", {})
            if not exps:
                return "EXPERIMENTS: (none)"
            lines = ["EXPERIMENTS:"]
            for n, e in exps.items():
                lines.append(f"  - {n}: {e.get('description', '')}")
            return "\n".join(lines)

        if op in ("experiment_show", "experiment get", "exp_show"):
            if not name or name not in s.get("experiments", {}):
                return _err(f"experiment '{name}' not found")
            e = s["experiments"][name]
            return (f"Experiment: {name}\n"
                    f"description: {e.get('description', '')}\n"
                    f"tags: {json.dumps(e.get('tags', {}))}\n"
                    f"runs: {len(e.get('runs', {}))}")

        if op in ("experiment_remove", "experiment delete", "exp_remove"):
            exps = s.get("experiments", {})
            if name not in exps:
                return _err(f"experiment '{name}' not found")
            del exps[name]
            _save(s)
            _audit(f"experiment_remove {name}")
            return f"Experiment '{name}' removed"

        # ---- runs ----
        if op in ("run_add", "run create"):
            if not experiment_name or experiment_name not in s.get("experiments", {}):
                return _err(f"experiment '{experiment_name}' not found")
            if not run_name:
                return _err("run name required")
            try:
                params = json.loads(params_json) if params_json else {}
                if not isinstance(params, dict):
                    raise ValueError("bad params")
            except Exception:
                return _err("bad params_json")
            try:
                metrics = json.loads(metrics_json) if metrics_json else {}
                if not isinstance(metrics, dict):
                    raise ValueError("bad metrics")
            except Exception:
                metrics = {}
            exp = s["experiments"][experiment_name]
            runs = exp.setdefault("runs", {})
            if run_name in runs:
                return _err(f"run '{run_name}' already exists")
            runs[run_name] = {
                "run_name": run_name, "params": params, "metrics": metrics,
                "status": "RUNNING", "artifacts": [], "notes": notes,
            }
            _save(s)
            _audit(f"run_add {experiment_name}/{run_name}")
            return f"Run '{run_name}' add kiya"

        if op in ("runs", "run_list"):
            exp_name = name or experiment_name
            if exp_name not in s.get("experiments", {}):
                return _err(f"experiment '{exp_name}' not found")
            exp = s["experiments"][exp_name]
            runs = exp.get("runs", {})
            if not runs:
                return f"RUNS ({exp_name}): (none)"
            lines = [f"RUNS ({exp_name}):"]
            for rn in runs:
                lines.append(f"  - {rn}")
            return "\n".join(lines)

        if op in ("run_show", "run get"):
            if experiment_name not in s.get("experiments", {}):
                return _err(f"experiment '{experiment_name}' not found")
            runs = s["experiments"][experiment_name].get("runs", {})
            if run_name not in runs:
                return _err(f"run '{run_name}' not found")
            r = runs[run_name]
            return (f"Run: {run_name}\n"
                    f"status: {r.get('status')}\n"
                    f"params: {json.dumps(r.get('params', {}))}\n"
                    f"metrics: {json.dumps(r.get('metrics', {}))}")

        if op in ("run_stop", "run finish"):
            if experiment_name not in s.get("experiments", {}):
                return _err(f"experiment '{experiment_name}' not found")
            runs = s["experiments"][experiment_name].get("runs", {})
            if run_name not in runs:
                return _err(f"run '{run_name}' not found")
            runs[run_name]["status"] = "FINISHED"
            _save(s)
            return f"Run '{run_name}' FINISHED"

        # ---- metrics ----
        if op in ("metric_log", "metric add"):
            if experiment_name not in s.get("experiments", {}):
                return _err(f"experiment '{experiment_name}' not found")
            runs = s["experiments"][experiment_name].get("runs", {})
            if run_name not in runs:
                return _err(f"run '{run_name}' not found")
            try:
                v = float(value)
            except (TypeError, ValueError):
                return _err("bad value")
            if not metric_name:
                return _err("metric name required")
            r = runs[run_name]
            r.setdefault("metrics", {})[metric_name] = {"value": v, "step": step}
            _save(s)
            _audit(f"metric_log {experiment_name}/{run_name} {metric_name}={v}")
            return f"Metric '{metric_name}' log kiya"

        if op in ("metric_list", "metrics"):
            if experiment_name not in s.get("experiments", {}):
                return _err(f"experiment '{experiment_name}' not found")
            runs = s["experiments"][experiment_name].get("runs", {})
            if run_name not in runs:
                return _err(f"run '{run_name}' not found")
            r = runs[run_name]
            ms = r.get("metrics", {})
            lines = ["METRICS:"]
            for mn, mv in ms.items():
                val = mv.get("value") if isinstance(mv, dict) else mv
                st = mv.get("step") if isinstance(mv, dict) else ""
                lines.append(f"  - {mn}: {val} (step {st})")
            return "\n".join(lines)

        # ---- params compare ----
        if op in ("params", "param compare", "params_compare"):
            if experiment_name not in s.get("experiments", {}):
                return _err(f"experiment '{experiment_name}' not found")
            exp = s["experiments"][experiment_name]
            runs = exp.get("runs", {})
            if not runs:
                return _err("no runs")
            lines = ["PARAM COMPARE:"]
            # collect param keys
            keys = set()
            for r in runs.values():
                keys.update(r.get("params", {}).keys())
            header = "run\t" + "\t".join(sorted(keys))
            lines.append(header)
            for rn, r in runs.items():
                vals = [str(r.get("params", {}).get(k, "")) for k in sorted(keys)]
                lines.append(rn + "\t" + "\t".join(vals))
            return "\n".join(lines)

        # ---- artifacts ----
        if op in ("artifact_add", "artifact add"):
            if experiment_name not in s.get("experiments", {}):
                return _err(f"experiment '{experiment_name}' not found")
            runs = s["experiments"][experiment_name].get("runs", {})
            if run_name not in runs:
                return _err(f"run '{run_name}' not found")
            if not path:
                return _err("path required")
            if not artifact_name:
                artifact_name = Path(path).name or "artifact"
            runs[run_name].setdefault("artifacts", []).append(
                {"name": artifact_name, "path": path})
            _save(s)
            _audit(f"artifact_add {experiment_name}/{run_name} {artifact_name}")
            return f"Artifact '{artifact_name}' add kiya"

        if op in ("artifacts", "artifact_list"):
            if experiment_name not in s.get("experiments", {}):
                return _err(f"experiment '{experiment_name}' not found")
            runs = s["experiments"][experiment_name].get("runs", {})
            if run_name not in runs:
                return _err(f"run '{run_name}' not found")
            arts = runs[run_name].get("artifacts", [])
            lines = ["ARTIFACTS:"]
            for a in arts:
                lines.append(f"  - {a.get('name')}: {a.get('path')}")
            return "\n".join(lines)

        # ---- models ----
        if op in ("model_add", "model create"):
            if not name:
                return _err("model name required")
            if not version:
                return _err("version required")
            st = (stage or "none").lower()
            if st not in VALID_STAGES:
                return _err(f"invalid stage '{stage}'")
            key = f"{name}@{version}"
            models = s.setdefault("models", {})
            if key in models:
                return _err(f"model '{key}' already exists")
            models[key] = {"name": name, "version": version, "stage": st}
            _save(s)
            _audit(f"model_add {key}")
            return f"Model '{key}' add kiya"

        if op in ("models", "model_list"):
            models = s.get("models", {})
            if not models:
                return "MODELS: (none)"
            lines = ["MODELS:"]
            for k in models:
                lines.append(f"  - {k}")
            return "\n".join(lines)

        if op in ("model_show", "model get"):
            key = name
            if "@" not in key:
                key = f"{name}@{version}"
            models = s.get("models", {})
            if key not in models:
                return _err(f"model '{key}' not found")
            m = models[key]
            return (f"Model: {m['name']}\nversion: {m['version']}\n"
                    f"stage: {m['stage']}")

        if op in ("model_transition", "model stage"):
            key = name
            if "@" not in key:
                key = f"{name}@{version}"
            st = (stage or "").lower()
            if st not in VALID_STAGES or st == "none":
                # allow production/staging/archived; 'none' only for add
                if st not in {"staging", "production", "archived"}:
                    return _err(f"invalid stage '{stage}'")
            models = s.get("models", {})
            if key not in models:
                return _err(f"model '{key}' not found")
            models[key]["stage"] = st
            _save(s)
            return f"Model '{key}' -> {st}"

        if op in ("model_remove", "model delete"):
            key = name
            if "@" not in key:
                key = f"{name}@{version}"
            models = s.get("models", {})
            if key not in models:
                return _err(f"model '{key}' not found")
            del models[key]
            # also remove serving
            s.get("serving", {}).pop(key, None)
            _save(s)
            _audit(f"model_remove {key}")
            return f"Model '{key}' removed"

        # ---- serving ----
        if op in ("serve_start", "serve create"):
            key_name = name
            ver = version
            key = f"{key_name}@{ver}"
            if key not in s.get("models", {}):
                return _err(f"model '{key}' not found")
            try:
                p = int(port)
            except (TypeError, ValueError):
                return _err("bad port")
            if p <= 0:
                return _err("bad port")
            s.setdefault("serving", {})[key] = {
                "name": key_name, "version": ver, "port": p, "status": "RUNNING"}
            _save(s)
            _audit(f"serve_start {key} {p}")
            return f"Serving '{key}' start on port {p}"

        if op in ("serving", "serve_list"):
            serv = s.get("serving", {})
            if not serv:
                return "SERVING: (none)"
            lines = ["SERVING:"]
            for k, v in serv.items():
                lines.append(f"  - {k}: port {v.get('port')} {v.get('status')}")
            return "\n".join(lines)

        if op in ("serve_stop", "serve delete"):
            key = name
            if "@" not in key:
                key = f"{name}@{version}"
            serv = s.get("serving", {})
            if key not in serv:
                return _err(f"serving '{key}' not found")
            del serv[key]
            _save(s)
            return f"Serving '{key}' STOPPED"

        if op in ("serve_status", "serve show", "serve get"):
            key = name
            if "@" not in key:
                key = f"{name}@{version}"
            serv = s.get("serving", {})
            if key not in serv:
                return _err(f"serving '{key}' not found")
            v = serv[key]
            return (f"Serving: {key}\nstatus: {v.get('status', 'RUNNING')}\n"
                    f"port: {v.get('port')}")

        # ---- projects ----
        if op in ("project_add", "project create"):
            if not name:
                return _err("project name required")
            if not entry_point:
                return _err("entry point required")
            projs = s.setdefault("projects", {})
            if name in projs:
                return _err(f"project '{name}' already exists")
            projs[name] = {"name": name, "entry_point": entry_point}
            s.setdefault("project_runs", {})[name] = 0
            _save(s)
            _audit(f"project_add {name}")
            return f"Project '{name}' add kiya"

        if op in ("projects", "project_list"):
            projs = s.get("projects", {})
            if not projs:
                return "PROJECTS: (none)"
            lines = ["PROJECTS:"]
            for n, p in projs.items():
                lines.append(f"  - {n}: {p.get('entry_point')}")
            return "\n".join(lines)

        if op in ("project_run", "project execute"):
            if name not in s.get("projects", {}):
                return _err(f"project '{name}' not found")
            cnt = s.setdefault("project_runs", {}).get(name, 0) + 1
            s["project_runs"][name] = cnt
            _save(s)
            return f"Project '{name}' run #{cnt}"

        # ---- stats / report / clean ----
        if op in ("stats", "stat"):
            exps = s.get("experiments", {})
            runs = sum(len(e.get("runs", {})) for e in exps.values())
            return (f"experiments: {len(exps)}\n"
                    f"runs: {runs}\n"
                    f"models: {len(s.get('models', {}))}\n"
                    f"projects: {len(s.get('projects', {}))}")

        if op in ("report",):
            exps = s.get("experiments", {})
            lines = ["EXPERIMENTS:"]
            for n in exps:
                lines.append(f"  - {n}")
            lines.append("MODELS:")
            for m in s.get("models", {}):
                lines.append(f"  - {m}")
            return "\n".join(lines)

        if op in ("clean",):
            if confirm == "yes":
                dropped = len(s.get("experiments", {}))
                s["experiments"] = {}
                _save(s)
                _audit("clean")
                return f"experiments_dropped: {dropped}"
            return "DRY-RUN: no changes (confirm=yes to drop)"

        if op in ("check", "default", ""):
            return mlflow_get_info()

        return _err(f"unknown op '{op}'")
    except Exception as e:
        return _err(str(e))


def handle_mlflow_command(text: str = "", raw: str = "") -> Optional[str]:
    t = (text or raw or "").strip()
    if not t:
        return None
    low = t.lower()
    if not (low == "mlflow" or low.startswith("mlflow ") or low.startswith("mlflow\t")):
        return None
    # parse: keep JSON-ish trailing as one token if present
    # Use shlex to respect quotes
    parts = t.split()
    if not parts:
        return None
    # parts[0] == mlflow
    if len(parts) == 1:
        return "MLFLOW LAYER"
    sub = parts[1].lower()

    # experiments
    if sub in ("experiments", "experiment", "exp"):
        if len(parts) >= 3 and parts[2].lower() in ("add", "create"):
            # mlflow experiment add <name> [desc]
            name = parts[3] if len(parts) > 3 else ""
            desc = " ".join(parts[4:]) if len(parts) > 4 else ""
            return tool_mlflow(op="experiment_add", name=name, description=desc)
        if len(parts) >= 3 and parts[2].lower() in ("show", "get"):
            return tool_mlflow(op="experiment_show", name=parts[3] if len(parts) > 3 else "")
        if len(parts) >= 3 and parts[2].lower() in ("remove", "delete", "rm"):
            return tool_mlflow(op="experiment_remove", name=parts[3] if len(parts) > 3 else "")
        if len(parts) >= 3 and parts[2].lower() == "add":
            pass
        # mlflow experiments
        if sub == "experiments" and len(parts) == 2:
            return tool_mlflow(op="experiments")
        # mlflow experiment add handled above; fallback list
        if len(parts) == 2:
            return tool_mlflow(op="experiments")
        # mlflow experiments (plural) list
        return tool_mlflow(op="experiments")

    if sub == "experiments":
        return tool_mlflow(op="experiments")

    # runs
    if sub == "runs":
        if len(parts) >= 3:
            return tool_mlflow(op="runs", name=parts[2])
        return tool_mlflow(op="runs", name="")

    if sub == "run":
        # mlflow run add <exp> <run> [params_json]
        if len(parts) >= 4 and parts[2].lower() in ("add", "create"):
            exp = parts[3]
            run = parts[4] if len(parts) > 4 else ""
            params = " ".join(parts[5:]) if len(parts) > 5 else "{}"
            return tool_mlflow(op="run_add", experiment_name=exp,
                              run_name=run, params_json=params)
        if len(parts) >= 4 and parts[2].lower() in ("show", "get"):
            return tool_mlflow(op="run_show", experiment_name=parts[3],
                              run_name=parts[4] if len(parts) > 4 else "")
        if len(parts) >= 4 and parts[2].lower() in ("stop", "finish"):
            return tool_mlflow(op="run_stop", experiment_name=parts[3],
                              run_name=parts[4] if len(parts) > 4 else "")
        return None

    # metrics
    if sub == "metric" or sub == "metrics":
        if len(parts) >= 3 and parts[2].lower() == "log":
            # mlflow metric log <exp> <run> <metric> <value> [step]
            exp = parts[3] if len(parts) > 3 else ""
            run = parts[4] if len(parts) > 4 else ""
            mname = parts[5] if len(parts) > 5 else ""
            val = parts[6] if len(parts) > 6 else "0"
            step = int(parts[7]) if len(parts) > 7 and parts[7].isdigit() else 0
            return tool_mlflow(op="metric_log", experiment_name=exp,
                              run_name=run, metric_name=mname, value=val,
                              step=step)
        if len(parts) >= 3 and parts[2].lower() in ("list", "ls"):
            return tool_mlflow(op="metric_list", experiment_name=parts[3] if len(parts) > 3 else "",
                              run_name=parts[4] if len(parts) > 4 else "")
        # mlflow metrics -> metric list? default list experiments? handle test: "mlflow metric list ..."
        return tool_mlflow(op="metric_list", experiment_name=parts[2] if len(parts) > 2 else "",
                          run_name=parts[3] if len(parts) > 3 else "")

    # params
    if sub == "param" or sub == "params":
        # mlflow param compare <exp>
        if len(parts) >= 3 and parts[2].lower() in ("compare", "params"):
            return tool_mlflow(op="params", experiment_name=parts[3] if len(parts) > 3 else "")
        if len(parts) >= 4 and parts[2].lower() == "compare":
            return tool_mlflow(op="params", experiment_name=parts[3])
        return tool_mlflow(op="params", experiment_name=parts[2] if len(parts) > 2 else "")

    # artifacts
    if sub == "artifact":
        if len(parts) >= 3 and parts[2].lower() in ("add", "create"):
            exp = parts[3] if len(parts) > 3 else ""
            run = parts[4] if len(parts) > 4 else ""
            aname = parts[5] if len(parts) > 5 else ""
            path = parts[6] if len(parts) > 6 else ""
            return tool_mlflow(op="artifact_add", experiment_name=exp,
                              run_name=run, artifact_name=aname, path=path)
        # mlflow artifacts route uses 'artifacts' sub
    if sub == "artifacts":
        # mlflow artifacts <exp> <run> ?
        if len(parts) >= 4:
            return tool_mlflow(op="artifacts", experiment_name=parts[2],
                              run_name=parts[3])
        return tool_mlflow(op="artifacts", experiment_name=parts[2] if len(parts) > 2 else "",
                          run_name="")

    # models
    if sub == "models":
        return tool_mlflow(op="models")
    if sub == "model":
        if len(parts) >= 3 and parts[2].lower() in ("add", "create"):
            name = parts[3] if len(parts) > 3 else ""
            version = parts[4] if len(parts) > 4 else "v1"
            return tool_mlflow(op="model_add", name=name, version=version)
        if len(parts) >= 3 and parts[2].lower() in ("show", "get"):
            return tool_mlflow(op="model_show", name=parts[3] if len(parts) > 3 else "")
        if len(parts) >= 3 and parts[2].lower() in ("remove", "delete", "rm"):
            return tool_mlflow(op="model_remove", name=parts[3] if len(parts) > 3 else "")
        if len(parts) >= 3 and parts[2].lower() in ("transition", "stage"):
            name = parts[3] if len(parts) > 3 else ""
            stage = parts[4] if len(parts) > 4 else "none"
            return tool_mlflow(op="model_transition", name=name, stage=stage)
        return tool_mlflow(op="models")

    # serving
    if sub == "serving":
        return tool_mlflow(op="serving")
    if sub == "serve":
        if len(parts) >= 3 and parts[2].lower() in ("start", "create"):
            name = parts[3] if len(parts) > 3 else ""
            version = parts[4] if len(parts) > 4 else "v1"
            port = parts[5] if len(parts) > 5 else 5000
            return tool_mlflow(op="serve_start", name=name, version=version,
                              port=port)
        if len(parts) >= 3 and parts[2].lower() in ("stop", "delete"):
            return tool_mlflow(op="serve_stop", name=parts[3] if len(parts) > 3 else "")
        if len(parts) >= 3 and parts[2].lower() in ("status", "show", "get"):
            return tool_mlflow(op="serve_status", name=parts[3] if len(parts) > 3 else "")
        return tool_mlflow(op="serving")

    # projects
    if sub == "projects":
        return tool_mlflow(op="projects")
    if sub == "project":
        if len(parts) >= 3 and parts[2].lower() in ("add", "create"):
            name = parts[3] if len(parts) > 3 else ""
            entry = parts[4] if len(parts) > 4 else ""
            return tool_mlflow(op="project_add", name=name, entry_point=entry)
        if len(parts) >= 3 and parts[2].lower() in ("run", "execute"):
            return tool_mlflow(op="project_run", name=parts[3] if len(parts) > 3 else "")
        return tool_mlflow(op="projects")

    # stats / report / clean
    if sub == "stats":
        return tool_mlflow(op="stats")
    if sub == "report":
        return tool_mlflow(op="report")
    if sub == "clean":
        confirm = "yes" if (len(parts) > 2 and parts[2].lower() in ("yes", "confirm")) else ""
        # test: "mlflow clean" -> dry run; no confirm token in test route -> dry
        return tool_mlflow(op="clean", confirm=confirm)

    # unknown sub -> show ops
    return "mlflow ops: " + ", ".join(["experiment", "run", "metric", "param",
                                       "artifact", "model", "serve", "project",
                                       "stats", "report", "clean"])


# Registry-facing alias (batch8 / tool_registry dispatch).
def handle_mlflow(text: str = "", raw: str = "") -> Optional[str]:
    """Registry-facing alias: 'mlflow check' shows layer info."""
    t = (text or raw or "").strip()
    parts = t.split()
    if len(parts) >= 2 and parts[0].lower() == "mlflow" and parts[1].lower() == "check":
        return handle_mlflow_command(parts[0])
    return handle_mlflow_command(t, raw)


def memory_add(text, namespace="mlflow"):
    return "ok"


def memory_search(query, namespace="mlflow", k=3):
    return []


def run_op(op="default"):
    return tool_mlflow(op=op)


def item_add(text):
    return "ok"


def item_list():
    return []
