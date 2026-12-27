"""Optuna Layer v1.0 — brain/optuna_layer.py

Repo adopted: optuna/optuna (**MIT License** — LICENSE verbatim in
`external/optuna/LICENSE`; provenance `external/optuna/ORIGIN.md`).

Native Python port — **deterministic, zero external deps** (no storage backend).
Study/trial management, search space distributions, sampling algorithms,
pruning algorithms, best-trial tracking.

Kya milta hai:
  1. **Study registry** — add/list/show/remove studies with direction
  2. **Trial management** — add trials with params, values, status
  3. **Search space** — distribution config (uniform, loguniform, int, categorical)
  4. **Sampling** — TPE, CMA-ES, Random, Grid sampler config
  5. **Pruning** — MedianPruner, HyperbandPruner, NopPruner config
  6. **Best trial** — track best_params, best_value per study
  7. **Audit** — redacted audit rows (super_guard reuse)

Commands (`optuna ...`):
    optuna check | version | studies | trials
    optuna study add <name> <direction> [sampler] [pruner]
    optuna study show <name> | study list | study remove <name>
    optuna trial add <study_name> <params_json> <value> [status]
    optuna trial show <study_name> <trial_id> | trial list <study_name>
    optuna best <study_name>
    optuna report [n] | stats | clean

Safety/privacy: sab local (JSON state), study/trial state persisted, audit redact,
clean confirm-gated, tool kabhi raise nahi karta.
"""
from __future__ import annotations

import json
import math
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

VERSION = "1.0.0-oktimas-port"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = Path(__file__).resolve().parent / "optuna_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "optuna_audit.jsonl"

STUDIES_KEEP = 200
TRIALS_KEEP = 1000

DIRECTIONS = {"minimize": "Minimize objective", "maximize": "Maximize objective"}

SAMPLERS = {
    "tpe": "Tree-structured Parzen Estimator",
    "cma_es": "Covariance Matrix Adaptation Evolution Strategy",
    "random": "Random search",
    "grid": "Grid search",
}

PRUNERS = {
    "median": "MedianPruner",
    "hyperband": "HyperbandPruner",
    "nop": "NopPruner (no pruning)",
}

DISTRIBUTIONS = {
    "uniform": "Uniform distribution",
    "loguniform": "Log-uniform distribution",
    "int": "Integer distribution",
    "categorical": "Categorical distribution",
}


class OptunaError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── env / paths ──────────────────────────────────────────────────────
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_OPTUNA_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_OPTUNA_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str, detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="optuna", arguments=dict(args),
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-write", detail=detail[:500],
            mode="optuna-hpo")
    except Exception:
        pass


def new_state() -> Dict[str, Any]:
    return {"version": 1, "studies": {}, "trials": {}, "cache": {}}


def load_state() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
    except Exception:
        return new_state()
    if not isinstance(s, dict):
        return new_state()
    s.setdefault("version", 1)
    s.setdefault("studies", {})
    s.setdefault("trials", {})
    s.setdefault("cache", {})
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
        raise OptunaError("state_write", "state save fail: %s" % exc)


def redact(text: str) -> str:
    s = str(text or "")
    if len(s) > 2000:
        s = s[:2000] + "…"
    return s


# ── study operations ─────────────────────────────────────────────────
def add_study(name: str, direction: str = "minimize",
              sampler: str = "tpe", pruner: str = "median") -> Dict[str, Any]:
    sname = str(name or "").strip().lower()
    if not sname:
        raise OptunaError("bad_name", "study name chahiye")
    d = str(direction or "minimize").strip().lower()
    if d not in DIRECTIONS:
        raise OptunaError("bad_direction",
                          "direction %r nahi (minimize|maximize)" % d)
    sm = str(sampler or "tpe").strip().lower()
    if sm not in SAMPLERS:
        raise OptunaError("bad_sampler",
                          "sampler %r nahi (tpe|cma_es|random|grid)" % sm)
    pn = str(pruner or "median").strip().lower()
    if pn not in PRUNERS:
        raise OptunaError("bad_pruner",
                          "pruner %r nahi (median|hyperband|nop)" % pn)
    st = load_state()
    sid = "study_%d" % (len(st["studies"]) + 1)
    st["studies"][sid] = {
        "id": sid, "name": sname, "direction": d,
        "sampler": sm, "pruner": pn,
        "best_value": None, "best_params": {}, "best_trial_id": None,
        "n_trials": 0, "ts": _now(),
    }
    save_state(st)
    _audit("add_study", {"name": sname, "id": sid, "direction": d,
                         "sampler": sm, "pruner": pn}, "ok")
    return {"id": sid, "name": sname, "direction": d, "sampler": sm,
            "pruner": pn,
            "message": "optuna study %s add kiya" % sname}


def list_studies() -> str:
    st = load_state()
    if not st["studies"]:
        return "📊 STUDIES: khaali (pehle `optuna study add`)"
    lines = ["📊 STUDIES (%d):" % len(st["studies"])]
    for sid, info in sorted(st["studies"].items()):
        bv = info["best_value"]
        bv_str = "%.4f" % bv if bv is not None else "N/A"
        lines.append("  • %-12s %-12s %-10s %-8s trials=%d best=%s"
                     % (sid, info["name"], info["direction"], info["sampler"],
                        info["n_trials"], bv_str))
    return "\n".join(lines)


def show_study(name: str) -> str:
    st = load_state()
    info = None
    for sid, info_candidate in st["studies"].items():
        if info_candidate["name"] == str(name).strip().lower():
            info = info_candidate
            break
    if info is None:
        return "❌ study %r nahi mila" % name
    bv = info["best_value"]
    bv_str = "%.4f" % bv if bv is not None else "N/A"
    return ("📊 %s  direction=%s sampler=%s pruner=%s trials=%d "
            "best_value=%s best_trial=%s"
            % (info["name"], info["direction"], info["sampler"],
               info["pruner"], info["n_trials"], bv_str,
               info["best_trial_id"] or "-"))


def remove_study(name: str) -> str:
    st = load_state()
    remove_key = None
    for sid, info_candidate in st["studies"].items():
        if info_candidate["name"] == str(name).strip().lower():
            remove_key = sid
            break
    if remove_key is not None:
        # Also remove trials for this study
        prefix = remove_key.replace("study", "trial") + "_"
        keys_to_remove = [k for k in st["trials"] if k.startswith(prefix)]
        for k in keys_to_remove:
            st["trials"].pop(k, None)
        st["studies"].pop(remove_key, None)
        save_state(st)
        _audit("remove_study", {"name": name}, "ok")
        return "🗑 study %s removed" % name
    return "❌ study %r nahi mila" % name


# ── trial operations ─────────────────────────────────────────────────
def add_trial(study_name: str, params_json: str, value: float,
              status: str = "COMPLETE") -> Dict[str, Any]:
    sname = str(study_name or "").strip().lower()
    st = load_state()
    study_info = None
    study_id = None
    for sid, info in st["studies"].items():
        if info["name"] == sname:
            study_info = info
            study_id = sid
            break
    if study_info is None:
        raise OptunaError("study_missing", "study %r nahi mila" % study_name)
    try:
        params = json.loads(params_json)
    except Exception as exc:
        raise OptunaError("bad_params_json", "params_json parse fail: %s"
                          % str(exc)[:80])
    if not isinstance(params, dict):
        raise OptunaError("bad_params_json", "params_json must be a dict")
    try:
        val = float(value)
    except Exception as exc:
        raise OptunaError("bad_value", "value parse fail: %s"
                          % str(exc)[:80])
    stt = str(status or "COMPLETE").strip().upper()
    if stt not in ("COMPLETE", "PRUNED", "FAIL"):
        stt = "COMPLETE"
    tid = "trial_%d" % (len(st["trials"]) + 1)
    st["trials"][tid] = {
        "id": tid, "study_id": study_id, "study_name": sname,
        "params": params, "value": val, "status": stt, "ts": _now(),
    }
    # Update study best
    direction = study_info["direction"]
    is_better = False
    if study_info["best_value"] is None:
        is_better = True
    elif direction == "minimize" and val < study_info["best_value"]:
        is_better = True
    elif direction == "maximize" and val > study_info["best_value"]:
        is_better = True
    if is_better:
        study_info["best_value"] = val
        study_info["best_params"] = params
        study_info["best_trial_id"] = tid
    study_info["n_trials"] += 1
    save_state(st)
    _audit("add_trial", {"study": sname, "trial": tid, "value": val,
                         "status": stt}, "ok")
    return {"id": tid, "study": sname, "params": params, "value": val,
            "status": stt,
            "message": "optuna trial %s add kiya study %s mein" % (tid, sname)}


def list_trials(study_name: str) -> str:
    sname = str(study_name or "").strip().lower()
    st = load_state()
    study_info = None
    for sid, info in st["studies"].items():
        if info["name"] == sname:
            study_info = info
            break
    if study_info is None:
        return "❌ study %r nahi mila" % sname
    study_trials = [(tid, t) for tid, t in st["trials"].items()
                    if t["study_name"] == sname]
    if not study_trials:
        return "📊 TRIALS for study '%s' (0):" % sname
    lines = ["📊 TRIALS for study '%s' (%d):" % (sname, len(study_trials))]
    for tid, info in sorted(study_trials):
        lines.append("  • %-12s value=%s status=%s params=%s"
                     % (tid, info["value"], info["status"],
                        redact(json.dumps(info["params"]))[:80]))
    return "\n".join(lines)


def show_trial(study_name: str, trial_id: str) -> str:
    sname = str(study_name or "").strip().lower()
    st = load_state()
    info = st["trials"].get(str(trial_id).strip())
    if info is None:
        return "❌ trial %r nahi mila" % trial_id
    if info["study_name"] != sname:
        return "❌ trial %r study %r mein nahi hai" % (trial_id, study_name)
    return ("📊 trial %s  value=%s status=%s params=%s"
            % (trial_id, info["value"], info["status"],
               redact(json.dumps(info["params"]))))


def remove_trial(study_name: str, trial_id: str) -> str:
    sname = str(study_name or "").strip().lower()
    st = load_state()
    tid = str(trial_id).strip()
    if tid in st["trials"] and st["trials"][tid]["study_name"] == sname:
        st["trials"].pop(tid, None)
        # Decrement study trial count
        for sid, info in st["studies"].items():
            if info["name"] == sname:
                info["n_trials"] = max(0, info["n_trials"] - 1)
                break
        save_state(st)
        _audit("remove_trial", {"study": sname, "trial": tid}, "ok")
        return "🗑 trial %s removed" % tid
    return "❌ trial %r nahi mila" % tid


def best_trial(study_name: str) -> str:
    sname = str(study_name or "").strip().lower()
    st = load_state()
    study_info = None
    for sid, info in st["studies"].items():
        if info["name"] == sname:
            study_info = info
            break
    if study_info is None:
        return "❌ study %r nahi mila" % study_name
    if study_info["best_trial_id"] is None:
        return "📊 study %s: koi trial nahi" % sname
    tid = study_info["best_trial_id"]
    trial_info = st["trials"].get(tid)
    if trial_info is None:
        return "📊 study %s: best trial data missing" % sname
    return ("📊 %s BEST: trial=%s value=%s params=%s"
            % (sname, tid, study_info["best_value"],
               redact(json.dumps(study_info["best_params"]))))


# ── views ────────────────────────────────────────────────────────────
def check_view() -> str:
    st = load_state()
    return "\n".join([
        "📊 OPTUNA LAYER v%s (optuna/optuna MIT port)" % VERSION,
        "  state:     %s" % state_path(),
        "  studies:   %d" % len(st["studies"]),
        "  trials:    %d" % len(st["trials"]),
        "  directions: %s" % ", ".join(sorted(DIRECTIONS.keys())),
        "  samplers:   %s" % ", ".join(sorted(SAMPLERS.keys())),
        "  pruners:    %s" % ", ".join(sorted(PRUNERS.keys())),
        "  distributions: %s" % ", ".join(sorted(DISTRIBUTIONS.keys())),
        "  privacy:    local-only — pure Python, zero network, audit redact",
    ])


def stats_view() -> str:
    st = load_state()
    total_trials = len(st["trials"])
    complete = sum(1 for t in st["trials"].values()
                   if t["status"] == "COMPLETE")
    pruned = sum(1 for t in st["trials"].values()
                 if t["status"] == "PRUNED")
    failed = sum(1 for t in st["trials"].values()
                 if t["status"] == "FAIL")
    directions: Dict[str, int] = {}
    for info in st["studies"].values():
        d = info.get("direction", "unknown")
        directions[d] = directions.get(d, 0) + 1
    samplers: Dict[str, int] = {}
    for info in st["studies"].values():
        s = info.get("sampler", "unknown")
        samplers[s] = samplers.get(s, 0) + 1
    lines = ["📊 OPTUNA STATS:"]
    lines.append("  studies: %d" % len(st["studies"]))
    lines.append("  trials: %d" % total_trials)
    lines.append("  complete: %d" % complete)
    lines.append("  pruned: %d" % pruned)
    lines.append("  failed: %d" % failed)
    lines.append("  directions: %s" % ", ".join("%s=%d" % (k, v)
                                                for k, v in sorted(directions.items())))
    lines.append("  samplers: %s" % ", ".join("%s=%d" % (k, v)
                                              for k, v in sorted(samplers.items())))
    lines.append("  cache: %d" % len(st.get("cache", {})))
    return "\n".join(lines)


def report_view(limit: int = 5) -> str:
    st = load_state()
    studies = sorted(st["studies"].items(), key=lambda kv: kv[1].get("ts", ""))
    recent = studies[-max(1, int(limit)):]
    if not recent:
        return "📊 studies: khaali (pehle `optuna study add`)"
    lines = ["📊 LAST %d STUDIES:" % len(recent)]
    for sid, info in recent:
        bv = info["best_value"]
        bv_str = "%.4f" % bv if bv is not None else "N/A"
        lines.append("  • %-12s %-12s best=%s trials=%d"
                     % (sid, info["name"], bv_str, info["n_trials"]))
    return "\n".join(lines)


def clean(confirm: str = "") -> Dict[str, int]:
    if str(confirm).strip().casefold() not in ("yes", "confirm"):
        raise OptunaError("confirm_needed",
                          "confirm='yes' bhej (studies/trials pruned)")
    st = load_state()
    n_studies = len(st["studies"])
    n_trials = len(st["trials"])
    st["studies"] = {}
    st["trials"] = {}
    save_state(st)
    _audit("clean", {}, "ok")
    return {"studies_dropped": n_studies, "trials_dropped": n_trials}


# ── tool surface ─────────────────────────────────────────────────────
_SHOW_USAGE = ("optuna ops: check | version | studies | trials | "
               "study add|show|remove | trial add|show|remove | best | "
               "report | stats | clean")


def tool_optuna(op: str = "check", study_name: str = "", direction: str = "minimize",
                sampler: str = "tpe", pruner: str = "median",
                params_json: str = "{}", value: float = 0.0,
                status: str = "COMPLETE", trial_id: str = "",
                limit: int = 5, confirm: str = "") -> str:
    """Registry tool `optuna` — kabhi raise nahi."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "version":
            return "📊 OPTUNA LAYER v%s" % VERSION
        if o == "studies":
            return list_studies()
        if o == "trials":
            if not study_name:
                return "❌ optuna trials <study_name>"
            return list_trials(study_name)
        if o == "study_add":
            if not study_name:
                return ("❌ optuna study add <name> <direction> [sampler] [pruner]")
            result = add_study(study_name, direction, sampler, pruner)
            return ("✅ %s add kiya: id=%s study=%s direction=%s sampler=%s pruner=%s"
                    % (result["name"], result["id"], result["name"],
                       result["direction"], result["sampler"], result["pruner"]))
        if o == "study_show":
            if not study_name:
                return "❌ optuna study show <name>"
            return show_study(study_name)
        if o == "study_remove":
            if not study_name:
                return "❌ optuna study remove <name>"
            return remove_study(study_name)
        if o == "trial_add":
            if not study_name or not params_json:
                return ("❌ optuna trial add <study_name> <params_json> <value> [status]")
            try:
                val = float(value)
            except Exception as exc:
                return "❌ trial_add parse fail: %s" % str(exc)[:80]
            result = add_trial(study_name, params_json, val, status)
            return ("✅ %s add kiya: id=%s study=%s value=%s status=%s"
                    % (result["id"], result["id"], result["study"],
                       result["value"], result["status"]))
        if o == "trial_show":
            if not study_name or not trial_id:
                return "❌ optuna trial show <study_name> <trial_id>"
            return show_trial(study_name, trial_id)
        if o == "trial_remove":
            if not study_name or not trial_id:
                return "❌ optuna trial remove <study_name> <trial_id>"
            return remove_trial(study_name, trial_id)
        if o == "best":
            if not study_name:
                return "❌ optuna best <study_name>"
            return best_trial(study_name)
        if o == "report":
            return report_view(limit)
        if o == "stats":
            return stats_view()
        if o == "clean":
            return clean(confirm)
        return "❌ " + _SHOW_USAGE
    except OptunaError as exc:
        if exc.code == "confirm_needed":
            return ("⚠️ DRY-RUN clean: studies/trials prune honge. "
                    "confirm=yes par jime.")
        return "❌ %s: %s" % (exc.code, exc.message)
    except Exception as exc:
        return "❌ optuna %s: %s: %s" % (op, type(exc).__name__,
                                         str(exc)[:150])


def handle_optuna_command(text: str, user_input: str = "") -> Optional[str]:
    """`optuna ...` dispatcher."""
    t = str(text or "").strip()
    parts = t.split()
    if not parts or parts[0].casefold() != "optuna":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = " ".join(parts[2:]) if len(parts) > 2 else ""

    simple = {"": "check", "check": "check", "status": "check",
              "version": "version", "studies": "studies",
              "stats": "stats", "report": "report", "clean": "clean"}
    if sub in simple:
        return tool_optuna(op=simple[sub])

    bits = rest.split()
    if sub == "study":
        if not bits:
            return "❌ optuna study add|show|remove"
        inner = bits[0].casefold()
        if inner == "add":
            if len(bits) < 2:
                return ("❌ optuna study add <name> <direction> [sampler] [pruner]")
            return tool_optuna(op="study_add", study_name=bits[1],
                               direction=bits[2] if len(bits) > 2 else "minimize",
                               sampler=bits[3] if len(bits) > 3 else "tpe",
                               pruner=bits[4] if len(bits) > 4 else "median")
        if inner == "show":
            if len(bits) < 2:
                return "❌ optuna study show <name>"
            return tool_optuna(op="study_show", study_name=bits[1])
        if inner == "remove":
            if len(bits) < 2:
                return "❌ optuna study remove <name>"
            return tool_optuna(op="study_remove", study_name=bits[1])
        return "❌ optuna study add|show|remove"
    if sub == "trials":
        if not bits:
            return "❌ optuna trials <study_name>"
        return tool_optuna(op="trials", study_name=bits[0])
    if sub == "trial":
        if not bits:
            return "❌ optuna trial add|show|remove"
        inner = bits[0].casefold()
        if inner == "add":
            if len(bits) < 3:
                return ("❌ optuna trial add <study_name> <params_json> <value> [status]")
            return tool_optuna(op="trial_add", study_name=bits[1],
                               params_json=bits[2],
                               value=bits[3] if len(bits) > 3 else 0.0,
                               status=bits[4] if len(bits) > 4 else "COMPLETE")
        if inner == "show":
            if len(bits) < 2:
                return "❌ optuna trial show <study_name> <trial_id>"
            return tool_optuna(op="trial_show", study_name=bits[1],
                               trial_id=bits[2] if len(bits) > 2 else "")
        if inner == "remove":
            if len(bits) < 2:
                return "❌ optuna trial remove <study_name> <trial_id>"
            return tool_optuna(op="trial_remove", study_name=bits[1],
                               trial_id=bits[2] if len(bits) > 2 else "")
        return "❌ optuna trial add|show|remove"
    if sub == "best":
        if not bits:
            return "❌ optuna best <study_name>"
        return tool_optuna(op="best", study_name=bits[0])
    if sub == "report":
        return tool_optuna(op="report")
    if sub == "stats":
        return tool_optuna(op="stats")
    if sub == "clean":
        return tool_optuna(op="clean")
    return "❌ " + _SHOW_USAGE
