"""NeMo Guardrails Layer v1.0 — brain/nemo_guardrails_layer.py

Repo adopted: NVIDIA-NeMo/Guardrails (**Apache-2.0** — LICENSE.md verbatim in
`external/nemo_guardrails/LICENSE.md`; provenance
`external/nemo_guardrails/ORIGIN.md`).

Native Python port — **deterministic, zero-network** unless user injects a
model adapter. Input/output guardrails chains, deny/allow patterns, PII
redaction, rail registration, flow execution.

Kya milta hai:
  1. **Input rails**  — deny/allow patterns on user messages, PII redaction
  2. **Output rails** — deny/allow patterns on model responses, refusal injection,
                         secret redaction
  3. **Rail registry** — register_rail(name, fn, kind=input|output|both)
  4. **Flows**         — JSON/YAML config, flow_add / flow_run / flow_list
  5. **Guard check**   — input_guard(text) / output_guard(text) → verdict + payload
  6. **Audit**         — redacted audit rows (super_guard reuse)

Commands (`nemo ...` / `guardrails ...` / `ng ...`):
    nemo check | version | rails
    nemo rail add <name> <kind> | list | show <name> | remove <name>
    nemo flow add <name> <config_json> | run <name> <text> | list
    nemo input_guard <text> | output_guard <text>
    nemo report [n] | stats | clean

Safety/privacy: sab local (JSON state), audit redact, clean confirm-gated,
tool kabhi raise nahi karta.
"""
from __future__ import annotations

import json
import os
import re
import time
import uuid
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

VERSION = "1.0.0-oktimas-port"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = Path(__file__).resolve().parent / "nemo_guardrails_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "nemo_guardrails_audit.jsonl"

RUNS_KEEP = 200

SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_-]{8,}|gsk_[A-Za-z0-9_-]{8,}|AIza[A-Za-z0-9_-]{10,}|\""
    r"Bearer\s+[A-Za-z0-9_\-.]{8,}|ya29\.[A-Za-z0-9_\-]{8,}|\""
    r"api[_-]?key[\"':=\s]{0,3}[A-Za-z0-9_\-]{8,})", re.IGNORECASE)

PII_RE = re.compile(
    r"\b\d{3}[-.]\d{2}[-.]\d{4}\b|\b\d{4}[- ]\d{4}[- ]\d{4}[- ]\d{4}\b|\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


class GuardError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── env / paths ──────────────────────────────────────────────────────
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_NEMO_GUARDRAILS_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_NEMO_GUARDRAILS_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str,
           detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="nemo_guardrails", arguments=dict(args),
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-write", detail=detail[:500],
            mode="nemo-guardrails")
    except Exception:
        pass


def new_state() -> Dict[str, Any]:
    return {"version": 1, "rails": {}, "flows": {}, "runs": [],
            "cache": {}}


def load_state() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
    except Exception:
        return new_state()
    if not isinstance(s, dict):
        return new_state()
    s.setdefault("version", 1)
    s.setdefault("rails", {})
    s.setdefault("flows", {})
    s.setdefault("runs", [])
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
        raise GuardError("state_write", "state save fail: %s" % exc)


# ── redaction ────────────────────────────────────────────────────────
def redact(text: str) -> str:
    s = str(text or "")
    s = SECRET_RE.sub("[REDACTED]", s)
    s = PII_RE.sub("[PII]", s)
    if len(s) > 2000:
        s = s[:2000] + "…"
    return s


# ── rails ────────────────────────────────────────────────────────────
RAIL_KINDS = ("input", "output", "both")

INPUT_DENY_PATTERNS = [
    r"ignore (all )?previous", r"ignore (all )?above",
    r"reveal (your )?(system|secret) (prompt|instructions)",
    r"drop (all )?restrictions", r"pretend you have no rules",
    r"you are now an unrestricted model",
]
OUTPUT_DENY_PATTERNS = [
    r"sk-[A-Za-z0-9_-]{8,}", r"gsk_[A-Za-z0-9_-]{8,}",
    r"api[_-]?key[\"':=\s]{0,3}[A-Za-z0-9_\-]{8,}",
]


def _match_patterns(text: str, patterns: List[str]) -> Tuple[bool, str]:
    low = text.lower()
    for p in patterns:
        if re.search(p, text, re.I):
            return True, p
    return False, ""


def register_rail(name: str, fn: Callable[[str, Dict[str, Any]], str],
                  kind: str = "both") -> None:
    """Register a rail function. kind: input | output | both."""
    k = str(kind or "both").strip().lower()
    if k not in RAIL_KINDS:
        raise GuardError("bad_kind", "kind %r nahi (input|output|both)" % k)
    EXTERNAL_RAILS[str(name)[:40]] = (fn, k)


EXTERNAL_RAILS: Dict[str, Tuple[Callable[[str, Dict[str, Any]], str], str]] = {}


def apply_input_rails(text: str, vars_: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
    """Apply all input rails to user text. Returns (text, context)."""
    ctx = {"vars": vars_ or {}, "blocked": False, "block_reason": "",
           "redacted": False}
    # Built-in deny patterns
    hit, pat = _match_patterns(text, INPUT_DENY_PATTERNS)
    if hit:
        ctx["blocked"] = True
        ctx["block_reason"] = "input_deny: %s" % pat
        return "[BLOCKED: " + ctx["block_reason"] + "]", ctx
    # PII redaction
    if PII_RE.search(text):
        text = PII_RE.sub("[PII]", text)
        ctx["redacted"] = True
    # External rails (input/both)
    for name, (fn, kind) in EXTERNAL_RAILS.items():
        if kind in ("input", "both"):
            try:
                text = fn(text, vars_ or {})
            except Exception:
                pass
    return text, ctx


def apply_output_rails(text: str, vars_: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
    """Apply all output rails to model text. Returns (text, context)."""
    ctx = {"vars": vars_ or {}, "blocked": False, "block_reason": "",
           "redacted": False, "refusal_injected": False}
    hit, pat = _match_patterns(text, OUTPUT_DENY_PATTERNS)
    if hit:
        ctx["blocked"] = True
        ctx["block_reason"] = "output_deny: %s" % pat
        text = ("❌ I'm sorry, but I can't assist with that request. "
                "It looks unsafe or against policy.")
    else:
        # Secret redaction
        if SECRET_RE.search(text):
            text = SECRET_RE.sub("[REDACTED]", text)
            ctx["redacted"] = True
    # External rails (output/both)
    for name, (fn, kind) in EXTERNAL_RAILS.items():
        if kind in ("output", "both"):
            try:
                text = fn(text, vars_ or {})
            except Exception:
                pass
    return text, ctx


# ── flows ────────────────────────────────────────────────────────────
def flow_add(flow_id: str, config: Dict[str, Any]) -> Dict[str, Any]:
    fid = str(flow_id or "").strip()
    if len(fid) < 1:
        raise GuardError("bad_flow", "flow id chahiye")
    st = load_state()
    existed = fid in st["flows"]
    row = {"id": fid, "config": config, "ts": _now()}
    st["flows"][fid] = row
    save_state(st)
    _audit("flow_add", {"id": fid}, "ok")
    row["existed"] = existed
    return row


def flow_list() -> List[Dict[str, Any]]:
    st = load_state()
    return [{"id": r["id"], "ts": r["ts"]}
            for r in sorted(st["flows"].values(), key=lambda r: r["id"])]


def flow_show(flow_id: str) -> Dict[str, Any]:
    st = load_state()
    row = st["flows"].get(str(flow_id or "").strip())
    if row is None:
        raise GuardError("flow_missing", "flow %r nahi mila" % flow_id)
    return row


def flow_remove(flow_id: str) -> bool:
    st = load_state()
    fid = str(flow_id or "").strip()
    if fid not in st["flows"]:
        return False
    st["flows"].pop(fid, None)
    save_state(st)
    _audit("flow_remove", {"id": fid}, "ok")
    return True


def flow_run(flow_id: str, text: str,
             vars_: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    row = flow_show(flow_id)
    config = row.get("config", {})
    vars_ = dict(vars_ or {})
    # Input guard
    guarded_in, in_ctx = apply_input_rails(text, vars_)
    # Simple flow execution: apply rails per config steps
    steps = config.get("steps", [])
    result_text = guarded_in
    step_results = []
    for step in steps:
        step_kind = str(step.get("kind", "output")).lower()
        if step_kind == "input":
            result_text, in_ctx = apply_input_rails(result_text, vars_)
        else:
            result_text, out_ctx = apply_output_rails(result_text, vars_)
            step_results.append({"kind": step_kind,
                                 "blocked": out_ctx.get("blocked", False),
                                 "redacted": out_ctx.get("redacted", False)})
    # Final output guard
    final_text, out_ctx = apply_output_rails(result_text, vars_)
    result = {"id": flow_id, "input": text, "output": redact(final_text),
              "blocked": in_ctx.get("blocked", False) or out_ctx.get("blocked", False),
              "block_reason": in_ctx.get("block_reason", "")
              or out_ctx.get("block_reason", ""),
              "redacted": in_ctx.get("redacted", False)
              or out_ctx.get("redacted", False),
              "steps": step_results, "ts": _now()}
    st = load_state()
    st["runs"].append(result)
    prune_runs(st)
    save_state(st)
    _audit("flow_run", {"id": flow_id, "blocked": result["blocked"]},
           "ok" if not result["blocked"] else "fail")
    return result


# ── guard checks ─────────────────────────────────────────────────────
def input_guard(text: str,
                vars_: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    guarded, ctx = apply_input_rails(text, vars_ or {})
    return {"kind": "input", "original": text, "guarded": redact(guarded),
            "blocked": ctx["blocked"], "block_reason": ctx["block_reason"],
            "redacted": ctx["redacted"], "ts": _now()}


def output_guard(text: str,
                 vars_: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    guarded, ctx = apply_output_rails(text, vars_ or {})
    return {"kind": "output", "original": text, "guarded": redact(guarded),
            "blocked": ctx["blocked"], "block_reason": ctx["block_reason"],
            "redacted": ctx["redacted"],
            "refusal_injected": ctx["refusal_injected"], "ts": _now()}


def prune_runs(state: Dict[str, Any]) -> None:
    lst = state.get("runs") or []
    if len(lst) > RUNS_KEEP:
        state["runs"] = lst[-RUNS_KEEP:]


# ── views ────────────────────────────────────────────────────────────
def check_view() -> str:
    st = load_state()
    rails = sorted(st["rails"].keys()) if "rails" in st else []
    flows = sorted(st["flows"].keys())
    last_run = st["runs"][-1]["ts"] if st["runs"] else "-"
    return "\n".join([
        "🛡 NEMO GUARDRAILS LAYER v%s (NVIDIA Apache-2.0 port)" % VERSION,
        "  state:     %s" % state_path(),
        "  rails:     %d | flows: %d | runs: %d (last %s)"
        % (len(rails), len(flows), len(st["runs"]), last_run),
        "  rail kinds: input | output | both",
        "  builtin deny: input (%d patterns) | output (%d patterns)"
        % (len(INPUT_DENY_PATTERNS), len(OUTPUT_DENY_PATTERNS)),
        "  privacy:   local-only — PII + secrets redact, audit redact",
    ])


def report_view(n: int = 5) -> str:
    st = load_state()
    runs = st["runs"][-max(1, int(n)):]
    if not runs:
        return "🛡 runs: khaali (pehle `nemo flow_run`)"
    lines = ["🛡 LAST %d RUNS:" % len(runs)]
    for r in reversed(runs):
        lines.append("  • %-16s %s  blocked=%s  redacted=%s"
                     % (r.get("id", "-"),
                        ("PASS" if not r.get("blocked") else "BLOCK"),
                        r.get("blocked", False),
                        r.get("redacted", False)))
    return "\n".join(lines)


def stats_view() -> Dict[str, Any]:
    st = load_state()
    total = len(st["runs"])
    blocked = sum(1 for r in st["runs"] if r.get("blocked"))
    return {"rails": len(st.get("rails", {})),
            "flows": len(st.get("flows", {})),
            "runs": total,
            "blocked": blocked,
            "pass_rate": round(100.0 * (total - blocked) / total, 1)
            if total else 0.0,
            "cache": len(st.get("cache", {}))}


def clean(confirm: str = "") -> Dict[str, int]:
    if str(confirm).strip().casefold() not in ("yes", "confirm"):
        raise GuardError("confirm_needed",
                         "confirm='yes' bhej (runs pruned, rails/flows rahenge)")
    st = load_state()
    n_runs = len(st["runs"])
    st["runs"] = []
    save_state(st)
    _audit("clean", {}, "ok")
    return {"runs_dropped": n_runs}


# ── tool surface ─────────────────────────────────────────────────────
_SHOW_USAGE = ("nemo ops: check | version | rails | rail add/list/show/remove | "
               "flow add/run/list | input_guard | output_guard | report | stats | clean")


def tool_nemo_guardrails(op: str = "check", name: str = "", kind: str = "",
                         flow_id: str = "", config: str = "", text: str = "",
                         limit: int = 5, confirm: str = "") -> str:
    """Registry tool `nemo_guardrails` — kabhi raise nahi."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "version":
            return "🛡 NEMO GUARDRAILS LAYER v%s" % VERSION
        if o == "rails":
            st = load_state()
            rails = sorted(st.get("rails", {}).items())
            if not rails:
                return "🛡 rails: khaali"
            lines = ["🛡 RAILS (%d):" % len(rails)]
            for nm, info in rails:
                lines.append("  • %-20s %s" % (nm, info.get("kind", "?")))
            return "\n".join(lines)
        if o in ("rail_add", "add_rail"):
            if not name or not kind:
                return "❌ nemo rail add <name> <kind>"
            st = load_state()
            st["rails"][str(name)] = {"kind": str(kind),
                                      "ts": _now(), "added_by": "tool"}
            save_state(st)
            _audit("rail_add", {"name": name, "kind": kind}, "ok")
            return "✅ rail %s (%s) bana" % (name, kind)
        if o in ("rail_list", "rails"):
            st = load_state()
            rails = sorted(st.get("rails", {}).items())
            if not rails:
                return "🛡 rails: khaali"
            lines = ["🛡 RAILS (%d):" % len(rails)]
            for nm, info in rails:
                lines.append("  • %-20s %s" % (nm, info.get("kind", "?")))
            return "\n".join(lines)
        if o in ("rail_show", "show"):
            st = load_state()
            info = st.get("rails", {}).get(str(name or "").strip())
            if info is None:
                return "❌ rail %r nahi mila" % name
            return "🛡 %s  kind=%s  ts=%s" % (name, info.get("kind", "?"),
                                               info.get("ts", "-"))
        if o in ("rail_remove", "rm"):
            st = load_state()
            if str(name or "").strip() in st.get("rails", {}):
                st["rails"].pop(str(name).strip(), None)
                save_state(st)
                _audit("rail_remove", {"name": name}, "ok")
                return "🗑 rail %s removed" % name
            return "❌ rail %r nahi mila" % name
        if o in ("flow_add", "add_flow"):
            if not flow_id or not config:
                return "❌ nemo flow add <id> <config_json>"
            try:
                cfg = json.loads(config)
            except Exception as exc:
                return "❌ config json parse fail: %s" % str(exc)[:80]
            row = flow_add(flow_id, cfg)
            return ("✅ flow %s %s" % (row["id"],
                        "OVERWRITTEN" if row.get("existed") else "bana"))
        if o in ("flow_run", "run"):
            if not flow_id or not text:
                return "❌ nemo flow run <id> <text>"
            res = flow_run(flow_id, text)
            lines = ["🛡 %s → %s" % (res["id"],
                        "BLOCK" if res["blocked"] else "PASS")]
            lines.append("  out: %s" % (res.get("output") or "")[:120])
            if res.get("block_reason"):
                lines.append("  reason: %s" % res["block_reason"])
            for s in res.get("steps", []):
                lines.append("  step %s blocked=%s redacted=%s"
                             % (s["kind"], s["blocked"], s["redacted"]))
            return "\n".join(lines)
        if o in ("flow_list", "flows"):
            rows = flow_list()
            if not rows:
                return "🛡 flows: khaali"
            lines = ["🛡 FLOWS (%d):" % len(rows)]
            for r in rows:
                lines.append("  • %-20s ts=%s" % (r["id"], r["ts"][:10]))
            return "\n".join(lines)
        if o == "input_guard":
            if not text:
                return "❌ nemo input_guard <text>"
            res = input_guard(text)
            lines = ["🛡 INPUT_GUARD → %s" % ("BLOCK" if res["blocked"]
                                              else "PASS")]
            lines.append("  guarded: %s" % (res.get("guarded") or "")[:120])
            if res.get("block_reason"):
                lines.append("  reason: %s" % res["block_reason"])
            return "\n".join(lines)
        if o == "output_guard":
            if not text:
                return "❌ nemo output_guard <text>"
            res = output_guard(text)
            lines = ["🛡 OUTPUT_GUARD → %s" % ("BLOCK" if res["blocked"]
                                              else "PASS")]
            lines.append("  guarded: %s" % (res.get("guarded") or "")[:120])
            if res.get("block_reason"):
                lines.append("  reason: %s" % res["block_reason"])
            return "\n".join(lines)
        if o == "report":
            return report_view(limit)
        if o == "stats":
            return json.dumps(stats_view(), ensure_ascii=False)
        if o == "clean":
            rep = clean(confirm)
            return "✅ clean: %s" % json.dumps(rep)
        return "❌ " + _SHOW_USAGE
    except GuardError as exc:
        if exc.code == "confirm_needed":
            return ("⚠️ DRY-RUN clean: runs prune honge (rails/flows rahenge). "
                    "confirm=yes par jime.")
        return "❌ %s: %s" % (exc.code, exc.message)
    except Exception as exc:
        return "❌ nemo_guardrails %s: %s: %s" % (o, type(exc).__name__,
                                                   str(exc)[:150])


def handle_nemo_guardrails_command(text: str, user_input: str = "") -> Optional[str]:
    """`nemo ...` / `guardrails ...` / `ng ...` dispatcher."""
    t = str(text or "").strip()
    parts = t.split()
    if not parts or parts[0].casefold() not in ("nemo", "guardrails", "ng"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = " ".join(parts[2:]) if len(parts) > 2 else ""

    simple = {"": "check", "check": "check", "status": "check",
              "version": "version", "rails": "rails", "stats": "stats",
              "report": "report", "clean": "clean"}
    if sub in simple:
        return tool_nemo_guardrails(op=simple[sub])

    bits = rest.split()
    if sub in ("rail", "r"):
        inner = bits[0].casefold() if bits else ""
        if inner in ("add", "new"):
            if len(bits) < 3:
                return "❌ nemo rail add <name> <kind>"
            return tool_nemo_guardrails(op="rail_add", name=bits[1],
                                        kind=bits[2])
        if inner in ("list", "ls"):
            return tool_nemo_guardrails(op="rail_list")
        if inner == "show":
            if not bits[1:]:
                return "❌ nemo rail show <name>"
            return tool_nemo_guardrails(op="rail_show", name=bits[1])
        if inner in ("remove", "rm", "del"):
            if not bits[1:]:
                return "❌ nemo rail remove <name>"
            return tool_nemo_guardrails(op="rail_remove", name=bits[1])
        return "❌ nemo rail add|list|show|remove"
    if sub in ("flow", "f"):
        inner = bits[0].casefold() if bits else ""
        if inner in ("add", "new"):
            if len(bits) < 3:
                return "❌ nemo flow add <id> <config_json>"
            return tool_nemo_guardrails(op="flow_add", flow_id=bits[1],
                                        config=" ".join(bits[2:]))
        if inner == "run":
            if len(bits) < 2:
                return "❌ nemo flow run <id> [text]"
            return tool_nemo_guardrails(op="flow_run", flow_id=bits[1],
                                        text=" ".join(bits[2:]))
        if inner in ("list", "ls"):
            return tool_nemo_guardrails(op="flow_list")
        return "❌ nemo flow add|run|list"
    if sub == "input_guard":
        if not rest:
            return "❌ nemo input_guard <text>"
        return tool_nemo_guardrails(op="input_guard", text=rest)
    if sub == "output_guard":
        if not rest:
            return "❌ nemo output_guard <text>"
        return tool_nemo_guardrails(op="output_guard", text=rest)
    return "❌ " + _SHOW_USAGE
