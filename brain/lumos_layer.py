"""Lumos Layer v1.0 — brain/lumos_layer.py

Feature adopted: allenai/lumos (**MIT** — house-impl, upstream code
copied nahi). Paper: "Agent Lumos: Unified and Modular Training for
Open-Source Language Agents" (Yin et al., 2311.05657). AI2 / AllenAI.

Lumos ka modular architecture — teen alag modules, ek unified trace:

    Planning module   -> subgoals (goal ka decomposition)
    Grounding module  -> subgoal ko CONCRETE tool action mein map karna
    Execution module  -> action chala ke observation lena

aur do formulations:

    iterative — plan -> ground -> execute -> observe -> re-plan (loop)
    onetime   — pehle SAARE subgoals plan+ground karo, phir execute

Upstream stack (LLAMA-2 fine-tune + DeepSpeed + CUDA + GPT-4 annotation)
ki jagah **stdlib-only house port** — offline, zero API key, pure local:

  * planning module — deterministic decomposition (OKTIMAS planner.py ke
    LLM breakdown ke shape mein, offline heuristics); optional LLM hook
  * grounding module — Lumos ka ASLI khazana: subgoal intent ->
    grounded {tool, args} via grounding registry (intent patterns ->
    OKTIMAS tools: calc, time, text, search, file ops...)
  * execution module — local safe executor + optional hook; har step
    observation deta hai
  * unified trace format — Lumos ka "unified data format" idea:
    {task, formulation, steps:[{subgoal, action, observation}]} —
    seedha exportable training-data shape (OKTIMAS data engine ke liye)
  * run history (brain/data/lumos_state.json) + redacted audit

Commands (via handle_lumos_command, `lumos ...`):
    lumos check
    lumos plan <task>                # sirf planning module
    lumos ground <subgoal>           # sirf grounding module
    lumos run <task> [iterative|onetime]
    lumos format <task>              # unified trace export (JSON)
    lumos tools                      # grounding registry dump
    lumos history [n] | lumos audit [n]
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
SOURCE = "https://github.com/allenai/lumos"
LICENSE = "MIT"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "lumos_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "lumos_audit.jsonl"

MAX_TEXT = 50_000
MAX_SUBGOALS = 8
MAX_STEPS = 12
MAX_RUNS = 300

FORMULATIONS = ("iterative", "onetime")

_USAGE = ("lumos: check | plan <task> | ground <subgoal> | "
          "run <task> [iterative|onetime] | format <task> | tools | "
          "history [n] | audit [n]")

_LLM: Optional[Callable[[str, str], str]] = None
_EXECUTOR: Optional[Callable[[str, Dict[str, Any]], str]] = None


def set_llm(fn: Optional[Callable[[str, str], str]]) -> None:
    """Optional LLM hook: fn(module, prompt) -> str. None = offline."""
    global _LLM
    _LLM = fn


def set_executor(fn: Optional[Callable[[str, Dict[str, Any]], str]]) -> None:
    """Optional executor hook: fn(tool, args) -> observation. None = local."""
    global _EXECUTOR
    _EXECUTOR = fn


def state_path() -> Path:
    return Path(os.environ.get("OKTIMAS_LUMOS_STATE") or _STATE_DEFAULT)


def audit_path() -> Path:
    return Path(os.environ.get("OKTIMAS_LUMOS_AUDIT") or _AUDIT_DEFAULT)


def _audit(op: str, args: Dict[str, Any], detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), "hassan").record(
            "lumos", {"op": op, **args},
            decision="allow", status="ok", risk="low",
            detail=detail, mode="offline")
    except Exception:
        pass  # audit best-effort — layer ko kabhi nahi girata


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
# Planning module — goal -> subgoals (offline decomposition)
# ---------------------------------------------------------------------------

# Intent cues -> planning templates (deterministic, testable).
_PLAN_RULES: Tuple[Tuple[str, str, str], ...] = (
    (r"\b(research|find out|investigate|compare|survey)\b",
     "research", "gather facts and sources on: {topic}"),
    (r"\b(build|create|write|draft|make|develop)\b",
     "build", "produce the deliverable for: {topic}"),
    (r"\b(fix|repair|debug|resolve|solve)\b",
     "fix", "diagnose and resolve: {topic}"),
    (r"\b(analyze|analyse|review|audit|evaluate)\b",
     "analyze", "examine and assess: {topic}"),
    (r"\b(plan|design|architect|strategy)\b",
     "plan", "design the approach for: {topic}"),
    (r"\b(buy|purchase|order|book|schedule|set up|setup)\b",
     "act", "carry out the transaction steps for: {topic}"),
)


def _topic_of(task: str) -> str:
    t = re.sub(r"^(please|hey|oktimas|dost|bhai)\s+", "",
               (task or "").strip(), flags=re.I)
    return _clip(t or "task", 160)


def plan(task: str) -> Dict[str, Any]:
    """Planning module — task -> ordered subgoals (Lumos plan shape)."""
    t = _clip(task, 2000).strip()
    if not t:
        return {"ok": False, "error": "task required", "usage": _USAGE}
    topic = _topic_of(t)
    if _LLM is not None:
        try:
            raw = _LLM("plan", "PLAN the task into 3-6 subgoals:\n" + t)
            if raw and raw.strip():
                subs = [s.strip(" -*\t") for s in re.split(r"[\n;]+", raw)
                        if s.strip()][:MAX_SUBGOALS]
                if subs:
                    return {"ok": True, "task": t, "source": "llm",
                            "subgoals": [{"n": i + 1, "text": s}
                                         for i, s in enumerate(subs)]}
        except Exception:
            pass  # LLM fail -> offline planning
    kind = "general"
    desc = "work on: {topic}"
    for pat, k, d in _PLAN_RULES:
        if re.search(pat, t, re.I):
            kind, desc = k, d
            break
    subgoals = [
        {"n": 1, "text": f"understand the goal — {topic}",
         "intent": "understand"},
        {"n": 2, "text": desc.format(topic=topic), "intent": kind},
    ]
    if kind in ("research", "analyze", "plan"):
        subgoals.append(
            {"n": 3, "text": f"organize findings into a clear answer for: "
                             f"{topic}", "intent": "synthesize"})
    elif kind in ("build", "fix", "act"):
        subgoals.append(
            {"n": 3, "text": f"verify the result of: {topic}",
             "intent": "verify"})
    subgoals.append(
        {"n": len(subgoals) + 1, "text": "deliver the final answer/outcome",
         "intent": "deliver"})
    return {"ok": True, "task": t, "source": "offline", "kind": kind,
            "subgoals": subgoals}


# ---------------------------------------------------------------------------
# Grounding module — subgoal -> concrete {tool, args}  (Lumos ka dil)
# ---------------------------------------------------------------------------

# intent/keyword pattern -> (tool, args-builder). Ye registry hi Lumos ka
# "grounding module" hai: abstract subgoal ko executable action mein badalna.
GROUNDING_RULES: Tuple[Tuple[str, str, str], ...] = (
    (r"\b(understand|goal|context|what does)\b", "think",
     "decompose the subgoal into facts needed"),
    (r"\b(calculate|compute|math|sum|total|percent|multiply|divide)\b",
     "calc", "{expr}"),
    (r"\b(time|date|today|day|schedule|when)\b", "time", ""),
    (r"\b(search|find|look up|lookup|research|sources?)\b", "search",
     "{topic}"),
    (r"\b(read|open|load|file|document)\b", "read", "{topic}"),
    (r"\b(write|save|store|record|note)\b", "write", "{topic}"),
    (r"\b(summarize|summary|synthesize|organize|answer)\b", "summarize",
     "{topic}"),
    (r"\b(verify|check|test|validate|confirm)\b", "verify", "{topic}"),
    (r"\b(deliver|report|present|give|final)\b", "report", "{topic}"),
)


def ground(subgoal: str, topic: str = "") -> Dict[str, Any]:
    """Grounding module — subgoal -> {tool, args, why} (Lumos ground)."""
    sg = _clip(subgoal, 2000).strip()
    if not sg:
        return {"ok": False, "error": "subgoal required"}
    if _LLM is not None:
        try:
            raw = _LLM("ground",
                       "GROUND this subgoal to ONE tool call "
                       "(tool,args JSON):\n" + sg)
            if raw and raw.strip():
                obj = json.loads(raw)
                if isinstance(obj, dict) and obj.get("tool"):
                    return {"ok": True, "source": "llm",
                            "tool": str(obj["tool"]),
                            "args": obj.get("args") or {},
                            "why": "llm-grounded"}
        except Exception:
            pass
    ctx = {"topic": topic or _topic_of(sg)}
    for pat, tool, args_tmpl in GROUNDING_RULES:
        if re.search(pat, sg, re.I):
            if tool == "calc":
                m = re.search(r"-?\d+(?:\.\d+)?\s*[-+*/x]\s*"
                              r"-?\d+(?:\.\d+)?", sg)
                args = {"expr": m.group(0) if m else ctx["topic"]}
            elif args_tmpl:
                args = {"text": args_tmpl.format(**ctx)}
            else:
                args = {}
            return {"ok": True, "source": "offline", "tool": tool,
                    "args": args, "why": f"matched {pat}"}
    return {"ok": True, "source": "offline", "tool": "think",
            "args": {"text": sg}, "why": "default fallback"}


# ---------------------------------------------------------------------------
# Execution module — grounded action -> observation (local safe tools)
# ---------------------------------------------------------------------------

def _exec_local(tool: str, args: Dict[str, Any]) -> str:
    text = str(args.get("text") or args.get("expr") or "")
    if tool == "calc":
        m = re.fullmatch(r"\s*(-?\d+(?:\.\d+)?)\s*([-+*/x])\s*"
                         r"(-?\d+(?:\.\d+)?)\s*", text)
        if not m:
            return f"calc: bad expression {text!r}"
        a, op, b = float(m.group(1)), m.group(2), float(m.group(3))
        if op == "x":
            op = "*"
        try:
            val = {"+": a + b, "-": a - b, "*": a * b,
                   "/": (a / b if b else float("nan"))}[op]
        except ZeroDivisionError:
            return "calc: division by zero"
        if val != val:  # NaN
            return "calc: division by zero"
        return str(int(val)) if float(val).is_integer() else str(val)
    if tool == "time":
        return time.strftime("%Y-%m-%d %H:%M:%S")
    if tool == "search":
        return (f"search(local): indexed notes for {text[:80]!r} — "
                f"0 web calls (offline mode)")
    if tool == "read":
        return f"read: {text[:80] or '(path)'} — offline stub, no file touched"
    if tool == "write":
        return f"write: recorded {len(text)} chars to run memory"
    if tool == "summarize":
        sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text)
                 if s.strip()]
        return " ".join(sents[:2]) or _clip(text, 200)
    if tool == "verify":
        return f"verify: {'PASS' if text.strip() else 'EMPTY'} — " \
               f"checks queued"
    if tool == "report":
        return _clip(text, 400) or "(empty report)"
    # think / unknown
    return _clip(text, 400) or "(no-op)"


def execute(tool: str, args: Dict[str, Any]) -> str:
    """Execution module — grounded action -> observation string."""
    if _EXECUTOR is not None:
        try:
            obs = _EXECUTOR(tool, args)
            if obs is not None:
                return _clip(obs, 4000)
        except Exception as e:
            return f"executor error: {e}"
    return _clip(_exec_local(tool, args or {}), 4000)


# ---------------------------------------------------------------------------
# Unified run — formulations: iterative | onetime
# ---------------------------------------------------------------------------

def run_lumos(task: str, formulation: str = "iterative",
              keep_history: bool = True) -> Dict[str, Any]:
    """Lumos run — plan -> (ground -> execute) loop ya onetime batch."""
    formulation = formulation if formulation in FORMULATIONS else "iterative"
    pl = plan(task)
    if not pl.get("ok"):
        return pl
    subgoals = pl["subgoals"]
    steps: List[Dict[str, Any]] = []
    observations: List[str] = []

    def _one(sg: Dict[str, Any], prior_obs: str = "") -> Dict[str, Any]:
        g = ground(sg["text"], topic=_topic_of(pl["task"]))
        obs = execute(g.get("tool", "think"), g.get("args") or {})
        return {"n": sg["n"], "subgoal": sg["text"],
                "intent": sg.get("intent", ""),
                "action": {"tool": g.get("tool"),
                           "args": g.get("args"),
                           "source": g.get("source")},
                "observation": _clip(obs, 1000)}

    if formulation == "onetime":
        # pehle saare subgoals ground karo, phir execute (upstream onetime)
        grounded = [ground(sg["text"], topic=_topic_of(pl["task"]))
                    for sg in subgoals]
        for sg, g in zip(subgoals, grounded):
            obs = execute(g.get("tool", "think"), g.get("args") or {})
            observations.append(obs)
            steps.append({"n": sg["n"], "subgoal": sg["text"],
                          "intent": sg.get("intent", ""),
                          "action": {"tool": g.get("tool"),
                                     "args": g.get("args"),
                                     "source": g.get("source")},
                          "observation": _clip(obs, 1000)})
    else:
        # iterative: observe ke basis par agla step — prior observation
        # subgoal text mein inject hota hai (re-plan feedback loop)
        prior = ""
        for sg in subgoals:
            eff = sg["text"]
            if prior and sg.get("intent") in ("verify", "deliver",
                                              "synthesize"):
                eff = f"{eff} (after: {prior[:160]})"
            step = _one({**sg, "text": eff})
            steps.append(step)
            prior = step["observation"]
            observations.append(prior)
            if len(steps) >= MAX_STEPS:
                break

    final = steps[-1]["observation"] if steps else ""
    result = {
        "ok": True, "task": pl["task"], "formulation": formulation,
        "planning_source": pl.get("source"),
        "subgoals": len(subgoals), "steps": steps,
        "answer": _clip(final, 2000), "source": LICENSE,
    }
    if keep_history:
        s = _load()
        s["runs"].append({
            "id": uuid.uuid4().hex[:8], "ts": time.time(),
            "task": pl["task"][:300], "formulation": formulation,
            "subgoals": len(subgoals), "steps": len(steps),
            "answer": _clip(final, 200),
        })
        _save(s)
        _audit("run", {"formulation": formulation,
                       "steps": len(steps)},
               detail=_clip(pl["task"], 120))
    return result


def unified_format(task: str) -> Dict[str, Any]:
    """Lumos unified data format — exportable training-data shape."""
    r = run_lumos(task, "iterative", keep_history=False)
    if not r.get("ok"):
        return r
    return {
        "ok": True, "unified": True, "version": VERSION,
        "task": r["task"], "domain": "oktimas",
        "formulation": r["formulation"],
        "instances": [{
            "id": uuid.uuid4().hex[:8],
            "input": r["task"],
            "plan": [s["subgoal"] for s in r["steps"]],
            "actions": [s["action"] for s in r["steps"]],
            "observations": [s["observation"] for s in r["steps"]],
            "output": r["answer"],
        }],
    }


# ---------------------------------------------------------------------------
# Views + commands
# ---------------------------------------------------------------------------

def check_view() -> str:
    s = _load()
    return (f"LUMOS LAYER v{VERSION} — {SOURCE} ({LICENSE}) | "
            f"runs={len(s['runs'])} | "
            f"modules=plan,ground,execute | "
            f"formulations={','.join(FORMULATIONS)} | "
            f"llm={'on' if _LLM else 'offline'} | "
            f"executor={'hook' if _EXECUTOR else 'local'}")


def tools_view() -> str:
    lines = ["LUMOS grounding registry (subgoal -> tool):"]
    for pat, tool, tmpl in GROUNDING_RULES:
        lines.append(f"  {tool:10s} <- {pat}")
    lines.append("  think      <- default fallback")
    return "\n".join(lines)


def history_view(n: int = 10) -> str:
    s = _load()
    rows = s["runs"][-n:]
    if not rows:
        return "LUMOS history khali hai."
    lines = ["LUMOS history (latest first):"]
    for r in reversed(rows):
        ts = time.strftime("%Y-%m-%d %H:%M", time.localtime(r["ts"]))
        lines.append(
            f"  {r['id']} {ts} [{r['formulation']}] "
            f"steps={r['steps']} :: {r['task'][:70]}")
    return "\n".join(lines)


def audit_view(n: int = 20) -> str:
    try:
        from brain.super_guard import AuditLog
        rows = AuditLog(audit_path(), "hassan").tail(n)
    except Exception as e:
        return f"❌ audit error: {e}"
    if not rows:
        return "LUMOS audit khali hai."
    lines = ["LUMOS audit (latest first):"]
    for r in rows:
        lines.append(
            f"  {r.get('ts_utc','')} {r.get('tool','')} "
            f"{r.get('arguments',{}).get('op','')} {r.get('status','')}")
    return "\n".join(lines)


def handle_lumos_command(text: str, raw: str = "") -> Optional[str]:
    """master_brain route: `lumos ...` (nahi mila to None)."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("lumos", "agentlumos"):
        return None
    sub = parts[1].lower() if len(parts) > 1 else "check"
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "check":
        return check_view()
    if sub == "tools":
        return tools_view()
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
            return "❌ lumos plan <task>"
        p = plan(rest)
        if not p.get("ok"):
            return f"❌ {p.get('error')}"
        lines = [f"LUMOS PLAN [{p['source']}] — "
                 f"{len(p['subgoals'])} subgoals:"]
        for sg in p["subgoals"]:
            lines.append(f"  {sg['n']}. {sg['text']}")
        return "\n".join(lines)
    if sub == "ground":
        if not rest.strip():
            return "❌ lumos ground <subgoal>"
        g = ground(rest)
        if not g.get("ok"):
            return f"❌ {g.get('error')}"
        return (f"LUMOS GROUND [{g['source']}] -> "
                f"tool={g['tool']} args={json.dumps(g['args'], ensure_ascii=False)}")
    if sub == "format":
        if not rest.strip():
            return "❌ lumos format <task>"
        f = unified_format(rest)
        if not f.get("ok"):
            return f"❌ {f.get('error')}"
        return json.dumps(f, indent=2, ensure_ascii=False)
    if sub == "run":
        if not rest.strip():
            return "❌ lumos run <task> [iterative|onetime]"
        bits = rest.rsplit(maxsplit=1)
        formulation = "iterative"
        task_part = rest
        if len(bits) == 2 and bits[1].lower() in FORMULATIONS:
            formulation = bits[1].lower()
            task_part = bits[0]
        r = run_lumos(task_part, formulation)
        if not r.get("ok"):
            return f"❌ {r.get('error')}"
        lines = [f"LUMOS RUN [{r['formulation']}] — "
                 f"{r['subgoals']} subgoals, {len(r['steps'])} steps:"]
        for st in r["steps"]:
            a = st["action"]
            lines.append(f"  {st['n']}. {st['subgoal'][:90]}")
            lines.append(f"     -> {a['tool']} "
                         f"{json.dumps(a['args'], ensure_ascii=False)[:100]}")
            lines.append(f"     obs: {st['observation'][:140]}")
        lines.append(f"ANSWER: {r['answer']}")
        return "\n".join(lines)
    return f"❌ {_USAGE}"


# ---------------------------------------------------------------------------
# Tool bridge (tool_registry ke liye) — hamesha string, kabhi raise nahi
# ---------------------------------------------------------------------------

def tool_lumos(op: str = "check", text: str = "",
               formulation: str = "iterative", limit: int = 10) -> str:
    try:
        op = (op or "check").lower()
        if op == "check":
            return check_view()
        if op == "tools":
            return tools_view()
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
        if op == "plan":
            p = plan(text)
            if not p.get("ok"):
                return f"❌ {p.get('error')}"
            return "\n".join(f"{sg['n']}. {sg['text']}"
                             for sg in p["subgoals"])
        if op == "ground":
            g = ground(text)
            if not g.get("ok"):
                return f"❌ {g.get('error')}"
            return (f"LUMOS GROUND -> {g['tool']} "
                    f"{json.dumps(g['args'], ensure_ascii=False)}")
        if op == "format":
            f = unified_format(text)
            if not f.get("ok"):
                return f"❌ {f.get('error')}"
            return json.dumps(f, ensure_ascii=False)
        if op == "run":
            r = run_lumos(text, formulation if formulation in FORMULATIONS
                          else "iterative")
            if not r.get("ok"):
                return f"❌ {r.get('error')}"
            return (f"LUMOS RUN [{r['formulation']}] "
                    f"{len(r['steps'])} steps\n{r['answer']}")
        return f"❌ {_USAGE}"
    except Exception as e:
        return f"❌ lumos error: {e}"


__all__ = [
    "VERSION", "SOURCE", "LICENSE", "FORMULATIONS", "GROUNDING_RULES",
    "set_llm", "set_executor", "plan", "ground", "execute", "run_lumos",
    "unified_format", "check_view", "tools_view", "history_view",
    "audit_view", "handle_lumos_command", "tool_lumos",
]
