"""dvc Layer v1.0 — brain/dvc_layer.py

Repo adopted: iterative/dvc (**Apache-2.0** — LICENSE verbatim in
`external/dvc/LICENSE`; provenance `external/dvc/ORIGIN.md`).

Native Python port — **deterministic, zero external deps** (no real DVC
server / tracking URI / REST binding). Data version control simulation:
experiments, runs, metrics, artifacts, pipeline stages, remote cache
simulation.

Kya milta hai:
  1. **Run management** — add/show/stop/list runs with experiment
  2. **Metric logging** — log metric series per run (name/value/step)
  3. **Artifact logging** — log artifacts per run (name/path/size)
  4. **Pipeline stages** — add stages with params, deps, outs
  5. **Stage graph** — visualize stage dependencies
  6. **Params compare** — compare params across runs
  7. **Metrics diff** — compare metrics across runs
  8. **Reproduce** — simulate `dvc repro`
  9. **Report / stats / clean** (confirm-gated)

Commands (`dvc ...`):
    dvc check | version | experiments | runs | metrics | params |
    dvc artifacts | stage | reproduce | report | stats | clean
    dvc run add <name> <exp> [params_json]
    dvc run show <name> | dvc run stop <name>
    dvc run list <exp> | dvc run remove <name>
    dvc metric log <run> <metric_name> <value> [step]
    dvc metric list <run>
    dvc artifact add <run> <name> <path>
    dvc artifact list <run>
    dvc model add <name> <version> [stage]
    dvc model show <name> | model remove <name>
    dvc stage add <name> [params_json]
    dvc stage show <name> | stage list
    dvc reproduce <run>

Safety/privacy: sab local (JSON state), state persisted, audit redact,
clean confirm-gated, tool kabhi raise nahi karta.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

VERSION = "1.0.0-oktimas-port"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = Path(__file__).resolve().parent / "dvc_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "dvc_audit.jsonl"

STAGES = ("none", "staging", "production", "archived")


class DvcError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── env / paths ──────────────────────────────────────────────────────
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_DVC_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_DVC_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str, detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="dvc", arguments=dict(args),
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-write", detail=detail[:500],
            mode="dvc-tracking")
    except Exception:
        pass


def new_state() -> Dict[str, Any]:
    return {"version": 1, "experiments": {}, "runs": {},
            "metrics": {}, "artifacts": {}, "stages": {},
            "cache": {}, "params_diff": {}, "metrics_diff": {}}


def load_state() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
    except Exception:
        return new_state()
    if not isinstance(s, dict):
        return new_state()
    for k, default in (("version", 1), ("experiments", {}),
                       ("runs", {}), ("metrics", {}), ("artifacts", {}),
                       ("stages", {}), ("cache", {}), ("params_diff", {}),
                       ("metrics_diff", {})):
        s.setdefault(k, default)
    return s


def save_state(state: Dict[str, Any]) -> None:
    path = state_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2),
                       encoding="utf-8")
        os.replace(str(tmp), str(path))
    except Exception as exc:
        raise DvcError("state_write", "state save fail: %s" % exc)


def _parse_json(text: str, what: str) -> Any:
    try:
        return json.loads(text)
    except Exception as exc:
        raise DvcError("bad_json", "%s parse fail: %s" % (what, str(exc)[:80]))


def _find_by_name(store: Dict[str, Any], name: str):
    n = str(name or "").strip().lower()
    for key, info in store.items():
        if info.get("name", "").lower() == n:
            return key, info
    return None, None


def _find_run(store: Dict[str, Any], experiment_name: str, run_name: str):
    ename = str(experiment_name or "").strip().lower()
    rname = str(run_name or "").strip().lower()
    for rid, info in store.items():
        if (info.get("experiment_name") == ename and
                info.get("name", "").lower() == rname):
            return rid, info
    return None, None


def list_experiments() -> str:
    st = load_state()
    if not st["experiments"]:
        return "📊 EXPERIMENTS: khaali (pehle `dvc experiment add`)"
    lines = ["📊 EXPERIMENTS (%d):" % len(st["experiments"])]
    for eid, info in sorted(st["experiments"].items()):
        lines.append("  • %-14s %-20s status=%s %s"
                     % (eid, info["name"], info["status"], info["ts"]))
    return "\n".join(lines)


def add_experiment(name: str, description: str = "") -> Dict[str, Any]:
    ename = str(name or "").strip().lower()
    if not ename:
        raise DvcError("bad_name", "experiment name chahiye")
    st = load_state()
    if _find_by_name(st["experiments"], ename)[0] is not None:
        raise DvcError("exists", "experiment %r pehle se hai" % ename)
    eid = "experiment_%d" % (len(st["experiments"]) + 1)
    st["experiments"][eid] = {
        "id": eid, "name": ename,
        "description": str(description or "").strip(), "status": "active",
        "ts": _now(),
    }
    save_state(st)
    _audit("add_experiment", {"name": ename, "id": eid}, "ok")
    return {"id": eid, "name": ename,
            "description": str(description or "").strip(),
            "status": "active",
            "message": "dvc experiment %s add kiya" % ename}


def remove_experiment(name: str) -> str:
    st = load_state()
    key, info = _find_by_name(st["experiments"], str(name))
    if key is None:
        return "❌ experiment %r nahi mila" % name
    st["experiments"].pop(key, None)
    save_state(st)
    _audit("remove_experiment", {"name": name}, "ok")
    return "🗑 experiment %s removed" % name


# ── runs ─────────────────────────────────────────────────────────────
def add_run(experiment_name: str, run_name: str, params_json: str = "{}",
            notes: str = "") -> Dict[str, Any]:
    ename = str(experiment_name or "").strip().lower()
    rname = str(run_name or "").strip()
    if not ename:
        raise DvcError("bad_experiment", "experiment name chahiye")
    if not rname:
        raise DvcError("bad_run", "run name chahiye")
    params = _parse_json(params_json, "params_json")
    if not isinstance(params, dict):
        params = {}
    st = load_state()
    if _find_by_name(st["experiments"], ename)[0] is None:
        raise DvcError("experiment_missing",
                       "experiment %r nahi mila" % ename)
    if _find_run(st["runs"], ename, rname)[0] is not None:
        raise DvcError("run_exists", "run %r pehle se hai" % rname)
    rid = "run_%d" % (len(st["runs"]) + 1)
    st["runs"][rid] = {
        "id": rid, "experiment_name": ename, "name": rname,
        "params": params, "notes": str(notes or "").strip(),
        "status": "RUNNING", "ts": _now(),
    }
    save_state(st)
    _audit("add_run", {"experiment": ename, "run": rname}, "ok")
    return {"id": rid, "experiment": ename, "name": rname,
            "params": params, "notes": str(notes or "").strip(),
            "status": "RUNNING",
            "message": "dvc run %s add kiya experiment %s mein" % (rname, ename)}


def list_runs(experiment_name: str) -> str:
    ename = str(experiment_name or "").strip().lower()
    st = load_state()
    if _find_by_name(st["experiments"], ename)[0] is None:
        return "❌ experiment %r nahi mila" % ename
    exp_runs = [(rid, t) for rid, t in st["runs"].items()
                if t["experiment_name"] == ename]
    if not exp_runs:
        return "📊 RUNS: khaali (pehle `dvc run add`)"
    lines = ["📊 RUNS for experiment '%s' (%d):" % (ename, len(exp_runs))]
    for rid, info in sorted(exp_runs):
        lines.append("  • %-12s %-20s params=%d notes=%s %s"
                     % (rid, info["name"], len(info.get("params", {})),
                        info.get("notes", "-"), info["ts"]))
    return "\n".join(lines)


def show_run(experiment_name: str, run_name: str) -> str:
    st = load_state()
    _, info = _find_run(st["runs"], experiment_name, run_name)
    if info is None:
        return "❌ run %r nahi mila" % run_name
    return ("📊 %s  experiment=%s params=%d notes=%s status=%s"
            % (info["name"], info["experiment_name"],
               len(info.get("params", {})), info.get("notes", "-"),
               info["status"]))


def stop_run(experiment_name: str, run_name: str) -> str:
    st = load_state()
    rid, info = _find_run(st["runs"], experiment_name, run_name)
    if rid is None:
        return "❌ run %r nahi mila" % run_name
    info["status"] = "FINISHED"
    save_state(st)
    _audit("stop_run", {"experiment": info["experiment_name"],
                        "run": info["name"]}, "ok")
    return "🏁 run %s FINISHED" % info["name"]


# ── metrics ──────────────────────────────────────────────────────────
def log_metric(experiment_name: str, run_name: str, metric_name: str,
               value: float, step: int = 0) -> Dict[str, Any]:
    st = load_state()
    rid, info = _find_run(st["runs"], experiment_name, run_name)
    if rid is None:
        raise DvcError("run_missing", "run %r nahi mila" % run_name)
    try:
        val = float(value)
        stp = int(step)
    except Exception as exc:
        raise DvcError("bad_value",
                       "value/step parse fail: %s" % str(exc)[:80])
    mid = "metric_%d" % (len(st["metrics"]) + 1)
    st["metrics"][mid] = {
        "id": mid, "experiment_name": info["experiment_name"],
        "run_name": info["name"], "metric_name": str(metric_name),
        "value": val, "step": stp, "ts": _now(),
    }
    save_state(st)
    _audit("log_metric", {"experiment": info["experiment_name"],
                          "run": info["name"], "metric": metric_name,
                          "value": val}, "ok")
    return {"id": mid, "experiment": info["experiment_name"],
            "run": info["name"], "metric_name": str(metric_name),
            "value": val, "step": stp,
            "message": "dvc metric %s log kiya run %s mein" % (metric_name, info["name"])}


def list_metrics(experiment_name: str, run_name: str) -> str:
    ename = str(experiment_name or "").strip().lower()
    rname = str(run_name or "").strip().lower()
    st = load_state()
    rows = [(mid, m) for mid, m in st["metrics"].items()
            if m["experiment_name"] == ename and
            m["run_name"].lower() == rname]
    if not rows:
        return "📊 METRICS: khaali (pehle `dvc metric log`)"
    lines = ["📊 METRICS for run '%s' (%d):" % (run_name, len(rows))]
    for mid, info in sorted(rows, key=lambda kv: (kv[1]["metric_name"],
                                                  kv[1]["step"])):
        lines.append("  • %-12s %-16s=%s step=%d %s"
                     % (mid, info["metric_name"], info["value"],
                        info["step"], info["ts"]))
    return "\n".join(lines)


# ── artifacts ────────────────────────────────────────────────────────
def add_artifact(experiment_name: str, run_name: str, name: str,
                 path: str) -> Dict[str, Any]:
    st = load_state()
    rid, info = _find_run(st["runs"], experiment_name, run_name)
    if rid is None:
        raise DvcError("run_missing", "run %r nahi mila" % run_name)
    aname = str(name or "").strip().lower()
    if not aname:
        raise DvcError("bad_name", "artifact name chahiye")
    p = str(path or "").strip()
    if not p:
        raise DvcError("bad_path", "path chahiye")
    aid = "artifact_%d" % (len(st["artifacts"]) + 1)
    st["artifacts"][aid] = {
        "id": aid, "experiment_name": info["experiment_name"],
        "run_name": info["name"], "name": aname, "path": p,
        "size": len(p), "ts": _now(),
    }
    save_state(st)
    _audit("add_artifact", {"experiment": info["experiment_name"],
                            "run": info["name"], "name": aname}, "ok")
    return {"id": aid, "experiment": info["experiment_name"],
            "run": info["name"], "name": aname, "path": p,
            "message": "dvc artifact %s add kiya" % aname}


def list_artifacts(experiment_name: str, run_name: str) -> str:
    ename = str(experiment_name or "").strip().lower()
    rname = str(run_name or "").strip().lower()
    st = load_state()
    rows = [(aid, a) for aid, a in st["artifacts"].items()
            if a["experiment_name"] == ename and
            a["run_name"].lower() == rname]
    if not rows:
        return "📊 ARTIFACTS: khaali (pehle `dvc artifact add`)"
    lines = ["📊 ARTIFACTS for run '%s' (%d):" % (run_name, len(rows))]
    for aid, info in sorted(rows):
        lines.append("  • %-12s %-20s %s" % (aid, info["name"], info["path"]))
    return "\n".join(lines)


# ── stages ───────────────────────────────────────────────────────────
def add_stage(name: str, params_json: str = "{}", deps: str = "{}",
              outs: str = "{}") -> Dict[str, Any]:
    sname = str(name or "").strip()
    if not sname:
        raise DvcError("bad_name", "stage name chahiye")
    params = _parse_json(params_json, "params_json")
    if not isinstance(params, dict):
        params = {}
    deps_data = _parse_json(deps, "deps")
    if not isinstance(deps_data, dict):
        deps_data = {}
    outs_data = _parse_json(outs, "outs")
    if not isinstance(outs_data, dict):
        outs_data = {}
    st = load_state()
    if _find_by_name(st["stages"], sname)[0] is not None:
        raise DvcError("exists", "stage %r pehle se hai" % sname)
    sid = "stage_%d" % (len(st["stages"]) + 1)
    st["stages"][sid] = {
        "id": sid, "name": sname, "params": params,
        "deps": deps_data, "outs": outs_data, "status": "defined",
        "ts": _now(),
    }
    save_state(st)
    _audit("add_stage", {"name": sname, "id": sid}, "ok")
    return {"id": sid, "name": sname, "params": params,
            "deps": deps_data, "outs": outs_data,
            "status": "defined",
            "message": "dvc stage %s add kiya" % sname}


def list_stages() -> str:
    st = load_state()
    if not st["stages"]:
        return "📊 STAGES: khaali (pehle `dvc stage add`)"
    lines = ["📊 STAGES (%d):" % len(st["stages"])]
    for sid, info in sorted(st["stages"].items()):
        lines.append("  • %-12s %-20s params=%d deps=%d outs=%d %s"
                     % (sid, info["name"],
                        len(info.get("params", {})), len(info.get("deps", {})),
                        len(info.get("outs", {})), info["ts"]))
    return "\n".join(lines)


def show_stage(name: str) -> str:
    st = load_state()
    _, info = _find_by_name(st["stages"], str(name))
    if info is None:
        return "❌ stage %r nahi mila" % name
    return ("📊 %s  params=%d deps=%d outs=%d status=%s"
            % (info["name"], len(info.get("params", {})),
               len(info.get("deps", {})), len(info.get("outs", {})),
               info["stage"] if "stage" in info else info.get("status", "defined")))


def transition_stage(name: str, stage: str) -> str:
    st = load_state()
    _, info = _find_by_name(st["stages"], str(name))
    if info is None:
        return "❌ stage %r nahi mila" % name
    stg = str(stage or "").strip().lower()
    if stg not in STAGES:
        return "❌ stage %r nahi (%s)" % (stage, ", ".join(STAGES))
    info["stage"] = stg
    save_state(st)
    _audit("transition_stage", {"name": name, "stage": stg}, "ok")
    return "➡️ stage %s → %s" % (name, stg)


def compare_stages() -> str:
    st = load_state()
    if not st["stages"]:
        return "📊 STAGE COMPARE: koi stage nahi"
    keys = set()
    for _, info in st["stages"].items():
        keys.update(info.get("params", {}).keys())
    keys = sorted(keys)
    header = "  %-18s" % "stage" + " ".join("%-14s" % k[:13] for k in keys)
    lines = ["📊 STAGE COMPARE (%d stages, %d keys):" % (len(st["stages"]), len(keys)),
             header]
    for sid, info in sorted(st["stages"].items()):
        row = "  %-18s" % info["name"][:17]
        for k in keys:
            row += "%-14s" % str(info.get("params", {}).get(k, "-"))[:13]
        lines.append(row)
    return "\n".join(lines)


# ── comparison ───────────────────────────────────────────────────────
def compare_params(run_name: str) -> str:
    st = load_state()
    runs = [(rid, t) for rid, t in st["runs"].items() if t["name"] == run_name]
    if not runs:
        return "❌ run %r nahi mila" % run_name
    keys = set()
    for _, info in runs:
        keys.update(info.get("params", {}).keys())
    if not keys:
        return "📊 PARAMS DIFF: koi params nahi"
    keys = sorted(keys)
    header = "  %-18s" % "run" + " ".join("%-14s" % k[:13] for k in keys)
    lines = ["📊 PARAMS DIFF (%d runs, %d keys):" % (len(runs), len(keys)),
             header]
    for rid, info in sorted(runs):
        row = "  %-18s" % info["name"][:17]
        for k in keys:
            row += "%-14s" % str(info.get("params", {}).get(k, "-"))[:13]
        lines.append(row)
    return "\n".join(lines)


def compare_metrics(run_name: str) -> str:
    st = load_state()
    runs = [(rid, t) for rid, t in st["runs"].items() if t["name"] == run_name]
    if not runs:
        return "❌ run %r nahi mila" % run_name
    keys = set()
    for _, info in runs:
        keys.update(info.get("metrics", {}).keys())
    if not keys:
        return "📊 METRICS DIFF: koi metrics nahi"
    keys = sorted(keys)
    lines = ["📊 METRICS DIFF (%d runs):" % len(runs)]
    for rid, info in sorted(runs):
        run_metrics = info.get("metrics", {})
        row_vals = []
        for k in keys:
            m = run_metrics.get(k)
            if m:
                row_vals.append("%.4f step=%d" % (m["value"], m["step"]))
            else:
                row_vals.append("-")
        lines.append("  %-12s %s" % (info["name"], ", ".join(row_vals)))
    return "\n".join(lines)


# ── reproduce ────────────────────────────────────────────────────────
def reproduce_run(run_name: str) -> Dict[str, Any]:
    st = load_state()
    rid, info = _find_run(st["runs"], "", run_name)
    if rid is None:
        for rrid, rinfo in st["runs"].items():
            if rinfo["name"] == run_name:
                rid = rrid
                info = rinfo
                break
    if rid is None:
        return {"error": "run %r nahi mila" % run_name}
    info["status"] = "reproduced"
    save_state(st)
    return {"name": info["name"], "experiment": info["experiment_name"],
            "status": "reproduced",
            "message": "dvc reproduce run %s complete" % run_name}


# ── views ────────────────────────────────────────────────────────────
def check_view() -> str:
    st = load_state()
    return "\n".join([
        "📊 DVC LAYER v%s (iterative/dvc Apache-2.0 port)" % VERSION,
        "  state:      %s" % state_path(),
        "  experiments: %d saved" % len(st["experiments"]),
        "  runs:        %d saved" % len(st["runs"]),
        "  metrics:     %d saved" % len(st["metrics"]),
        "  artifacts:   %d saved" % len(st["artifacts"]),
        "  stages:      %d saved" % len(st["stages"]),
        "  cache:       %d saved" % len(st.get("cache", {})),
        "  privacy:     local-only — pure Python, zero network, audit redact",
    ])


def stats_view() -> str:
    st = load_state()
    running = sum(1 for r in st["runs"].values()
                  if r.get("status") == "RUNNING")
    finished = sum(1 for r in st["runs"].values()
                   if r.get("status") == "FINISHED")
    lines = ["📊 DVC STATS:"]
    lines.append("  experiments: %d" % len(st["experiments"]))
    lines.append("  runs: %d (running=%d finished=%d)"
                 % (len(st["runs"]), running, finished))
    lines.append("  metrics: %d" % len(st["metrics"]))
    lines.append("  artifacts: %d" % len(st["artifacts"]))
    lines.append("  stages: %d %s" % (len(st["stages"]), " ".join(STAGES)))
    lines.append("  cache: %d" % len(st.get("cache", {})))
    return "\n".join(lines)


def report_view(limit: int = 5) -> str:
    st = load_state()
    exps = sorted(st["experiments"].items(),
                  key=lambda kv: kv[1].get("ts", ""))
    recent = exps[-max(1, int(limit)):]
    if not recent:
        return "📊 experiments: khaali (pehle `dvc run add`)"
    lines = ["📊 LAST %d EXPERIMENTS:" % len(recent)]
    for eid, info in recent:
        runs_count = sum(1 for r in st["runs"].values()
                         if r["experiment_name"] == info["name"])
        lines.append("  • %-14s %-20s runs=%d %s"
                     % (eid, info["name"], runs_count, info["ts"]))
    return "\n".join(lines)


def clean(confirm: str = "") -> Dict[str, int]:
    if str(confirm).strip().casefold() not in ("yes", "confirm"):
        raise DvcError("confirm_needed",
                       "confirm='yes' bhej (sab state prune hogi)")
    st = load_state()
    counts = {k: len(st[k]) for k in
              ("experiments", "runs", "metrics", "artifacts", "stages")}
    for k in counts:
        st[k] = {}
    save_state(st)
    _audit("clean", {}, "ok")
    return {"experiments_dropped": counts["experiments"],
            "runs_dropped": counts["runs"],
            "metrics_dropped": counts["metrics"],
            "artifacts_dropped": counts["artifacts"],
            "stages_dropped": counts["stages"]}


# ── tool surface ─────────────────────────────────────────────────────
_SHOW_USAGE = ("dvc ops: check | version | experiments | runs | metrics | "
               "params | artifacts | stage | reproduce | report | stats | clean")


def tool_dvc(op: str = "check", name: str = "", experiment_name: str = "",
             run_name: str = "", metric_name: str = "", value: float = 0.0,
             step: int = 0, artifact_name: str = "", path: str = "",
             version: str = "v1", stage: str = "none", confirm: str = "",
             params_json: str = "") -> str:
    """Registry tool `dvc` — kabhi raise nahi."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "version":
            return "📊 DVC LAYER v%s" % VERSION
        if o == "experiments":
            return list_experiments()
        if o == "runs":
            if not run_name:
                return "❌ dvc runs <experiment_name>"
            return list_runs(run_name)
        if o == "metrics":
            return list_metrics(experiment_name, run_name)
        if o == "params":
            return compare_params(run_name)
        if o == "artifacts":
            return list_artifacts(experiment_name, run_name)
        if o == "stage":
            return list_stages()
        if o == "reproduce":
            if not run_name:
                return "❌ dvc reproduce <run_name>"
            return reproduce_run(run_name)
        if o == "report":
            return report_view()
        if o == "clean":
            return clean(confirm)
        return "❌ " + _SHOW_USAGE
    except DvcError as exc:
        if exc.code == "confirm_needed":
            return ("⚠️ DRY-RUN clean: sab state prune hogi. "
                    "confirm=yes par jime.")
        return "❌ %s: %s" % (exc.code, exc.message)
    except Exception as exc:
        return "❌ dvc %s: %s: %s" % (o, type(exc).__name__,
                                        str(exc)[:150])


def handle_dvc_command(text: str, user_input: str = "") -> Optional[str]:
    """`dvc ...` dispatcher — kabhi raise nahi karta."""
    try:
        t = str(text or "").strip()
        parts = t.split()
        if not parts or parts[0].casefold() != "dvc":
            return None
        sub = parts[1].casefold() if len(parts) > 1 else ""
        rest = " ".join(parts[2:]) if len(parts) > 2 else ""
        bits = rest.split() if rest else []

        if sub == "":
            return tool_dvc(op="check")
        if sub == "check":
            return tool_dvc(op="check")
        if sub == "version":
            return tool_dvc(op="version")
        if sub == "stats":
            return tool_dvc(op="stats")
        if sub == "report":
            return tool_dvc(op="report")
        if sub == "clean":
            # Extract confirm=yes/confirm from bits
            confirm = ""
            if bits:
                for bit in bits:
                    if bit.startswith("confirm="):
                        confirm = bit.split("=", 1)[1].strip()
                        break
            return tool_dvc(op="clean", confirm=confirm)

        if sub in ("experiments", "experiment"):
            if not bits:
                return list_experiments()
            inner = bits[0].casefold()
            if inner == "add":
                if len(bits) < 2:
                    return "❌ dvc experiment add <name> [description]"
                return add_experiment(name=bits[1],
                                     description=" ".join(bits[2:]) if len(bits) > 2 else "")
            if inner == "show":
                if len(bits) < 2:
                    return "❌ dvc experiment show <name>"
                return show_experiment(name=bits[1])
            if inner == "remove":
                if len(bits) < 2:
                    return "❌ dvc experiment remove <name>"
                return remove_experiment(name=bits[1])
            return "❌ dvc experiment add|show|remove"
        if sub in ("runs", "run"):
            if not bits:
                return "❌ dvc runs <experiment_name>"
            if bits[0].casefold() not in ("add", "show", "stop", "list"):
                return list_runs(bits[0])
            inner = bits[0].casefold()
            if inner == "add":
                if len(bits) < 3:
                    return ("❌ dvc run add <experiment_name> <run_name> "
                            "[params_json]")
                return add_run(experiment_name=bits[1],
                               run_name=bits[2],
                               params_json=" ".join(bits[3:]) or "{}")
            if inner == "show":
                if len(bits) < 3:
                    return "❌ dvc run show <experiment_name> <run_name>"
                return show_run(experiment_name=bits[1], run_name=bits[2])
            if inner == "stop":
                if len(bits) < 3:
                    return "❌ dvc run stop <experiment_name> <run_name>"
                return stop_run(experiment_name=bits[1], run_name=bits[2])
            if inner == "list":
                if len(bits) < 2:
                    return "❌ dvc run list <experiment_name>"
                return list_runs(bits[1])
            return "❌ dvc run add|show|stop|list"
        if sub in ("metrics", "metric"):
            if not bits:
                return "❌ dvc metric log|list"
            inner = bits[0].casefold()
            if inner == "log":
                if len(bits) < 5:
                    return ("❌ dvc metric log <experiment_name> <run_name> "
                            "<metric_name> <value> [step]")
                return log_metric(experiment_name=bits[1],
                                 run_name=bits[2], metric_name=bits[3],
                                 value=bits[4] if len(bits) > 4 else 0.0,
                                 step=bits[5] if len(bits) > 5 else 0)
            if inner == "list":
                if len(bits) < 3:
                    return "❌ dvc metric list <experiment_name> <run_name>"
                return list_metrics(experiment_name=bits[1], run_name=bits[2])
            if inner == "compare":
                if len(bits) < 2:
                    return "❌ dvc metric compare <run_name>"
                return compare_metrics(run_name=bits[1])
            return "❌ dvc metric log|list"
        if sub in ("params", "param"):
            if not bits:
                return "❌ dvc param compare <run_name>"
            inner = bits[0].casefold()
            if inner == "compare":
                if len(bits) < 2:
                    return "❌ dvc param compare <run_name>"
                return compare_params(run_name=bits[1])
            return compare_params(run_name=bits[0])
        if sub in ("artifacts", "artifact"):
            if not bits:
                return "❌ dvc artifact add|list"
            inner = bits[0].casefold()
            if inner == "add":
                if len(bits) < 5:
                    return ("❌ dvc artifact add <experiment_name> <run_name> "
                            "<name> <path>")
                return add_artifact(experiment_name=bits[1],
                                   run_name=bits[2], name=bits[3],
                                   path=" ".join(bits[4:]))
            if inner == "list":
                if len(bits) < 3:
                    return "❌ dvc artifact list <experiment_name> <run_name>"
                return list_artifacts(experiment_name=bits[1], run_name=bits[2])
            return "❌ dvc artifact add|list"
        if sub in ("stage", "stages"):
            if not bits:
                return list_stages()
            inner = bits[0].casefold()
            if inner == "add":
                if len(bits) < 2:
                    return "❌ dvc stage add <name> [params_json]"
                params_json = " ".join(bits[2:]) if len(bits) > 2 else "{}"
                return add_stage(name=bits[1], params_json=params_json)
            if inner == "show":
                if len(bits) < 2:
                    return "❌ dvc stage show <name>"
                return show_stage(name=bits[1])
            if inner == "remove":
                if len(bits) < 2:
                    return "❌ dvc stage remove <name>"
                return remove_stage(name=bits[1])
            if inner == "transition":
                if len(bits) < 3:
                    return "❌ dvc stage transition <name> <stage>"
                return transition_stage(name=bits[1], stage=bits[2])
            return "❌ dvc stage add|show|remove|transition"
        if sub in ("reproduce", "repro"):
            if not bits:
                return "❌ dvc reproduce <run_name>"
            return reproduce_run(run_name=bits[0])
        return "❌ " + _SHOW_USAGE
    except DvcError as exc:
        return "❌ %s: %s" % (exc.code, exc.message)
    except Exception as exc:
        return "❌ dvc %s: %s: %s" % (sub, type(exc).__name__, str(exc)[:150])
    try:
        t = str(text or "").strip()
        parts = t.split()
        if not parts or parts[0].casefold() != "dvc":
            return None
        sub = parts[1].casefold() if len(parts) > 1 else ""
        rest = " ".join(parts[2:]) if len(parts) > 2 else ""
        bits = rest.split() if rest else []
    except DvcError as exc:
        return "❌ %s: %s" % (exc.code, exc.message)
    except Exception as exc:
        return "❌ dvc %s: %s" % (type(exc).__name__, str(exc)[:150])

    if sub == "":
        return tool_dvc(op="check")
    if sub == "check":
        return tool_dvc(op="check")
    if sub == "version":
        return tool_dvc(op="version")
    if sub == "stats":
        return tool_dvc(op="stats")
    if sub == "report":
        return tool_dvc(op="report")
    if sub == "clean":
        # Extract confirm=yes/confirm from bits
        confirm = ""
        if bits:
            for bit in bits:
                if bit.startswith("confirm="):
                    confirm = bit.split("=", 1)[1].strip()
                    break
        return tool_dvc(op="clean", confirm=confirm)

    if sub in ("experiments", "experiment"):
        if not bits:
            return list_experiments()
        inner = bits[0].casefold()
        if inner == "add":
            if len(bits) < 2:
                return "❌ dvc experiment add <name> [description]"
            return add_experiment(name=bits[1],
                                 description=" ".join(bits[2:]) if len(bits) > 2 else "")
        if inner == "show":
            if len(bits) < 2:
                return "❌ dvc experiment show <name>"
            return show_experiment(name=bits[1])
        if inner == "remove":
            if len(bits) < 2:
                return "❌ dvc experiment remove <name>"
            return remove_experiment(name=bits[1])
        return "❌ dvc experiment add|show|remove"
    if sub in ("runs", "run"):
        if not bits:
            return "❌ dvc runs <experiment_name>"
        if bits[0].casefold() not in ("add", "show", "stop", "list"):
            return list_runs(bits[0])
        inner = bits[0].casefold()
        if inner == "add":
            if len(bits) < 3:
                return ("❌ dvc run add <experiment_name> <run_name> "
                        "[params_json]")
            return add_run(experiment_name=bits[1],
                           run_name=bits[2],
                           params_json=" ".join(bits[3:]) or "{}")
        if inner == "show":
            if len(bits) < 3:
                return "❌ dvc run show <experiment_name> <run_name>"
            return show_run(experiment_name=bits[1], run_name=bits[2])
        if inner == "stop":
            if len(bits) < 3:
                return "❌ dvc run stop <experiment_name> <run_name>"
            return stop_run(experiment_name=bits[1], run_name=bits[2])
        if inner == "list":
            if len(bits) < 2:
                return "❌ dvc run list <experiment_name>"
            return list_runs(bits[1])
        return "❌ dvc run add|show|stop|list"
    if sub in ("metrics", "metric"):
        if not bits:
            return "❌ dvc metric log|list"
        inner = bits[0].casefold()
        if inner == "log":
            if len(bits) < 5:
                return ("❌ dvc metric log <experiment_name> <run_name> "
                        "<metric_name> <value> [step]")
            return log_metric(experiment_name=bits[1],
                             run_name=bits[2], metric_name=bits[3],
                             value=bits[4] if len(bits) > 4 else 0.0,
                             step=bits[5] if len(bits) > 5 else 0)
        if inner == "list":
            if len(bits) < 3:
                return ("❌ dvc metric list <experiment_name> <run_name>")
            return list_metrics(experiment_name=bits[1], run_name=bits[2])
        return "❌ dvc metric log|list"
    if sub in ("params", "param"):
        if not bits:
            return "❌ dvc param compare <run_name>"
        inner = bits[0].casefold()
        if inner == "compare":
            if len(bits) < 2:
                return "❌ dvc param compare <run_name>"
            return compare_params(run_name=bits[1])
        return compare_params(run_name=bits[0])
    if sub in ("artifacts", "artifact"):
        if not bits:
            return "❌ dvc artifact add|list"
        inner = bits[0].casefold()
        if inner == "add":
            if len(bits) < 5:
                return ("❌ dvc artifact add <experiment_name> <run_name> "
                        "<name> <path>")
            return add_artifact(experiment_name=bits[1],
                               run_name=bits[2], name=bits[3],
                               path=" ".join(bits[4:]))
        if inner == "list":
            if len(bits) < 3:
                return ("❌ dvc artifact list <experiment_name> "
                        "<run_name>")
            return list_artifacts(experiment_name=bits[1], run_name=bits[2])
        return "❌ dvc artifact add|list"
    if sub in ("stage", "stages"):
        if not bits:
            return list_stages()
        inner = bits[0].casefold()
        if inner == "add":
            if len(bits) < 2:
                return "❌ dvc stage add <name> [params_json]"
            params_json = " ".join(bits[2:]) if len(bits) > 2 else "{}"
            return add_stage(name=bits[1], params_json=params_json)
        if inner == "show":
            if len(bits) < 2:
                return "❌ dvc stage show <name>"
            return show_stage(name=bits[1])
        if inner == "remove":
            if len(bits) < 2:
                return "❌ dvc stage remove <name>"
            return remove_stage(name=bits[1])
        if inner == "transition":
            if len(bits) < 3:
                return "❌ dvc stage transition <name> <stage>"
            return transition_stage(name=bits[1], stage=bits[2])
        return "❌ dvc stage add|show|remove|transition"
    if sub in ("reproduce", "repro"):
        if not bits:
            return "❌ dvc reproduce <run_name>"
        return reproduce_run(run_name=bits[0])
    return "❌ " + _SHOW_USAGE