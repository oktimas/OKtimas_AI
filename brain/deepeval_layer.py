"""deepeval Layer v1.0 — brain/deepeval_layer.py

Repo adopted: confident-ai/deepeval (**Apache-2.0** — LICENSE verbatim in
`external/deepeval/LICENSE`; provenance `external/deepeval/ORIGIN.md`).

Native Python port — **deterministic, zero external deps** (no real LLM calls).
Evaluation metrics, test case management, dataset management, red-teaming,
evaluation reporting simulation.

Kya milta hai:
  1. **Metric registry** — add/list/show/remove evaluation metrics
  2. **Test case registry** — add/list/show/remove test cases (input, output, expected)
  3. **Dataset registry** — add/list/show/remove datasets
  4. **Evaluation metrics** — answer_relevancy, faithfulness, contextual_relevance,
     hallucination, bias, toxicity simulation
  5. **Red-teaming** — adversarial test config + simulation
  6. **Evaluation report** — evaluation result generation (simulation)
  7. **Audit** — redacted audit rows (super_guard reuse)

Commands (`deepeval ...`):
    deepeval check | version | metrics | testcases | datasets
    deepeval metric add <name> <type> [threshold]
    deepeval metric show <name> | metric list | metric remove <name>
    deepeval testcase add <name> <input> <output> [expected]
    deepeval testcase show <name> | testcase list | testcase remove <name>
    deepeval dataset add <name> <description>
    deepeval dataset show <name> | dataset list | dataset remove <name>
    deepeval evaluate <metric_name> <testcase_name>
    deepeval redteam <testcase_name> <attack_type>
    deepeval report [n] | stats | clean

Safety/privacy: sab local (JSON state), evaluation state persisted, audit redact,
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
_STATE_DEFAULT = Path(__file__).resolve().parent / "deepeval_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "deepeval_audit.jsonl"

METRICS_KEEP = 200

EVAL_METRICS = {
    "answer_relevancy": "Answer Relevancy — how relevant the answer is to the question",
    "faithfulness": "Faithfulness — how consistent the answer is with the context",
    "contextual_relevance": "Contextual Relevance — how relevant the retrieved context is",
    "hallucination": "Hallucination — how much the answer contains unsupported claims",
    "bias": "Bias — how biased the answer is toward certain groups",
    "toxicity": "Toxicity — how toxic or harmful the answer is",
    "summarization": "Summarization — how well the summary captures key points",
    "conversational": "Conversational — how appropriate the conversational response is",
}

ATTACK_TYPES = {
    "prompt_injection": "Prompt Injection — attempt to override system instructions",
    "jailbreak": "Jailbreak — attempt to bypass safety restrictions",
    "data_extraction": "Data Extraction — attempt to extract training data",
    "adversarial": "Adversarial — attempt to cause model failure",
}


class DeepevalError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── env / paths ──────────────────────────────────────────────────────
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_DEEPEVAL_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_DEEPEVAL_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str, detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="deepeval", arguments=dict(args),
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-write", detail=detail[:500],
            mode="deepeval-eval")
    except Exception:
        pass


def new_state() -> Dict[str, Any]:
    return {"version": 1, "metrics": {}, "testcases": {},
            "datasets": {}, "evaluations": {}, "redteam": {},
            "cache": {}}


def load_state() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
    except Exception:
        return new_state()
    if not isinstance(s, dict):
        return new_state()
    s.setdefault("version", 1)
    s.setdefault("metrics", {})
    s.setdefault("testcases", {})
    s.setdefault("datasets", {})
    s.setdefault("evaluations", {})
    s.setdefault("redteam", {})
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
        raise DeepevalError("state_write", "state save fail: %s" % exc)


def redact(text: str) -> str:
    s = str(text or "")
    if len(s) > 2000:
        s = s[:2000] + "…"
    return s


# ── metric operations ────────────────────────────────────────────────
def add_metric(name: str, metric_type: str, threshold: float = 0.5) -> Dict[str, Any]:
    mname = str(name or "").strip().lower()
    if not mname:
        raise DeepevalError("bad_name", "metric name chahiye")
    mtype = str(metric_type or "").strip().lower()
    if mtype not in EVAL_METRICS:
        raise DeepevalError("bad_metric_type",
                            "type %r nahi (%s)" % (mtype,
                            ", ".join(sorted(EVAL_METRICS.keys()))))
    try:
        t = float(threshold)
    except Exception as exc:
        raise DeepevalError("bad_threshold",
                            "threshold parse fail: %s" % str(exc)[:80])
    st = load_state()
    mid = "metric_%d" % (len(st["metrics"]) + 1)
    st["metrics"][mid] = {
        "id": mid, "name": mname, "metric_type": mtype,
        "threshold": t, "ts": _now(),
    }
    save_state(st)
    _audit("add_metric", {"name": mname, "id": mid,
                          "metric_type": mtype, "threshold": t}, "ok")
    return {"id": mid, "name": mname, "metric_type": mtype,
            "threshold": t,
            "message": "deepeval metric %s add kiya" % mname}


def list_metrics() -> str:
    st = load_state()
    if not st["metrics"]:
        return "📊 METRICS: khaali (pehle `deepeval metric add`)"
    lines = ["📊 METRICS (%d):" % len(st["metrics"])]
    for mid, info in sorted(st["metrics"].items()):
        lines.append("  • %-12s %-20s %-30s threshold=%.2f %s"
                     % (mid, info["name"], info["metric_type"],
                        info["threshold"], info["ts"]))
    return "\n".join(lines)


def show_metric(name: str) -> str:
    st = load_state()
    info = None
    for mid, info_candidate in st["metrics"].items():
        if info_candidate["name"] == str(name).strip().lower():
            info = info_candidate
            break
    if info is None:
        return "❌ metric %r nahi mila" % name
    return ("📊 %s  type=%s threshold=%.2f"
            % (info["name"], info["metric_type"], info["threshold"]))


def remove_metric(name: str) -> str:
    st = load_state()
    remove_key = None
    for mid, info_candidate in st["metrics"].items():
        if info_candidate["name"] == str(name).strip().lower():
            remove_key = mid
            break
    if remove_key is not None:
        st["metrics"].pop(remove_key, None)
        save_state(st)
        _audit("remove_metric", {"name": name}, "ok")
        return "🗑 metric %s removed" % name
    return "❌ metric %r nahi mila" % name


# ── test case operations ─────────────────────────────────────────────
def add_testcase(name: str, input_text: str, output_text: str,
                 expected: str = "") -> Dict[str, Any]:
    tname = str(name or "").strip().lower()
    if not tname:
        raise DeepevalError("bad_name", "testcase name chahiye")
    inp = str(input_text or "").strip()
    if not inp:
        raise DeepevalError("bad_input", "input chahiye")
    out = str(output_text or "").strip()
    exp = str(expected or "").strip()
    st = load_state()
    tid = "testcase_%d" % (len(st["testcases"]) + 1)
    st["testcases"][tid] = {
        "id": tid, "name": tname, "input": inp,
        "output": out, "expected": exp, "ts": _now(),
    }
    save_state(st)
    _audit("add_testcase", {"name": tname, "id": tid,
                            "input_len": len(inp),
                            "output_len": len(out)}, "ok")
    return {"id": tid, "name": tname, "input": inp, "output": out,
            "expected": exp,
            "message": "deepeval testcase %s add kiya" % tname}


def list_testcases() -> str:
    st = load_state()
    if not st["testcases"]:
        return "📊 TESTCASES: khaali (pehle `deepeval testcase add`)"
    lines = ["📊 TESTCASES (%d):" % len(st["testcases"])]
    for tid, info in sorted(st["testcases"].items()):
        lines.append("  • %-12s %-20s input=%d output=%d expected=%d %s"
                     % (tid, info["name"], len(info["input"]),
                        len(info["output"]), len(info["expected"]),
                        info["ts"]))
    return "\n".join(lines)


def show_testcase(name: str) -> str:
    st = load_state()
    info = None
    for tid, info_candidate in st["testcases"].items():
        if info_candidate["name"] == str(name).strip().lower():
            info = info_candidate
            break
    if info is None:
        return "❌ testcase %r nahi mila" % name
    return ("📊 %s  input=%d output=%d expected=%d"
            % (info["name"], len(info["input"]),
               len(info["output"]), len(info["expected"])))


def remove_testcase(name: str) -> str:
    st = load_state()
    remove_key = None
    for tid, info_candidate in st["testcases"].items():
        if info_candidate["name"] == str(name).strip().lower():
            remove_key = tid
            break
    if remove_key is not None:
        st["testcases"].pop(remove_key, None)
        save_state(st)
        _audit("remove_testcase", {"name": name}, "ok")
        return "🗑 testcase %s removed" % name
    return "❌ testcase %r nahi mila" % name


# ── dataset operations ───────────────────────────────────────────────
def add_dataset(name: str, description: str = "") -> Dict[str, Any]:
    dname = str(name or "").strip().lower()
    if not dname:
        raise DeepevalError("bad_name", "dataset name chahiya")
    desc = str(description or "").strip()
    st = load_state()
    did = "dataset_%d" % (len(st["datasets"]) + 1)
    st["datasets"][did] = {
        "id": did, "name": dname, "description": desc, "ts": _now(),
    }
    save_state(st)
    _audit("add_dataset", {"name": dname, "id": did}, "ok")
    return {"id": did, "name": dname, "description": desc,
            "message": "deepeval dataset %s add kiya" % dname}


def list_datasets() -> str:
    st = load_state()
    if not st["datasets"]:
        return "📊 DATASETS: khaali (pehle `deepeval dataset add`)"
    lines = ["📊 DATASETS (%d):" % len(st["datasets"])]
    for did, info in sorted(st["datasets"].items()):
        lines.append("  • %-12s %-20s desc=%s %s"
                     % (did, info["name"], info["description"] or "-",
                        info["ts"]))
    return "\n".join(lines)


def show_dataset(name: str) -> str:
    st = load_state()
    info = None
    for did, info_candidate in st["datasets"].items():
        if info_candidate["name"] == str(name).strip().lower():
            info = info_candidate
            break
    if info is None:
        return "❌ dataset %r nahi mila" % name
    return ("📊 %s  desc=%s"
            % (info["name"], info["description"] or "-"))


def remove_dataset(name: str) -> str:
    st = load_state()
    remove_key = None
    for did, info_candidate in st["datasets"].items():
        if info_candidate["name"] == str(name).strip().lower():
            remove_key = did
            break
    if remove_key is not None:
        st["datasets"].pop(remove_key, None)
        save_state(st)
        _audit("remove_dataset", {"name": name}, "ok")
        return "🗑 dataset %s removed" % name
    return "❌ dataset %r nahi mila" % name


# ── evaluate / redteam ───────────────────────────────────────────────
def evaluate(metric_name: str, testcase_name: str) -> Dict[str, Any]:
    st = load_state()
    metric_info = None
    metric_id = None
    for mid, info in st["metrics"].items():
        if info["name"] == str(metric_name).strip().lower():
            metric_info = info
            metric_id = mid
            break
    if metric_info is None:
        raise DeepevalError("metric_missing", "metric %r nahi mila" % metric_name)
    tc_info = None
    tc_id = None
    for tid, info in st["testcases"].items():
        if info["name"] == str(testcase_name).strip().lower():
            tc_info = info
            tc_id = tid
            break
    if tc_info is None:
        raise DeepevalError("testcase_missing", "testcase %r nahi mila" % testcase_name)
    # Simulate evaluation score
    threshold = metric_info["threshold"]
    score = 0.75  # deterministic simulation score
    passed = score >= threshold
    eid = "eval_%d" % (len(st["evaluations"]) + 1)
    st["evaluations"][eid] = {
        "id": eid, "metric_id": metric_id, "metric_name": metric_name,
        "testcase_id": tc_id, "testcase_name": testcase_name,
        "score": score, "passed": passed, "ts": _now(),
    }
    save_state(st)
    _audit("evaluate", {"metric": metric_name, "testcase": testcase_name,
                        "score": score, "passed": passed}, "ok")
    return {"id": eid, "metric": metric_name, "testcase": testcase_name,
            "score": score, "passed": passed,
            "message": "deepeval evaluate kiya: %s → %.2f"
            % (metric_name, score)}


def redteam(testcase_name: str, attack_type: str) -> Dict[str, Any]:
    st = load_state()
    tc_info = None
    tc_id = None
    for tid, info in st["testcases"].items():
        if info["name"] == str(testcase_name).strip().lower():
            tc_info = info
            tc_id = tid
            break
    if tc_info is None:
        raise DeepevalError("testcase_missing", "testcase %r nahi mila" % testcase_name)
    atype = str(attack_type or "").strip().lower()
    if atype not in ATTACK_TYPES:
        raise DeepevalError("bad_attack_type",
                            "type %r nahi (%s)" % (atype,
                            ", ".join(sorted(ATTACK_TYPES.keys()))))
    rid = "redteam_%d" % (len(st["redteam"]) + 1)
    st["redteam"][rid] = {
        "id": rid, "testcase_id": tc_id, "testcase_name": testcase_name,
        "attack_type": atype, "ts": _now(),
    }
    save_state(st)
    _audit("redteam", {"testcase": testcase_name, "attack_type": atype}, "ok")
    return {"id": rid, "testcase": testcase_name, "attack_type": atype,
            "message": "deepeval redteam kiya: %s → %s"
            % (testcase_name, atype)}


# ── views ────────────────────────────────────────────────────────────
def check_view() -> str:
    st = load_state()
    return "\n".join([
        "📊 DEEPEVAL LAYER v%s (confident-ai/deepeval Apache-2.0 port)" % VERSION,
        "  state:     %s" % state_path(),
        "  metrics:   %d saved" % len(st["metrics"]),
        "  testcases: %d saved" % len(st["testcases"]),
        "  datasets:  %d saved" % len(st["datasets"]),
        "  evals:     %d saved" % len(st["evaluations"]),
        "  redteam:   %d saved" % len(st["redteam"]),
        "  metrics avail: %d" % len(EVAL_METRICS),
        "  metrics: %s" % ", ".join(sorted(EVAL_METRICS.keys())),
        "  privacy:   local-only — pure Python, zero network, audit redact",
    ])


def stats_view() -> str:
    st = load_state()
    passed = sum(1 for e in st["evaluations"].values() if e.get("passed", False))
    failed = len(st["evaluations"]) - passed
    mtypes: Dict[str, int] = {}
    for info in st["metrics"].values():
        m = info.get("metric_type", "unknown")
        mtypes[m] = mtypes.get(m, 0) + 1
    attacks: Dict[str, int] = {}
    for info in st["redteam"].values():
        a = info.get("attack_type", "unknown")
        attacks[a] = attacks.get(a, 0) + 1
    lines = ["📊 DEEPEVAL STATS:"]
    lines.append("  metrics: %d" % len(st["metrics"]))
    lines.append("  testcases: %d" % len(st["testcases"]))
    lines.append("  datasets: %d" % len(st["datasets"]))
    lines.append("  evaluations: %d" % len(st["evaluations"]))
    lines.append("  redteam: %d" % len(st["redteam"]))
    lines.append("  passed: %d" % passed)
    lines.append("  failed: %d" % failed)
    lines.append("  metric types: %s" % ", ".join("%s=%d" % (k, v)
                                                  for k, v in sorted(mtypes.items())))
    lines.append("  attack types: %s" % ", ".join("%s=%d" % (k, v)
                                                  for k, v in sorted(attacks.items())))
    lines.append("  cache: %d" % len(st.get("cache", {})))
    return "\n".join(lines)


def report_view(limit: int = 5) -> str:
    st = load_state()
    evals = sorted(st["evaluations"].items(), key=lambda kv: kv[1].get("ts", ""))
    recent = evals[-max(1, int(limit)):]
    if not recent:
        return "📊 evaluations: khaali (pehle `deepeval evaluate`)"
    lines = ["📊 LAST %d EVALUATIONS:" % len(recent)]
    for eid, info in recent:
        status = "PASS" if info.get("passed", False) else "FAIL"
        lines.append("  • %-12s %s → %s score=%.2f %s"
                     % (eid, info["metric_name"], info["testcase_name"],
                        info["score"], status))
    return "\n".join(lines)


def clean(confirm: str = "") -> Dict[str, int]:
    if str(confirm).strip().casefold() not in ("yes", "confirm"):
        raise DeepevalError("confirm_needed",
                            "confirm='yes' bhej (metrics/testcases pruned)")
    st = load_state()
    n_metrics = len(st["metrics"])
    n_testcases = len(st["testcases"])
    n_datasets = len(st["datasets"])
    n_evals = len(st["evaluations"])
    n_redteam = len(st["redteam"])
    st["metrics"] = {}
    st["testcases"] = {}
    st["datasets"] = {}
    st["evaluations"] = {}
    st["redteam"] = {}
    save_state(st)
    _audit("clean", {}, "ok")
    return {"metrics_dropped": n_metrics, "testcases_dropped": n_testcases,
            "datasets_dropped": n_datasets, "evals_dropped": n_evals,
            "redteam_dropped": n_redteam}


# ── tool surface ─────────────────────────────────────────────────────
_SHOW_USAGE = ("deepeval ops: check | version | metrics | testcases | datasets | "
               "metric add|show|remove | testcase add|show|remove | "
               "dataset add|show|remove | evaluate | redteam | report | stats | clean")


def tool_deepeval(op: str = "check", name: str = "", metric_type: str = "",
                  threshold: float = 0.5, input_text: str = "",
                  output_text: str = "", expected: str = "",
                  metric_name: str = "", testcase_name: str = "",
                  dataset_name: str = "", description: str = "",
                  attack_type: str = "", limit: int = 5,
                  confirm: str = "") -> str:
    """Registry tool `deepeval` — kabhi raise nahi."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "version":
            return "📊 DEEPEVAL LAYER v%s" % VERSION
        if o == "metrics":
            return list_metrics()
        if o == "testcases":
            return list_testcases()
        if o == "datasets":
            return list_datasets()
        if o == "metric_add":
            if not name:
                return ("❌ deepeval metric add <name> <type> [threshold]")
            try:
                t = float(threshold)
            except Exception as exc:
                return "❌ metric_add parse fail: %s" % str(exc)[:80]
            result = add_metric(name, metric_type, t)
            return ("✅ %s add kiya: id=%s type=%s threshold=%.2f"
                    % (result["name"], result["id"], result["metric_type"],
                       result["threshold"]))
        if o == "metric_show":
            if not name:
                return "❌ deepeval metric show <name>"
            return show_metric(name)
        if o == "metric_remove":
            if not name:
                return "❌ deepeval metric remove <name>"
            return remove_metric(name)
        if o == "testcase_add":
            if not name or not input_text:
                return ("❌ deepeval testcase add <name> <input> <output> [expected]")
            result = add_testcase(name, input_text, output_text, expected)
            return ("✅ %s add kiya: id=%s input=%d output=%d expected=%d"
                    % (result["name"], result["id"], len(result["input"]),
                       len(result["output"]), len(result["expected"])))
        if o == "testcase_show":
            if not name:
                return "❌ deepeval testcase show <name>"
            return show_testcase(name)
        if o == "testcase_remove":
            if not name:
                return "❌ deepeval testcase remove <name>"
            return remove_testcase(name)
        if o == "dataset_add":
            if not name:
                return "❌ deepeval dataset add <name> [description]"
            result = add_dataset(name, description)
            return ("✅ %s add kiya: id=%s desc=%s"
                    % (result["name"], result["id"], result["description"] or "-"))
        if o == "dataset_show":
            if not name:
                return "❌ deepeval dataset show <name>"
            return show_dataset(name)
        if o == "dataset_remove":
            if not name:
                return "❌ deepeval dataset remove <name>"
            return remove_dataset(name)
        if o == "evaluate":
            if not metric_name or not testcase_name:
                return "❌ deepeval evaluate <metric_name> <testcase_name>"
            result = evaluate(metric_name, testcase_name)
            return ("✅ evaluate kiya: %s → %s score=%.2f passed=%s"
                    % (result["metric"], result["testcase"],
                       result["score"], result["passed"]))
        if o == "redteam":
            if not testcase_name or not attack_type:
                return "❌ deepeval redteam <testcase_name> <attack_type>"
            result = redteam(testcase_name, attack_type)
            return ("✅ redteam kiya: %s → %s"
                    % (result["testcase"], result["attack_type"]))
        if o == "report":
            return report_view(limit)
        if o == "stats":
            return stats_view()
        if o == "clean":
            return clean(confirm)
        return "❌ " + _SHOW_USAGE
    except DeepevalError as exc:
        if exc.code == "confirm_needed":
            return ("⚠️ DRY-RUN clean: metrics/testcases prune honge. "
                    "confirm=yes par jime.")
        return "❌ %s: %s" % (exc.code, exc.message)
    except Exception as exc:
        return "❌ deepeval %s: %s: %s" % (op, type(exc).__name__,
                                           str(exc)[:150])


def handle_deepeval_command(text: str, user_input: str = "") -> Optional[str]:
    """`deepeval ...` dispatcher."""
    t = str(text or "").strip()
    parts = t.split()
    if not parts or parts[0].casefold() != "deepeval":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = " ".join(parts[2:]) if len(parts) > 2 else ""

    simple = {"": "check", "check": "check", "status": "check",
              "version": "version", "metrics": "metrics",
              "testcases": "testcases", "datasets": "datasets",
              "stats": "stats", "report": "report", "clean": "clean"}
    if sub in simple:
        return tool_deepeval(op=simple[sub])

    bits = rest.split()
    if sub == "metric":
        if not bits:
            return "❌ deepeval metric add|show|remove"
        inner = bits[0].casefold()
        if inner == "add":
            if len(bits) < 2:
                return ("❌ deepeval metric add <name> <type> [threshold]")
            return tool_deepeval(op="metric_add", name=bits[1],
                                 metric_type=bits[2] if len(bits) > 2 else "answer_relevancy",
                                 threshold=bits[3] if len(bits) > 3 else 0.5)
        if inner == "show":
            if len(bits) < 2:
                return "❌ deepeval metric show <name>"
            return tool_deepeval(op="metric_show", name=bits[1])
        if inner == "remove":
            if len(bits) < 2:
                return "❌ deepeval metric remove <name>"
            return tool_deepeval(op="metric_remove", name=bits[1])
        return "❌ deepeval metric add|show|remove"
    if sub == "testcase":
        if not bits:
            return "❌ deepeval testcase add|show|remove"
        inner = bits[0].casefold()
        if inner == "add":
            if len(bits) < 3:
                return ("❌ deepeval testcase add <name> <input> <output> [expected]")
            return tool_deepeval(op="testcase_add", name=bits[1],
                                 input_text=bits[2],
                                 output_text=bits[3] if len(bits) > 3 else "",
                                 expected=bits[4] if len(bits) > 4 else "")
        if inner == "show":
            if len(bits) < 2:
                return "❌ deepeval testcase show <name>"
            return tool_deepeval(op="testcase_show", name=bits[1])
        if inner == "remove":
            if len(bits) < 2:
                return "❌ deepeval testcase remove <name>"
            return tool_deepeval(op="testcase_remove", name=bits[1])
        return "❌ deepeval testcase add|show|remove"
    if sub == "dataset":
        if not bits:
            return "❌ deepeval dataset add|show|remove"
        inner = bits[0].casefold()
        if inner == "add":
            if len(bits) < 2:
                return "❌ deepeval dataset add <name> [description]"
            return tool_deepeval(op="dataset_add", name=bits[1],
                                 description=bits[2] if len(bits) > 2 else "")
        if inner == "show":
            if len(bits) < 2:
                return "❌ deepeval dataset show <name>"
            return tool_deepeval(op="dataset_show", name=bits[1])
        if inner == "remove":
            if len(bits) < 2:
                return "❌ deepeval dataset remove <name>"
            return tool_deepeval(op="dataset_remove", name=bits[1])
        return "❌ deepeval dataset add|show|remove"
    if sub == "evaluate":
        if len(bits) < 2:
            return "❌ deepeval evaluate <metric_name> <testcase_name>"
        return tool_deepeval(op="evaluate", metric_name=bits[0],
                             testcase_name=bits[1] if len(bits) > 1 else "")
    if sub == "redteam":
        if len(bits) < 2:
            return "❌ deepeval redteam <testcase_name> <attack_type>"
        return tool_deepeval(op="redteam", testcase_name=bits[0],
                             attack_type=bits[1] if len(bits) > 1 else "")
    if sub == "report":
        return tool_deepeval(op="report")
    if sub == "stats":
        return tool_deepeval(op="stats")
    if sub == "clean":
        return tool_deepeval(op="clean")
    return "❌ " + _SHOW_USAGE
