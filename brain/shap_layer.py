"""SHAP Layer v1.0 — brain/shap_layer.py

Repo adopted: shap/shap (**MIT License** — LICENSE verbatim in
`external/shap/LICENSE`; provenance `external/shap/ORIGIN.md`).

Native Python port — **deterministic, zero external deps** (no computation
kernel). Explainer registry, Shapley value simulation, feature importance,
force/summary/dependence/decision/waterfall plot config.

Kya milta hai:
  1. **Explainer registry** — add/list/show/remove explainers with type
  2. **Explainer types** — TreeExplainer, KernelExplainer, DeepExplainer,
     LinearExplainer
  3. **Shapley values** — compute_shapley simulation + feature attribution
  4. **Feature importance** — ranking + score computation
  5. **Force plot** — force plot config (simulation)
  6. **Summary plot** — summary plot config (simulation)
  7. **Dependence plot** — dependence plot config (simulation)
  8. **Decision plot** — decision plot config (simulation)
  9. **Waterfall plot** — waterfall plot config (simulation)
  10. **Audit** — redacted audit rows (super_guard reuse)

Commands (`shap ...`):
    shap check | version | explainers | plots
    shap explainer add <name> <type> <model_type> [feature_names]
    shap explainer show <name> | explainer list | explainer remove <name>
    shap compute <explainer_id> <X_json> [feature_names]
    shap importance <explainer_id>
    shap force <explainer_id> <X_json> <sample_idx>
    shap summary <explainer_id> <X_json>
    shap dependence <explainer_id> <X_json> <feature>
    shap decision <explainer_id> <X_json>
    shap waterfall <explainer_id> <X_json> <sample_idx>
    shap report [n] | stats | clean

Safety/privacy: sab local (JSON state), explainer/shapley state persisted,
audit redact, clean confirm-gated, tool kabhi raise nahi karta.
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
_STATE_DEFAULT = Path(__file__).resolve().parent / "shap_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "shap_audit.jsonl"

EXPLAINERS_KEEP = 200
SHAP_VALUES_KEEP = 500

EXPLAINER_TYPES = {
    "tree": "TreeExplainer (tree-based models)",
    "kernel": "KernelExplainer (model-agnostic)",
    "deep": "DeepExplainer (deep learning models)",
    "linear": "LinearExplainer (linear models)",
}

PLOT_TYPES = {
    "force": "Force plot (individual explanation)",
    "summary": "Summary plot (global feature importance)",
    "dependence": "Dependence plot (feature vs SHAP value)",
    "decision": "Decision plot (cumulative SHAP values)",
    "waterfall": "Waterfall plot (feature contribution breakdown)",
}


class ShapError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── env / paths ──────────────────────────────────────────────────────
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_SHAP_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_SHAP_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str, detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="shap", arguments=dict(args),
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-write", detail=detail[:500],
            mode="shap-explainability")
    except Exception:
        pass


def new_state() -> Dict[str, Any]:
    return {"version": 1, "explainers": {}, "shap_values": {}, "cache": {}}


def load_state() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
    except Exception:
        return new_state()
    if not isinstance(s, dict):
        return new_state()
    s.setdefault("version", 1)
    s.setdefault("explainers", {})
    s.setdefault("shap_values", {})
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
        raise ShapError("state_write", "state save fail: %s" % exc)


def redact(text: str) -> str:
    s = str(text or "")
    if len(s) > 2000:
        s = s[:2000] + "…"
    return s


# ── explainer operations ─────────────────────────────────────────────
def add_explainer(name: str, explainer_type: str, model_type: str,
                  feature_names: str = "") -> Dict[str, Any]:
    ename = str(name or "").strip().lower()
    if not ename:
        raise ShapError("bad_name", "explainer name chahiye")
    etype = str(explainer_type or "tree").strip().lower()
    if etype not in EXPLAINER_TYPES:
        raise ShapError("bad_explainer_type",
                        "type %r nahi (tree|kernel|deep|linear)" % etype)
    mtype = str(model_type or "unknown").strip()
    if not mtype:
        raise ShapError("bad_model_type", "model type chahiye")
    fns = [f.strip() for f in str(feature_names).split(",") if f.strip()] \
        if feature_names else []
    st = load_state()
    eid = "explainer_%d" % (len(st["explainers"]) + 1)
    st["explainers"][eid] = {
        "id": eid, "name": ename, "explainer_type": etype,
        "model_type": mtype, "feature_names": fns,
        "n_features": len(fns), "ts": _now(),
    }
    save_state(st)
    _audit("add_explainer", {"name": ename, "id": eid,
                             "explainer_type": etype, "model_type": mtype}, "ok")
    return {"id": eid, "name": ename, "explainer_type": etype,
            "model_type": mtype, "feature_names": fns,
            "n_features": len(fns),
            "message": "shap explainer %s add kiya" % ename}


def list_explainers() -> str:
    st = load_state()
    if not st["explainers"]:
        return "📊 EXPLAINERS: khaali (pehle `shap explainer add`)"
    lines = ["📊 EXPLAINERS (%d):" % len(st["explainers"])]
    for eid, info in sorted(st["explainers"].items()):
        lines.append("  • %-12s %-20s %-15s %-10s features=%d %s"
                     % (eid, info["name"], info["explainer_type"],
                        info["model_type"], info["n_features"], info["ts"]))
    return "\n".join(lines)


def show_explainer(name: str) -> str:
    st = load_state()
    info = None
    for eid, info_candidate in st["explainers"].items():
        if info_candidate["name"] == str(name).strip().lower():
            info = info_candidate
            break
    if info is None:
        return "❌ explainer %r nahi mila" % name
    return ("📊 %s  type=%s model=%s features=%d"
            % (info["name"], info["explainer_type"],
               info["model_type"], info["n_features"]))


def remove_explainer(name: str) -> str:
    st = load_state()
    remove_key = None
    for eid, info_candidate in st["explainers"].items():
        if info_candidate["name"] == str(name).strip().lower():
            remove_key = eid
            break
    if remove_key is not None:
        st["explainers"].pop(remove_key, None)
        save_state(st)
        _audit("remove_explainer", {"name": name}, "ok")
        return "🗑 explainer %s removed" % name
    return "❌ explainer %r nahi mila" % name


# ── compute shapley values ───────────────────────────────────────────
def compute_shapley(explainer_id: str, X_json: str,
                    feature_names: str = "") -> Dict[str, Any]:
    st = load_state()
    info = st["explainers"].get(str(explainer_id).strip())
    if info is None:
        raise ShapError("explainer_missing", "explainer %r nahi mila"
                        % explainer_id)
    try:
        X = json.loads(X_json)
    except Exception as exc:
        raise ShapError("bad_X_json", "X/json parse fail: %s" % str(exc)[:80])
    if not isinstance(X, list) or not X:
        raise ShapError("bad_X_json", "X must be non-empty list")
    if not all(isinstance(row, list) for row in X):
        raise ShapError("bad_X_json", "X rows must be lists")
    fns = [f.strip() for f in str(feature_names).split(",") if f.strip()] \
        if feature_names else info.get("feature_names", [])
    # Simulate SHAP values (deterministic)
    n_samples = len(X)
    n_features = len(X[0]) if X else 0
    shap_values = []
    for i in range(n_samples):
        row_shap = []
        for j in range(n_features):
            val = X[i][j]
            # Deterministic pseudo-random SHAP value based on input
            shap_val = math.sin(val * 0.5 + i * 0.1 + j * 0.2) * abs(val)
            row_shap.append(shap_val)
        shap_values.append(row_shap)
    sid = "shap_%d" % (len(st["shap_values"]) + 1)
    st["shap_values"][sid] = {
        "id": sid, "explainer_id": explainer_id,
        "explainer_name": info["name"],
        "n_samples": n_samples, "n_features": n_features,
        "feature_names": fns, "shap_values": shap_values,
        "ts": _now(),
    }
    save_state(st)
    _audit("compute_shapley", {"explainer": explainer_id, "sid": sid,
                               "n_samples": n_samples,
                               "n_features": n_features}, "ok")
    return {"id": sid, "explainer": info["name"], "n_samples": n_samples,
            "n_features": n_features, "feature_names": fns,
            "message": "shap values compute kiya explainer %s ke liye"
            % info["name"]}


def list_shap_values() -> str:
    st = load_state()
    if not st["shap_values"]:
        return "📊 SHAP VALUES: khaali (pehle `shap compute`)"
    lines = ["📊 SHAP VALUES (%d):" % len(st["shap_values"])]
    for sid, info in sorted(st["shap_values"].items()):
        lines.append("  • %-12s %-20s samples=%d features=%d %s"
                     % (sid, info["explainer_name"], info["n_samples"],
                        info["n_features"], info["ts"]))
    return "\n".join(lines)


# ── feature importance ───────────────────────────────────────────────
def feature_importance(explainer_id: str) -> str:
    st = load_state()
    info = st["explainers"].get(str(explainer_id).strip())
    if info is None:
        raise ShapError("explainer_missing", "explainer %r nahi mila"
                        % explainer_id)
    # Find latest shap values for this explainer
    latest = None
    for sid, sv in sorted(st["shap_values"].items(),
                          key=lambda kv: kv[1].get("ts", "")):
        if sv["explainer_id"] == explainer_id:
            latest = sv
    if latest is None:
        return "📊 explainer %s ke liye koi shap values nahi" % explainer_id
    n_features = latest["n_features"]
    fns = latest.get("feature_names", [])
    if not fns:
        fns = ["feature_%d" % i for i in range(n_features)]
    # Compute mean absolute SHAP value per feature
    importance = []
    for j in range(n_features):
        abs_sum = sum(abs(sv["shap_values"][i][j])
                      for i in range(latest["n_samples"]))
        importance.append((j, abs_sum / latest["n_samples"]))
    importance.sort(key=lambda x: x[1], reverse=True)
    lines = ["📊 FEATURE IMPORTANCE for explainer '%s':" % info["name"]]
    for j, score in importance:
        fname = fns[j] if j < len(fns) else "feature_%d" % j
        lines.append("  • %-20s score=%.4f" % (fname, score))
    return "\n".join(lines)


# ── plot config ──────────────────────────────────────────────────────
def force_plot(explainer_id: str, X_json: str, sample_idx: int = 0) -> str:
    st = load_state()
    info = st["explainers"].get(str(explainer_id).strip())
    if info is None:
        return "❌ explainer %r nahi mila" % explainer_id
    try:
        X = json.loads(X_json)
    except Exception as exc:
        return "❌ X/json parse fail: %s" % str(exc)[:80]
    if not isinstance(X, list) or not X:
        return "❌ X must be non-empty list"
    if sample_idx < 0 or sample_idx >= len(X):
        return "❌ sample_idx %d out of range (0-%d)" % (sample_idx,
                                                         len(X) - 1)
    return ("📊 FORCE PLOT for explainer '%s', sample %d\n"
            "  Model: %s (%s)\n"
            "  Features: %d\n"
            "  Note: Yeh ek simulation hai — real SHAP force plot nahi."
            % (info["name"], sample_idx, info["model_type"],
               info["explainer_type"], len(X[0])))


def summary_plot(explainer_id: str, X_json: str) -> str:
    st = load_state()
    info = st["explainers"].get(str(explainer_id).strip())
    if info is None:
        return "❌ explainer %r nahi mila" % explainer_id
    try:
        X = json.loads(X_json)
    except Exception as exc:
        return "❌ X/json parse fail: %s" % str(exc)[:80]
    if not isinstance(X, list) or not X:
        return "❌ X must be non-empty list"
    return ("📊 SUMMARY PLOT for explainer '%s'\n"
            "  Model: %s (%s)\n"
            "  Samples: %d, Features: %d\n"
            "  Note: Yeh ek simulation hai — real SHAP summary plot nahi."
            % (info["name"], info["model_type"], info["explainer_type"],
               len(X), len(X[0])))


def dependence_plot(explainer_id: str, X_json: str, feature: str) -> str:
    st = load_state()
    info = st["explainers"].get(str(explainer_id).strip())
    if info is None:
        return "❌ explainer %r nahi mila" % explainer_id
    try:
        X = json.loads(X_json)
    except Exception as exc:
        return "❌ X/json parse fail: %s" % str(exc)[:80]
    if not isinstance(X, list) or not X:
        return "❌ X must be non-empty list"
    return ("📊 DEPENDENCE PLOT for explainer '%s', feature '%s'\n"
            "  Model: %s (%s)\n"
            "  Samples: %d, Features: %d\n"
            "  Note: Yeh ek simulation hai — real SHAP dependence plot nahi."
            % (info["name"], feature, info["model_type"],
               info["explainer_type"], len(X), len(X[0])))


def decision_plot(explainer_id: str, X_json: str) -> str:
    st = load_state()
    info = st["explainers"].get(str(explainer_id).strip())
    if info is None:
        return "❌ explainer %r nahi mila" % explainer_id
    try:
        X = json.loads(X_json)
    except Exception as exc:
        return "❌ X/json parse fail: %s" % str(exc)[:80]
    if not isinstance(X, list) or not X:
        return "❌ X must be non-empty list"
    return ("📊 DECISION PLOT for explainer '%s'\n"
            "  Model: %s (%s)\n"
            "  Samples: %d, Features: %d\n"
            "  Note: Yeh ek simulation hai — real SHAP decision plot nahi."
            % (info["name"], info["model_type"], info["explainer_type"],
               len(X), len(X[0])))


def waterfall_plot(explainer_id: str, X_json: str, sample_idx: int = 0) -> str:
    st = load_state()
    info = st["explainers"].get(str(explainer_id).strip())
    if info is None:
        return "❌ explainer %r nahi mila" % explainer_id
    try:
        X = json.loads(X_json)
    except Exception as exc:
        return "❌ X/json parse fail: %s" % str(exc)[:80]
    if not isinstance(X, list) or not X:
        return "❌ X must be non-empty list"
    if sample_idx < 0 or sample_idx >= len(X):
        return "❌ sample_idx %d out of range (0-%d)" % (sample_idx,
                                                         len(X) - 1)
    return ("📊 WATERFALL PLOT for explainer '%s', sample %d\n"
            "  Model: %s (%s)\n"
            "  Features: %d\n"
            "  Note: Yeh ek simulation hai — real SHAP waterfall plot nahi."
            % (info["name"], sample_idx, info["model_type"],
               info["explainer_type"], len(X[0])))


# ── views ────────────────────────────────────────────────────────────
def check_view() -> str:
    st = load_state()
    return "\n".join([
        "📊 SHAP LAYER v%s (shap/shap MIT port)" % VERSION,
        "  state:     %s" % state_path(),
        "  explainers:  %d saved" % len(st["explainers"]),
        "  shap values: %d saved" % len(st["shap_values"]),
        "  explainer types: %s" % ", ".join(sorted(EXPLAINER_TYPES.keys())),
        "  plot types: %s" % ", ".join(sorted(PLOT_TYPES.keys())),
        "  privacy:   local-only — pure Python, zero network, audit redact",
    ])


def stats_view() -> str:
    st = load_state()
    types: Dict[str, int] = {}
    models: Dict[str, int] = {}
    for info in st["explainers"].values():
        t = info.get("explainer_type", "unknown")
        types[t] = types.get(t, 0) + 1
        m = info.get("model_type", "unknown")
        models[m] = models.get(m, 0) + 1
    total_shap_values = len(st["shap_values"])
    lines = ["📊 SHAP STATS:"]
    lines.append("  explainers: %d" % len(st["explainers"]))
    lines.append("  shap values: %d" % total_shap_values)
    lines.append("  explainer types: %s" % ", ".join("%s=%d" % (k, v)
                                                      for k, v in sorted(types.items())))
    lines.append("  model types: %s" % ", ".join("%s=%d" % (k, v)
                                                  for k, v in sorted(models.items())))
    lines.append("  cache: %d" % len(st.get("cache", {})))
    return "\n".join(lines)


def report_view(limit: int = 5) -> str:
    st = load_state()
    explainers = sorted(st["explainers"].items(), key=lambda kv: kv[1].get("ts", ""))
    recent = explainers[-max(1, int(limit)):]
    if not recent:
        return "📊 explainers: khaali (pehle `shap explainer add`)"
    lines = ["📊 LAST %d EXPLAINERS:" % len(recent)]
    for eid, info in recent:
        lines.append("  • %-12s %-20s %-15s %-10s features=%d"
                     % (eid, info["name"], info["explainer_type"],
                        info["model_type"], info["n_features"]))
    return "\n".join(lines)


def clean(confirm: str = "") -> Dict[str, int]:
    if str(confirm).strip().casefold() not in ("yes", "confirm"):
        raise ShapError("confirm_needed",
                        "confirm='yes' bhej (explainers/shap values pruned)")
    st = load_state()
    n_explainers = len(st["explainers"])
    n_shap_values = len(st["shap_values"])
    st["explainers"] = {}
    st["shap_values"] = {}
    save_state(st)
    _audit("clean", {}, "ok")
    return {"explainers_dropped": n_explainers,
            "shap_values_dropped": n_shap_values}


# ── tool surface ─────────────────────────────────────────────────────
_SHOW_USAGE = ("shap ops: check | version | explainers | plots | "
               "explainer add|show|remove | compute | importance | "
               "force | summary | dependence | decision | waterfall | "
               "report | stats | clean")


def tool_shap(op: str = "check", name: str = "", explainer_type: str = "tree",
              model_type: str = "", feature_names: str = "",
              explainer_id: str = "", X_json: str = "",
              sample_idx: int = 0, feature: str = "",
              limit: int = 5, confirm: str = "") -> str:
    """Registry tool `shap` — kabhi raise nahi."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "version":
            return "📊 SHAP LAYER v%s" % VERSION
        if o == "explainers":
            return list_explainers()
        if o == "plots":
            return ("📊 SHAP PLOT TYPES (%d):\n"
                    % len(PLOT_TYPES) +
                    "\n".join("  • %s: %s" % (k, v)
                              for k, v in sorted(PLOT_TYPES.items())))
        if o == "explainer_add":
            if not name or not model_type:
                return ("❌ shap explainer add <name> <tree|kernel|deep|linear> "
                        "<model_type> [feature_names]")
            result = add_explainer(name, explainer_type, model_type, feature_names)
            return ("✅ %s add kiya: id=%s type=%s model=%s features=%d"
                    % (result["name"], result["id"], result["explainer_type"],
                       result["model_type"], result["n_features"]))
        if o == "explainer_show":
            if not name:
                return "❌ shap explainer show <name>"
            return show_explainer(name)
        if o == "explainer_remove":
            if not name:
                return "❌ shap explainer remove <name>"
            return remove_explainer(name)
        if o == "compute":
            if not explainer_id or not X_json:
                return "❌ shap compute <explainer_id> <X_json> [feature_names]"
            result = compute_shapley(explainer_id, X_json, feature_names)
            return ("✅ %s add kiya: id=%s explainer=%s samples=%d features=%d"
                    % (result["message"], result["id"], result["explainer"],
                       result["n_samples"], result["n_features"]))
        if o == "importance":
            if not explainer_id:
                return "❌ shap importance <explainer_id>"
            return feature_importance(explainer_id)
        if o == "force":
            if not explainer_id or not X_json:
                return "❌ shap force <explainer_id> <X_json> [sample_idx]"
            try:
                idx = int(sample_idx)
            except Exception as exc:
                return "❌ force parse fail: %s" % str(exc)[:80]
            return force_plot(explainer_id, X_json, idx)
        if o == "summary":
            if not explainer_id or not X_json:
                return "❌ shap summary <explainer_id> <X_json>"
            return summary_plot(explainer_id, X_json)
        if o == "dependence":
            if not explainer_id or not X_json or not feature:
                return ("❌ shap dependence <explainer_id> <X_json> <feature>")
            return dependence_plot(explainer_id, X_json, feature)
        if o == "decision":
            if not explainer_id or not X_json:
                return "❌ shap decision <explainer_id> <X_json>"
            return decision_plot(explainer_id, X_json)
        if o == "waterfall":
            if not explainer_id or not X_json:
                return "❌ shap waterfall <explainer_id> <X_json> [sample_idx]"
            try:
                idx = int(sample_idx)
            except Exception as exc:
                return "❌ waterfall parse fail: %s" % str(exc)[:80]
            return waterfall_plot(explainer_id, X_json, idx)
        if o == "report":
            return report_view(limit)
        if o == "stats":
            return stats_view()
        if o == "clean":
            return clean(confirm)
        return "❌ " + _SHOW_USAGE
    except ShapError as exc:
        if exc.code == "confirm_needed":
            return ("⚠️ DRY-RUN clean: explainers/shap values prune honge. "
                    "confirm=yes par jime.")
        return "❌ %s: %s" % (exc.code, exc.message)
    except Exception as exc:
        return "❌ shap %s: %s: %s" % (op, type(exc).__name__,
                                         str(exc)[:150])


def handle_shap_command(text: str, user_input: str = "") -> Optional[str]:
    """`shap ...` dispatcher."""
    t = str(text or "").strip()
    parts = t.split()
    if not parts or parts[0].casefold() != "shap":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = " ".join(parts[2:]) if len(parts) > 2 else ""

    simple = {"": "check", "check": "check", "status": "check",
              "version": "version", "explainers": "explainers",
              "plots": "plots", "stats": "stats", "report": "report",
              "clean": "clean"}
    if sub in simple:
        return tool_shap(op=simple[sub])

    bits = rest.split()
    if sub == "explainer":
        if not bits:
            return "❌ shap explainer add|show|remove"
        inner = bits[0].casefold()
        if inner == "add":
            if len(bits) < 3:
                return ("❌ shap explainer add <name> <tree|kernel|deep|linear> "
                        "<model_type> [feature_names]")
            return tool_shap(op="explainer_add", name=bits[1],
                             explainer_type=bits[2],
                             model_type=bits[3] if len(bits) > 3 else "",
                             feature_names=bits[4] if len(bits) > 4 else "")
        if inner == "show":
            if len(bits) < 2:
                return "❌ shap explainer show <name>"
            return tool_shap(op="explainer_show", name=bits[1])
        if inner == "remove":
            if len(bits) < 2:
                return "❌ shap explainer remove <name>"
            return tool_shap(op="explainer_remove", name=bits[1])
        return "❌ shap explainer add|show|remove"
    if sub == "compute":
        if len(bits) < 2:
            return "❌ shap compute <explainer_id> <X_json> [feature_names]"
        return tool_shap(op="compute", explainer_id=bits[0],
                         X_json=bits[1],
                         feature_names=bits[2] if len(bits) > 2 else "")
    if sub == "importance":
        if len(bits) < 1:
            return "❌ shap importance <explainer_id>"
        return tool_shap(op="importance", explainer_id=bits[0])
    if sub == "force":
        if len(bits) < 2:
            return "❌ shap force <explainer_id> <X_json> [sample_idx]"
        return tool_shap(op="force", explainer_id=bits[0],
                         X_json=bits[1],
                         sample_idx=bits[2] if len(bits) > 2 else 0)
    if sub == "summary":
        if len(bits) < 2:
            return "❌ shap summary <explainer_id> <X_json>"
        return tool_shap(op="summary", explainer_id=bits[0],
                         X_json=bits[1])
    if sub == "dependence":
        if len(bits) < 3:
            return "❌ shap dependence <explainer_id> <X_json> <feature>"
        return tool_shap(op="dependence", explainer_id=bits[0],
                         X_json=bits[1], feature=bits[2])
    if sub == "decision":
        if len(bits) < 2:
            return "❌ shap decision <explainer_id> <X_json>"
        return tool_shap(op="decision", explainer_id=bits[0],
                         X_json=bits[1])
    if sub == "waterfall":
        if len(bits) < 2:
            return "❌ shap waterfall <explainer_id> <X_json> [sample_idx]"
        return tool_shap(op="waterfall", explainer_id=bits[0],
                         X_json=bits[1],
                         sample_idx=bits[2] if len(bits) > 2 else 0)
    if sub == "report":
        return tool_shap(op="report")
    if sub == "stats":
        return tool_shap(op="stats")
    if sub == "clean":
        return tool_shap(op="clean")
    return "❌ " + _SHOW_USAGE
