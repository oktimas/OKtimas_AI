"""rStar Agent Layer v1.0 — brain/rstar_agent_layer.py

Feature adopted: microsoft/rStar (**MIT** — house-impl, upstream code
copied nahi). Paper: "rStar2-Agent: Agentic Reasoning Technical Report"
(Shang et al., 2508.20722). Microsoft Copyright (c) — MIT license.

rStar2-Agent ke teen core ideas OKTIMAS mein native:

  1. AGENTIC REASONING LOOP — plan -> act (tool call) -> observe ->
     verify -> reflect; har step trajectory mein record hota hai.
  2. GRPO-RoC (Resample-on-Correct) — trajectory selection policy:
     positives ko tool-error-ratio + answer-format se rank karke
     down-sample karo, failures hamesha preserve rakho
     (min_zero_reward_trace_num), equal-reward duplicates reject.
     Ye benchmark/eval engine ke liye direct useful hai.
  3. CODE JUDGE — model-generated code ka verification. OKTIMAS mein
     ye REUSE hai: `brain.sandbox_layer.run_code` (E2B-style jail,
     timeout, banned-patterns) — duplicate code judge nahi banaya.

Upstream stack (verl RL training + Redis + vLLM + GPU) ki jagah
**stdlib-only house port** — offline, zero API key, pure local:

  * deterministic planner (goal -> steps) + local tools (calc/code/judge)
  * trajectory scoring: reward, tool_error_ratio, answer_format_ok
  * `roc_select()` — upstream `augmentation.down_sampling_config` ke
    exact knobs: down_sample_to_n, reject_equal_reward, roc_error_ratio,
    roc_answer_format, min_zero/non_zero_reward_trace_num
  * run history (brain/data/rstar_state.json) + redacted audit

Commands (via handle_rstar_command, `rstar ...`):
    rstar check
    rstar plan <goal>            # deterministic step plan
    rstar run <goal>             # full agentic loop + trace
    rstar judge <code>           # code verify via sandbox_layer (reuse)
    rstar roc <traces-json> [n]  # RoC trajectory selection
    rstar reflect <trace-json>   # score a trajectory
    rstar history [n] | rstar audit [n]
"""
from __future__ import annotations

import json
import os
import re
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/microsoft/rStar"
LICENSE = "MIT"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "rstar_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "rstar_audit.jsonl"

MAX_TEXT = 50_000
MAX_STEPS = 8
MAX_TRACES = 200
MAX_RUNS = 300

_USAGE = ("rstar: check | plan <goal> | run <goal> | judge <code> | "
          "roc <traces-json> [n] | reflect <trace-json> | "
          "history [n] | audit [n]")

# Upstream rStar2-Agent down_sampling_config ke exact defaults (README).
ROC_DEFAULTS = {
    "down_sample_to_n": 16,
    "reject_equal_reward": True,
    "roc_error_ratio": True,
    "roc_answer_format": True,
    "min_zero_reward_trace_num": 2,
    "min_non_zero_reward_trace_num": 2,
}


def state_path() -> Path:
    return Path(os.environ.get("OKTIMAS_RSTAR_STATE") or _STATE_DEFAULT)


def audit_path() -> Path:
    return Path(os.environ.get("OKTIMAS_RSTAR_AUDIT") or _AUDIT_DEFAULT)


def _audit(op: str, args: Dict[str, Any], detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), "hassan").record(
            "rstar", {"op": op, **args},
            decision="allow", status="ok", risk="low",
            detail=detail, mode="offline")
    except Exception:
        pass


def _load() -> Dict[str, Any]:
    p = state_path()
    if p.exists():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(data, dict) and "runs" in data:
                return data
        except Exception:
            pass
    return {"runs": []}


def _save(s: Dict[str, Any]) -> None:
    s["runs"] = s["runs"][-MAX_RUNS:]
    p = state_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(s, indent=2, ensure_ascii=False),
                 encoding="utf-8")


def _clip(v: Any, n: int = MAX_TEXT) -> str:
    s = str(v or "")
    return s if len(s) <= n else s[:n] + "…"


# ---------------------------------------------------------------------------
# 1) Deterministic planner (upstream ke SFT/RL stage ke shape mein:
#    plan -> tool-call -> verify -> reflect)
# ---------------------------------------------------------------------------

_NUM = re.compile(r"-?\d+(?:\.\d+)?")
_OPS = re.compile(r"(\d+(?:\.\d+)?)\s*([-+*/x])\s*(\d+(?:\.\d+)?)")


def plan(goal: str) -> Dict[str, Any]:
    """Goal -> ordered steps: understand | compute(judge) | verify | answer."""
    g = _clip(goal, 2000).strip()
    if not g:
        return {"ok": False, "error": "goal required", "usage": _USAGE}
    steps: List[Dict[str, Any]] = [
        {"n": 1, "tool": "think", "desc": f"understand the goal: {g[:120]}"},
    ]
    if _OPS.search(g) or re.search(r"\b(solve|calculate|compute|math|"
                                   r"equation|sum|product)\b", g, re.I):
        steps.append({"n": 2, "tool": "code",
                      "desc": "compute candidate answer in sandbox"})
        steps.append({"n": 3, "tool": "judge",
                      "desc": "verify result via code judge"})
    elif re.search(r"\b(code|program|function|script|bug)\b", g, re.I):
        steps.append({"n": 2, "tool": "code",
                      "desc": "draft code candidate"})
        steps.append({"n": 3, "tool": "judge",
                      "desc": "execute + verify in jail"})
    else:
        steps.append({"n": 2, "tool": "think",
                      "desc": "break goal into sub-parts"})
    steps.append({"n": len(steps) + 1, "tool": "answer",
                  "desc": "compose final answer with trace"})
    return {"ok": True, "goal": g, "steps": steps}


# ---------------------------------------------------------------------------
# 2) Agentic loop: plan -> act -> observe -> verify -> reflect
# ---------------------------------------------------------------------------

def _try_arithmetic(goal: str) -> Optional[str]:
    """Simple expr ko sandbox ke bahar bhi solve kar sakte hain (fast path);
    phir judge step sandbox se verify karega."""
    m = _OPS.findall(goal)
    if not m:
        return None
    expr = goal
    # sirf numbers + operators wala hissa nikal ke eval-safe banate hain
    parts = []
    for a, op, b in m:
        parts.append((a, op, b))
    if not parts:
        return None
    a, op, b = parts[0]
    op = "*" if op == "x" else op
    try:
        val = eval(f"float({a}) {op} float({b})")  # noqa: S307 — fixed shape
        return (str(int(val)) if float(val).is_integer() else str(val))
    except Exception:
        return None


def run_trajectory(goal: str) -> Dict[str, Any]:
    """Poora rStar-style agentic loop — trace ke sath (offline tools)."""
    g = _clip(goal, 2000).strip()
    if not g:
        return {"ok": False, "error": "goal required", "usage": _USAGE}
    pl = plan(g)
    trace: List[Dict[str, Any]] = []
    errors = 0
    answer = ""
    for st in pl["steps"]:
        tool = st["tool"]
        obs = ""
        if tool == "think":
            obs = f"break down: {st['desc']}"
        elif tool == "code":
            fast = _try_arithmetic(g)
            if fast is not None:
                obs = f"candidate = {fast}"
            else:
                obs = "no direct arithmetic — judge step pe chhoda"
        elif tool == "judge":
            fast = _try_arithmetic(g)
            if fast is not None:
                # reuse: sandbox_layer se verify (duplicate judge nahi)
                try:
                    from brain.sandbox_layer import run_code as _sc
                    out = _sc(f"print({ _expr_for(g) })")
                    if str(fast) in str(out):
                        obs = f"judge PASS — {fast} sandbox se verify hua"
                    else:
                        obs = f"judge MISMATCH — sandbox: {str(out)[:120]}"
                        errors += 1
                except Exception as e:
                    obs = f"judge unavailable ({e})"
                    errors += 1
            else:
                obs = "judge skipped — koi executable expr nahi"
        elif tool == "answer":
            answer = fast_answer(g, trace)
            obs = f"answer: {clip(answer, 300)}"
        trace.append({"step": st["n"], "tool": tool,
                      "observation": _clip(obs, 500)})
    score = reflect({"goal": g, "trace": trace, "errors": errors})
    result = {
        "ok": True, "goal": g, "plan_steps": len(pl["steps"]),
        "trace": trace, "errors": errors,
        "answer": answer, "reward": score["reward"],
        "error_ratio": score["error_ratio"],
        "answer_format_ok": score["answer_format_ok"],
        "source": LICENSE,
    }
    s = _load()
    s["runs"].append({
        "id": uuid.uuid4().hex[:8], "ts": time.time(),
        "goal": g[:300], "errors": errors,
        "reward": score["reward"],
        "answer": _clip(answer, 200),
    })
    _save(s)
    _audit("run", {"errors": errors, "reward": score["reward"]},
           detail=_clip(g, 120))
    return result


def _expr_for(goal: str) -> str:
    m = _OPS.search(goal)
    if not m:
        return "0"
    a, op, b = m.groups()
    op = "*" if op == "x" else op
    return f"({float(a)} {op} {float(b)})"


def fast_answer(goal: str, trace: List[Dict[str, Any]]) -> str:
    for t in reversed(trace):
        obs = str(t.get("observation", ""))
        if obs.startswith("answer:"):
            return obs.split(":", 1)[1].strip()
        if "candidate =" in obs:
            return obs.split("candidate =", 1)[1].strip()
    return _clip(goal, 200)


def clip(v: str, n: int) -> str:
    return str(v) if len(str(v)) <= n else str(v)[:n] + "…"


# ---------------------------------------------------------------------------
# 3) Reflect — trajectory scoring (upstream reward ke shape mein)
# ---------------------------------------------------------------------------

def reflect(trace_obj: Dict[str, Any]) -> Dict[str, Any]:
    """Trajectory -> {reward, error_ratio, answer_format_ok, notes}."""
    trace = trace_obj.get("trace") or []
    errors = int(trace_obj.get("errors") or 0)
    steps = max(1, len(trace))
    error_ratio = round(errors / steps, 3)
    answer = str(trace_obj.get("answer") or trace_obj.get("goal") or "")
    fmt_ok = bool(answer.strip()) and len(answer.strip()) >= 1
    # reward: errors kam + format ok + trace chhota = zyada (concise > long)
    reward = 1.0
    reward -= min(0.8, error_ratio * 0.8)
    if not fmt_ok:
        reward -= 0.3
    if steps > 6:
        reward -= 0.1
    reward = round(max(0.0, reward), 3)
    notes = []
    if error_ratio > 0:
        notes.append(f"tool errors: {errors}/{steps}")
    if not fmt_ok:
        notes.append("answer format empty")
    if not notes:
        notes.append("clean trajectory")
    return {"reward": reward, "error_ratio": error_ratio,
            "answer_format_ok": fmt_ok, "notes": "; ".join(notes)}


# ---------------------------------------------------------------------------
# 4) GRPO-RoC — Resample-on-Correct trajectory selection
# ---------------------------------------------------------------------------

def roc_select(traces: List[Dict[str, Any]],
               down_sample_to_n: Optional[int] = None,
               reject_equal_reward: Optional[bool] = None,
               roc_error_ratio: Optional[bool] = None,
               roc_answer_format: Optional[bool] = None,
               min_zero_reward_trace_num: Optional[int] = None,
               min_non_zero_reward_trace_num: Optional[int] = None
               ) -> Dict[str, Any]:
    """Upstream `augmentation.down_sampling_config` ka native port.

    Policy: positives ko (format_ok, error_ratio, reward) se rank karo,
    failures hamesha preserve karo (min counts), equal-reward duplicates
    reject karo, phir down_sample_to_n tak fill karo.
    """
    cfg = dict(ROC_DEFAULTS)
    overrides = {
        "down_sample_to_n": down_sample_to_n,
        "reject_equal_reward": reject_equal_reward,
        "roc_error_ratio": roc_error_ratio,
        "roc_answer_format": roc_answer_format,
        "min_zero_reward_trace_num": min_zero_reward_trace_num,
        "min_non_zero_reward_trace_num": min_non_zero_reward_trace_num,
    }
    for k, v in overrides.items():
        if v is not None:
            cfg[k] = v
    if not isinstance(traces, list) or not traces:
        return {"ok": False, "error": "traces list required",
                "usage": "roc <traces-json> [n]"}

    def _key(t: Dict[str, Any]):
        r = float(t.get("reward") or 0.0)
        er = float(t.get("error_ratio") or 0.0)
        fmt = 1 if t.get("answer_format_ok") else 0
        # rank: format pehle, phir kam error, phir zyada reward
        return (-fmt, er if cfg["roc_error_ratio"] else 0.0, -r)

    pos = [t for t in traces if float(t.get("reward") or 0.0) > 0]
    zero = [t for t in traces if float(t.get("reward") or 0.0) <= 0]
    pos.sort(key=_key)
    zero.sort(key=_key)

    n = int(cfg["down_sample_to_n"])
    min_pos = int(cfg["min_non_zero_reward_trace_num"])
    min_zero = int(cfg["min_zero_reward_trace_num"])
    picked: List[Dict[str, Any]] = []
    picked_rewards: List[float] = []

    def _try_add(t: Dict[str, Any], floor: bool = False) -> bool:
        """floor=True → sirf cap check (hard minimum bypass equal-reward)."""
        if len(picked) >= n:
            return False
        if not floor and cfg["reject_equal_reward"]:
            r = float(t.get("reward") or 0.0)
            if r in picked_rewards:
                return False
        picked.append(t)
        picked_rewards.append(float(t.get("reward") or 0.0))
        return True

    # hard floors: best positives + failures hamesha preserve (upstream
    # min_non_zero/min_zero = hard minimums — equal-reward unhe skip nahi
    # kar sakta). Order: pehle ranked positives, phir failures.
    for t in pos[:min_pos]:
        _try_add(t, floor=True)
    for t in zero[:min_zero]:
        _try_add(t, floor=True)
    # fill: alternate pos/zero (positives zyada prefer — RoC ka matlab)
    i = j = 0
    while len(picked) < n and (i < len(pos) or j < len(zero)):
        if i < len(pos):
            _try_add(pos[i])
            i += 1
        if len(picked) >= n:
            break
        if j < len(zero):
            _try_add(zero[j])
            j += 1
    # rejection se slots reh gaye? ek final pass — equal rewards bhi allow
    # (fill complete karna zaroori hai; rejection preference hai, hard cap nahi)
    if len(picked) < n:
        for t in pos + zero:
            if len(picked) >= n:
                break
            if t not in picked:
                picked.append(t)
                picked_rewards.append(float(t.get("reward") or 0.0))
    kept_ids = [t.get("id", f"t{k}") for k, t in enumerate(picked)]
    return {
        "ok": True, "config": cfg,
        "input": len(traces), "kept": len(picked),
        "kept_positive": sum(1 for t in picked
                             if float(t.get("reward") or 0) > 0),
        "kept_zero": sum(1 for t in picked
                         if float(t.get("reward") or 0) <= 0),
        "kept_ids": kept_ids,
        "source": "microsoft/rStar GRPO-RoC",
    }


# ---------------------------------------------------------------------------
# 5) Code Judge (reuse: brain.sandbox_layer — E2B-style jail)
# ---------------------------------------------------------------------------

def code_judge(code: str, timeout: int = 10) -> Dict[str, Any]:
    """Model-generated code ka verification — sandbox_layer reuse."""
    code = str(code or "").strip()
    if not code:
        return {"ok": False, "error": "code required"}
    try:
        from brain.sandbox_layer import run_code as _sc, check_code as _cc
    except Exception as e:
        return {"ok": False, "error": f"sandbox unavailable: {e}"}
    static_ok, reason = _cc(code)
    out = _sc(code, timeout=timeout)
    blocked = str(out).startswith("⛔") or str(out).startswith("❌")
    verdict = "PASS" if (static_ok and not blocked and
                         "Traceback" not in str(out)) else "FAIL"
    _audit("judge", {"verdict": verdict, "chars": len(code)},
           detail=reason or verdict)
    return {"ok": True, "verdict": verdict, "static_ok": static_ok,
            "static_reason": reason, "output": _clip(out, 4000)}


# ---------------------------------------------------------------------------
# Views + commands
# ---------------------------------------------------------------------------

def check_view() -> str:
    s = _load()
    return (f"rSTAR AGENT LAYER v{VERSION} — {SOURCE} ({LICENSE}) | "
            f"runs={len(s['runs'])} | roc_defaults=n{ROC_DEFAULTS['down_sample_to_n']}"
            f",min_pos={ROC_DEFAULTS['min_non_zero_reward_trace_num']}"
            f",min_zero={ROC_DEFAULTS['min_zero_reward_trace_num']} | "
            f"judge=sandbox_layer(reuse)")


def history_view(n: int = 10) -> str:
    s = _load()
    rows = s["runs"][-n:]
    if not rows:
        return "rSTAR history khali hai."
    lines = ["rSTAR history (latest first):"]
    for r in reversed(rows):
        ts = time.strftime("%Y-%m-%d %H:%M", time.localtime(r["ts"]))
        lines.append(f"  {r['id']} {ts} reward={r['reward']} "
                     f"errors={r['errors']} :: {r['goal'][:80]}")
    return "\n".join(lines)


def audit_view(n: int = 20) -> str:
    try:
        from brain.super_guard import AuditLog
        rows = AuditLog(audit_path(), "hassan").tail(n)
    except Exception as e:
        return f"❌ audit error: {e}"
    if not rows:
        return "rSTAR audit khali hai."
    lines = ["rSTAR audit (latest first):"]
    for r in rows:
        lines.append(
            f"  {r.get('ts_utc','')} {r.get('tool','')} "
            f"{r.get('arguments',{}).get('op','')} {r.get('status','')}")
    return "\n".join(lines)


def _parse_traces(spec: str) -> List[Dict[str, Any]]:
    spec = (spec or "").strip()
    if not spec:
        return []
    try:
        data = json.loads(spec)
        if isinstance(data, dict):
            data = data.get("traces") or [data]
        if isinstance(data, list):
            return [t for t in data if isinstance(t, dict)]
    except Exception:
        pass
    # compact fallback: `id:reward:error_ratio:fmt` rows (comma separated)
    out = []
    for i, chunk in enumerate(re.split(r"[;\n]", spec)):
        bits = [b.strip() for b in chunk.split(":")]
        if not bits or not bits[0]:
            continue
        try:
            out.append({
                "id": bits[0],
                "reward": float(bits[1]) if len(bits) > 1 else 1.0,
                "error_ratio": float(bits[2]) if len(bits) > 2 else 0.0,
                "answer_format_ok": (bits[3].lower() in ("1", "true", "ok")
                                     if len(bits) > 3 else True),
            })
        except Exception:
            out.append({"id": bits[0] or f"t{i}", "reward": 1.0,
                        "error_ratio": 0.0, "answer_format_ok": True})
    return out


def handle_rstar_command(text: str, raw: str = "") -> Optional[str]:
    """master_brain route: `rstar ...` (nahi mila to None)."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("rstar", "rstar2", "rstar2agent"):
        return None
    sub = parts[1].lower() if len(parts) > 1 else "check"
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "check":
        return check_view()
    if sub == "history":
        try:
            n = int(rest.split()[0])
        except Exception:
            n = 10
        return history_view(n)
    if sub == "audit":
        try:
            n = int(rest.split()[0])
        except Exception:
            n = 20
        return audit_view(n)
    if sub == "plan":
        if not rest.strip():
            return "❌ rstar plan <goal>"
        p = plan(rest)
        if not p["ok"]:
            return f"❌ {p['error']}"
        lines = [f"rSTAR PLAN — {len(p['steps'])} steps:"]
        for st in p["steps"]:
            lines.append(f"  {st['n']}. [{st['tool']}] {st['desc']}")
        return "\n".join(lines)
    if sub == "run":
        if not rest.strip():
            return "❌ rstar run <goal>"
        r = run_trajectory(rest)
        if not r.get("ok"):
            return f"❌ {r.get('error', 'failed')}"
        lines = [f"rSTAR RUN — {r['plan_steps']} steps, "
                 f"errors={r['errors']}, reward={r['reward']}, "
                 f"format_ok={r['answer_format_ok']}"]
        for tr in r["trace"]:
            lines.append(f"  {tr['step']}. [{tr['tool']}] "
                         f"{tr['observation'][:160]}")
        lines.append(f"ANSWER: {r['answer']}")
        return "\n".join(lines)
    if sub == "judge":
        if not rest.strip():
            return "❌ rstar judge <code>"
        j = code_judge(rest)
        if not j.get("ok"):
            return f"❌ {j.get('error')}"
        return (f"rSTAR JUDGE — {j['verdict']} "
                f"(static={'ok' if j['static_ok'] else j['static_reason']})\n"
                f"{j['output']}")
    if sub == "roc":
        if not rest.strip():
            return "❌ rstar roc <traces-json> [n]"
        bits = rest.rsplit(maxsplit=1)
        n = None
        if len(bits) == 2 and bits[1].isdigit():
            n = int(bits[1])
            spec = bits[0]
        else:
            spec = rest
        traces = _parse_traces(spec)
        r = roc_select(traces, down_sample_to_n=n)
        if not r.get("ok"):
            return f"❌ {r.get('error')}"
        _audit("roc", {"input": r["input"], "kept": r["kept"]})
        return (f"rSTAR RoC — {r['input']} -> {r['kept']} traces "
                f"(pos={r['kept_positive']}, zero={r['kept_zero']}) "
                f"kept_ids={','.join(str(x) for x in r['kept_ids'][:16])}")
    if sub == "reflect":
        if not rest.strip():
            return "❌ rstar reflect <trace-json>"
        try:
            obj = json.loads(rest)
        except Exception:
            obj = {"trace": [{"step": 1, "tool": "think", "observation": rest}],
                   "errors": 0, "answer": rest}
        sc = reflect(obj)
        return (f"rSTAR REFLECT — reward={sc['reward']} "
                f"error_ratio={sc['error_ratio']} "
                f"format_ok={sc['answer_format_ok']} :: {sc['notes']}")
    return f"❌ {_USAGE}"


# ---------------------------------------------------------------------------
# Tool bridge (tool_registry ke liye) — hamesha string, kabhi raise nahi
# ---------------------------------------------------------------------------

def tool_rstar(op: str = "check", text: str = "", code: str = "",
               traces: str = "", limit: int = 10) -> str:
    try:
        op = (op or "check").lower()
        if op == "check":
            return check_view()
        if op == "plan":
            p = plan(text)
            if not p.get("ok"):
                return f"❌ {p.get('error')}"
            return "\n".join(f"{st['n']}. [{st['tool']}] {st['desc']}"
                             for st in p["steps"])
        if op == "run":
            r = run_trajectory(text)
            if not r.get("ok"):
                return f"❌ {r.get('error')}"
            return (f"rSTAR RUN reward={r['reward']} "
                    f"errors={r['errors']}\n{r['answer']}")
        if op == "judge":
            j = code_judge(code or text)
            if not j.get("ok"):
                return f"❌ {j.get('error')}"
            return f"rSTAR JUDGE {j['verdict']}\n{j['output']}"
        if op == "roc":
            tl = _parse_traces(traces or text)
            r = roc_select(tl)
            if not r.get("ok"):
                return f"❌ {r.get('error')}"
            return (f"rSTAR RoC {r['input']}->{r['kept']} "
                    f"(pos={r['kept_positive']}, zero={r['kept_zero']})")
        if op == "reflect":
            try:
                obj = json.loads(text or traces or "{}")
            except Exception:
                obj = {"trace": [], "errors": 0, "answer": text}
            sc = reflect(obj)
            return (f"rSTAR REFLECT reward={sc['reward']} "
                    f"ratio={sc['error_ratio']} :: {sc['notes']}")
        if op == "history":
            try:
                return history_view(int(limit or 10))
            except Exception:
                return history_view(10)
        if op == "audit":
            try:
                return audit_view(int(limit or 20))
            except Exception:
                return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e:
        return f"❌ rstar error: {e}"


__all__ = [
    "VERSION", "SOURCE", "LICENSE", "ROC_DEFAULTS",
    "plan", "run_trajectory", "reflect", "roc_select", "code_judge",
    "check_view", "history_view", "audit_view",
    "handle_rstar_command", "tool_rstar",
]
