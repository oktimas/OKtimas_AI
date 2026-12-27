"""Weights & Biases layer — local, offline, deterministic.

State: OKTIMAS_WANDB_STATE / OKTIMAS_WANDB_AUDIT_LOG. Stdlib only. Never raises.
"""
import json
import os
from pathlib import Path
from typing import Any, Dict, Optional

VERSION = "1.0.0"

ARTIFACT_TYPES = {"model", "dataset", "checkpoint", "weights", "other"}


def _state_path() -> Path:
    p = os.environ.get("OKTIMAS_WANDB_STATE")
    if p:
        return Path(p)
    base = Path.home() / ".oktimas"
    base.mkdir(parents=True, exist_ok=True)
    return base / "wandb_state.json"


def _audit_path() -> Path:
    p = os.environ.get("OKTIMAS_WANDB_AUDIT_LOG")
    if p:
        return Path(p)
    base = Path.home() / ".oktimas"
    base.mkdir(parents=True, exist_ok=True)
    return base / "wandb_audit.jsonl"


def _load() -> Dict[str, Any]:
    sp = _state_path()
    try:
        if sp.exists():
            return json.loads(sp.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {"experiments": {}, "artifacts": {}, "sweeps": {}, "models": {}}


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


def _err(msg: str) -> str:
    return f"❌ {msg}"


def tool_wandb(op: str = "check", name: str = "", project: str = "",
               description: str = "", run_name: str = "",
               config_json: str = "{}", metric_name: str = "", value: Any = 0.0,
               artifact_type: str = "", path: str = "", version: str = "v1",
               max_runs: int = 10, sweep_config_json: str = "{}",
               confirm: str = "", **kwargs) -> str:
    try:
        s = _load()
        op = (op or "check").strip().lower()

        if op in ("experiment_add", "experiment create", "exp_add"):
            if not name:
                return _err("experiment name required")
            if not project:
                return _err("project required")
            exps = s.setdefault("experiments", {})
            if name in exps:
                return _err(f"experiment '{name}' already exists")
            exps[name] = {"name": name, "project": project,
                          "description": description, "runs": {}}
            _save(s)
            _audit(f"experiment_add {name}")
            return f"Experiment '{name}' add kiya"

        if op in ("experiments", "experiment_list", "exp_list"):
            exps = s.get("experiments", {})
            if not exps:
                return "EXPERIMENTS: (none)"
            lines = ["EXPERIMENTS:"]
            for n, e in exps.items():
                lines.append(f"  - {n} ({e.get('project')})")
            return "\n".join(lines)

        if op in ("experiment_show", "experiment get", "exp_show"):
            if name not in s.get("experiments", {}):
                return _err(f"experiment '{name}' not found")
            e = s["experiments"][name]
            return (f"Experiment: {name}\nproject: {e.get('project')}\n"
                    f"description: {e.get('description', '')}\n"
                    f"runs: {len(e.get('runs', {}))}")

        if op in ("experiment_remove", "experiment delete", "exp_remove"):
            if name not in s.get("experiments", {}):
                return _err(f"experiment '{name}' not found")
            del s["experiments"][name]
            _save(s)
            _audit(f"experiment_remove {name}")
            return f"Experiment '{name}' removed"

        # ---- runs ----
        if op in ("run_add", "run create"):
            exps = s.get("experiments", {})
            if name not in exps:
                return _err(f"experiment '{name}' not found")
            if not run_name:
                return _err("run name required")
            try:
                cfg = json.loads(config_json) if config_json else {}
                if not isinstance(cfg, dict):
                    raise ValueError("bad config")
            except Exception:
                return _err("bad config_json")
            runs = exps[name].setdefault("runs", {})
            if run_name in runs:
                return _err(f"run '{run_name}' already exists")
            runs[run_name] = {"run_name": run_name, "config": cfg,
                              "metrics": {}, "status": "RUNNING"}
            _save(s)
            _audit(f"run_add {name}/{run_name}")
            return f"Run '{run_name}' add kiya"

        if op in ("runs", "run_list"):
            if name not in s.get("experiments", {}):
                return _err(f"experiment '{name}' not found")
            runs = s["experiments"][name].get("runs", {})
            if not runs:
                return f"RUNS ({name}): (none)"
            lines = [f"RUNS ({name}):"]
            for rn in runs:
                lines.append(f"  - {rn}")
            return "\n".join(lines)

        if op in ("run_show", "run get"):
            exps = s.get("experiments", {})
            if name not in exps:
                return _err(f"experiment '{name}' not found")
            runs = exps[name].get("runs", {})
            if run_name not in runs:
                return _err(f"run '{run_name}' not found")
            r = runs[run_name]
            return (f"Run: {run_name}\nstatus: {r.get('status')}\n"
                    f"config: {json.dumps(r.get('config', {}))}\n"
                    f"metrics: {json.dumps(r.get('metrics', {}))}")

        if op in ("run_stop", "run finish"):
            exps = s.get("experiments", {})
            if name not in exps:
                return _err(f"experiment '{name}' not found")
            runs = exps[name].get("runs", {})
            if run_name not in runs:
                return _err(f"run '{run_name}' not found")
            runs[run_name]["status"] = "FINISHED"
            _save(s)
            return f"Run '{run_name}' stopped"

        # ---- metrics ----
        if op in ("metric_log", "metric add"):
            exps = s.get("experiments", {})
            if name not in exps:
                return _err(f"experiment '{name}' not found")
            runs = exps[name].get("runs", {})
            if run_name not in runs:
                return _err(f"run '{run_name}' not found")
            try:
                v = float(value)
            except (TypeError, ValueError):
                return _err("bad value")
            if not metric_name:
                return _err("metric name required")
            runs[run_name].setdefault("metrics", {})[metric_name] = v
            _save(s)
            _audit(f"metric_log {name}/{run_name} {metric_name}={v}")
            return f"Metric '{metric_name}' log kiya"

        if op in ("metric_list", "metrics"):
            exps = s.get("experiments", {})
            if name not in exps:
                return _err(f"experiment '{name}' not found")
            runs = exps[name].get("runs", {})
            if run_name not in runs:
                return _err(f"run '{run_name}' not found")
            ms = runs[run_name].get("metrics", {})
            lines = ["METRICS:"]
            for mn, mv in ms.items():
                lines.append(f"  - {mn}: {mv}")
            return "\n".join(lines)

        # ---- artifacts ----
        if op in ("artifact_add", "artifact create"):
            if not name:
                return _err("artifact name required")
            if artifact_type not in ARTIFACT_TYPES:
                return _err(f"bad artifact_type '{artifact_type}'")
            if not path:
                return _err("path required")
            arts = s.setdefault("artifacts", {})
            arts[name] = {"name": name, "artifact_type": artifact_type,
                          "path": path, "version": version}
            _save(s)
            _audit(f"artifact_add {name}")
            return f"Artifact '{name}' add kiya"

        if op in ("artifacts", "artifact_list"):
            arts = s.get("artifacts", {})
            if not arts:
                return "ARTIFACTS: (none)"
            lines = ["ARTIFACTS:"]
            for n, a in arts.items():
                lines.append(f"  - {n}: {a.get('artifact_type')}")
            return "\n".join(lines)

        if op in ("artifact_show", "artifact get"):
            arts = s.get("artifacts", {})
            if name not in arts:
                return _err(f"artifact '{name}' not found")
            a = arts[name]
            return (f"Artifact: {name}\ntype: {a.get('artifact_type')}\n"
                    f"path: {a.get('path')}\nversion: {a.get('version')}")

        if op in ("artifact_remove", "artifact delete"):
            arts = s.get("artifacts", {})
            if name not in arts:
                return _err(f"artifact '{name}' not found")
            del arts[name]
            _save(s)
            return f"Artifact '{name}' removed"

        # ---- sweeps ----
        if op in ("sweep_add", "sweep create"):
            if not name:
                return _err("sweep name required")
            try:
                cfg = json.loads(sweep_config_json) if sweep_config_json else {}
                if not isinstance(cfg, dict):
                    raise ValueError("bad sweep config")
            except Exception:
                return _err("bad sweep_config_json")
            sweeps = s.setdefault("sweeps", {})
            sweeps[name] = {"name": name, "config": cfg, "max_runs": max_runs,
                            "completed": 0}
            _save(s)
            _audit(f"sweep_add {name}")
            return f"Sweep '{name}' add kiya"

        if op in ("sweeps", "sweep_list"):
            sweeps = s.get("sweeps", {})
            if not sweeps:
                return "SWEEPS: (none)"
            lines = ["SWEEPS:"]
            for n in sweeps:
                lines.append(f"  - {n}")
            return "\n".join(lines)

        if op in ("sweep_show", "sweep get"):
            sweeps = s.get("sweeps", {})
            if name not in sweeps:
                return _err(f"sweep '{name}' not found")
            sw = sweeps[name]
            return (f"Sweep: {name}\nmax_runs: {sw.get('max_runs')}\n"
                    f"config: {json.dumps(sw.get('config', {}))}")

        if op in ("sweep_remove", "sweep delete"):
            sweeps = s.get("sweeps", {})
            if name not in sweeps:
                return _err(f"sweep '{name}' not found")
            del sweeps[name]
            _save(s)
            return f"Sweep '{name}' removed"

        # ---- models ----
        if op in ("model_add", "model create"):
            if not name:
                return _err("model name required")
            if not version:
                return _err("version required")
            key = f"{name}@{version}"
            models = s.setdefault("models", {})
            if key in models:
                return _err(f"model '{key}' already exists")
            models[key] = {"name": name, "version": version, "path": path}
            _save(s)
            _audit(f"model_add {key}")
            return f"Model '{name}' add kiya"

        if op in ("models", "model_list"):
            models = s.get("models", {})
            if not models:
                return "MODELS: (none)"
            lines = ["MODELS:"]
            for k in models:
                lines.append(f"  - {k}")
            return "\n".join(lines)

        if op in ("model_show", "model get"):
            key = name if "@" in name else f"{name}@{version}"
            models = s.get("models", {})
            if key not in models:
                return _err(f"model '{key}' not found")
            m = models[key]
            return (f"Model: {m.get('name')}\nversion: {m.get('version')}\n"
                    f"path: {m.get('path')}")

        if op in ("model_remove", "model delete"):
            key = name if "@" in name else f"{name}@{version}"
            models = s.get("models", {})
            if key not in models:
                return _err(f"model '{key}' not found")
            del models[key]
            _save(s)
            return f"Model '{key}' removed"

        # ---- stats / report / clean ----
        if op in ("stats", "stat"):
            exps = s.get("experiments", {})
            runs = sum(len(e.get("runs", {})) for e in exps.values())
            return (f"experiments: {len(exps)}\nruns: {runs}\n"
                    f"artifacts: {len(s.get('artifacts', {}))}\n"
                    f"sweeps: {len(s.get('sweeps', {}))}\n"
                    f"models: {len(s.get('models', {}))}")

        if op in ("report",):
            lines = ["EXPERIMENTS:"]
            for n in s.get("experiments", {}):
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
            return f"experiments: {len(s.get('experiments', {}))}"

        return _err(f"unknown op '{op}'")
    except Exception as e:
        return _err(str(e))


def handle_wandb_command(text: str = "", raw: str = "") -> Optional[str]:
    t = (text or raw or "").strip()
    if not t:
        return None
    low = t.lower()
    if not (low == "wandb" or low.startswith("wandb ")):
        return None
    parts = t.split()
    if len(parts) == 1:
        return "WANDB LAYER"
    sub = parts[1].lower() if len(parts) > 1 else ""

    if sub == "experiments":
        return tool_wandb(op="experiments")
    if sub in ("experiment", "exp"):
        if len(parts) >= 3 and parts[2].lower() in ("add", "create"):
            name = parts[3] if len(parts) > 3 else ""
            project = parts[4] if len(parts) > 4 else ""
            return tool_wandb(op="experiment_add", name=name, project=project)
        if len(parts) >= 3 and parts[2].lower() in ("show", "get"):
            return tool_wandb(op="experiment_show", name=parts[3] if len(parts) > 3 else "")
        if len(parts) >= 3 and parts[2].lower() in ("remove", "delete", "rm"):
            return tool_wandb(op="experiment_remove", name=parts[3] if len(parts) > 3 else "")
        return tool_wandb(op="experiments")

    if sub == "runs":
        return tool_wandb(op="runs", name=parts[2] if len(parts) > 2 else "")
    if sub == "run":
        if len(parts) >= 4 and parts[2].lower() in ("add", "create"):
            exp = parts[3]
            run = parts[4] if len(parts) > 4 else ""
            cfg = " ".join(parts[5:]) if len(parts) > 5 else "{}"
            return tool_wandb(op="run_add", name=exp, run_name=run,
                             config_json=cfg)
        if len(parts) >= 4 and parts[2].lower() in ("show", "get"):
            return tool_wandb(op="run_show", name=parts[3],
                             run_name=parts[4] if len(parts) > 4 else "")
        if len(parts) >= 4 and parts[2].lower() in ("stop", "finish"):
            return tool_wandb(op="run_stop", name=parts[3],
                             run_name=parts[4] if len(parts) > 4 else "")
        return tool_wandb(op="runs", name=parts[2] if len(parts) > 2 else "")

    if sub in ("metric", "metrics"):
        if len(parts) >= 3 and parts[2].lower() == "log":
            exp = parts[3] if len(parts) > 3 else ""
            run = parts[4] if len(parts) > 4 else ""
            mname = parts[5] if len(parts) > 5 else ""
            val = parts[6] if len(parts) > 6 else "0"
            return tool_wandb(op="metric_log", name=exp, run_name=run,
                             metric_name=mname, value=val)
        if len(parts) >= 3 and parts[2].lower() in ("list", "ls"):
            return tool_wandb(op="metric_list", name=parts[3] if len(parts) > 3 else "",
                             run_name=parts[4] if len(parts) > 4 else "")
        return tool_wandb(op="metric_list", name=parts[2] if len(parts) > 2 else "",
                         run_name=parts[3] if len(parts) > 3 else "")

    if sub == "artifacts":
        if len(parts) == 2:
            return tool_wandb(op="artifacts")
        # maybe route with show/remove?
        if len(parts) >= 3 and parts[2].lower() in ("show", "get"):
            return tool_wandb(op="artifact_show", name=parts[3] if len(parts) > 3 else "")
        if len(parts) >= 3 and parts[2].lower() in ("remove", "delete"):
            return tool_wandb(op="artifact_remove", name=parts[3] if len(parts) > 3 else "")
        return tool_wandb(op="artifacts")
    if sub == "artifact":
        if len(parts) >= 3 and parts[2].lower() in ("add", "create"):
            name = parts[3] if len(parts) > 3 else ""
            atype = parts[4] if len(parts) > 4 else ""
            path = parts[5] if len(parts) > 5 else ""
            return tool_wandb(op="artifact_add", name=name, artifact_type=atype,
                             path=path)
        if len(parts) >= 3 and parts[2].lower() in ("show", "get"):
            return tool_wandb(op="artifact_show", name=parts[3] if len(parts) > 3 else "")
        if len(parts) >= 3 and parts[2].lower() in ("remove", "delete", "rm"):
            return tool_wandb(op="artifact_remove", name=parts[3] if len(parts) > 3 else "")
        return tool_wandb(op="artifacts")

    if sub == "sweeps":
        return tool_wandb(op="sweeps")
    if sub == "sweep":
        if len(parts) >= 3 and parts[2].lower() in ("add", "create"):
            name = parts[3] if len(parts) > 3 else ""
            cfg = " ".join(parts[4:]) if len(parts) > 4 else "{}"
            return tool_wandb(op="sweep_add", name=name, sweep_config_json=cfg)
        if len(parts) >= 3 and parts[2].lower() in ("show", "get"):
            return tool_wandb(op="sweep_show", name=parts[3] if len(parts) > 3 else "")
        if len(parts) >= 3 and parts[2].lower() in ("remove", "delete", "rm"):
            return tool_wandb(op="sweep_remove", name=parts[3] if len(parts) > 3 else "")
        return tool_wandb(op="sweeps")

    if sub == "models":
        return tool_wandb(op="models")
    if sub == "model":
        if len(parts) >= 3 and parts[2].lower() in ("add", "create"):
            name = parts[3] if len(parts) > 3 else ""
            version = parts[4] if len(parts) > 4 else "v1"
            path = parts[5] if len(parts) > 5 else ""
            return tool_wandb(op="model_add", name=name, version=version,
                             path=path)
        if len(parts) >= 3 and parts[2].lower() in ("show", "get"):
            return tool_wandb(op="model_show", name=parts[3] if len(parts) > 3 else "")
        if len(parts) >= 3 and parts[2].lower() in ("remove", "delete", "rm"):
            return tool_wandb(op="model_remove", name=parts[3] if len(parts) > 3 else "")
        return tool_wandb(op="models")

    if sub == "stats":
        return tool_wandb(op="stats")
    if sub == "report":
        return tool_wandb(op="report")
    if sub == "clean":
        confirm = "yes" if (len(parts) > 2 and parts[2].lower() in ("yes", "confirm")) else ""
        return tool_wandb(op="clean", confirm=confirm)

    return "wandb ops: " + ", ".join(
        ["experiment", "run", "metric", "artifact", "sweep", "model", "stats",
         "report", "clean"])


def memory_add(text, namespace="wandb"):
    return "ok"


def memory_search(query, namespace="wandb", k=3):
    return []


def run_op(op="default"):
    return tool_wandb(op=op)


def item_add(text):
    return "ok"


def item_list():
    return []


def handle_wandb(text: str = "", raw: str = "") -> Optional[str]:
    """Registry-facing alias: 'wandb check' shows layer info."""
    t = (text or raw or "").strip()
    parts = t.split()
    if len(parts) >= 2 and parts[0].lower() == "wandb" and parts[1].lower() == "check":
        return handle_wandb_command(parts[0])
    return handle_wandb_command(t, raw)
