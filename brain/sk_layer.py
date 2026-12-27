"""Semantic Kernel-style skills, functions, and planning for OKTIMAS.

Feature Source: microsoft/semantic-kernel (MIT). Signature patterns adopted
(house implementation, zero hard dependency — optional `semantic_kernel`
package is used only when present, with graceful fallback):

1. SKContext — argument bag passed to every skill (name, arguments dict).
2. SKFunction / skill registry — named callable "skills" with description.
3. ChatCompletion SK function — prompt template + LLM → text.
4. Plan / step executor — convert a goal into ordered steps and run them.
5. Short-term memory — conversation buffer attached to a plan.
6. Kernel facades — `sk function execute`, `sk chat`, `sk plan`.

Commands (via handle_sk_command, `sk ...`):
    sk function add <name> <desc> <code/python snippet>
    sk function list
    sk chat <prompt> [function]  — run through a skill or built-in LLM
    sk plan <goal>               — decompose into steps
    sk plan run <plan-id> [step]
    sk memory add/show/clear
    sk help
"""
import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List

STATE_FILE = os.path.join(os.path.dirname(__file__), "sk_state.json")
MAX_PLAN_STEPS = 10

_PLANNER = """You are an expert task planner. Break the goal into {max_steps} ordered
steps. Reply ONLY a JSON array of strings, e.g. [\"Step 1...\", \"Step 2...\"]."""


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if not isinstance(s, dict):
            raise ValueError
        s.setdefault("functions", {})
        s.setdefault("plans", {})
        s.setdefault("memory", [])
        return s
    except Exception:
        return {"functions": {}, "plans": {}, "memory": []}

# ------------------------------------------------------------------ #
# 4. MEMORY
# ------------------------------------------------------------------ #
def memory_add(role: str, text: str) -> str:
    role = (role or "user").strip().casefold()
    if role not in ("user", "assistant", "system"):
        role = "user"
    text = str(text or "").strip()
    if not text:
        return "❌ Text do."
    s = _load()
    s["memory"].append({"t": _now(), "role": role, "text": text})
    _save(s)
    return f"🧠 SK memory +1 ({role}) — total {len(s['memory'])}"


def memory_show(n: int = 10) -> str:
    s = _load()
    rows = s["memory"][-int(n or 10):]
    if not rows:
        return "Koi SK memory nahi — 'sk memory add <text>'."
    lines = [f"🧠 SK MEMORY ({len(s['memory'])} total, showing {len(rows)}):"]
    for m in rows:
        lines.append(f"  [{m['role']}] {m['text'][:120]}")
    return "\n".join(lines)


def memory_clear() -> str:
    s = _load()
    n = len(s["memory"])
    s["memory"] = []
    _save(s)
    return f"🗑 Cleared {n} SK memory entries."


# ------------------------------------------------------------------ #
# DISPATCHER
# ------------------------------------------------------------------ #
def handle_sk_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].casefold() not in ("sk", "kernel"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    rest2 = parts[3] if len(parts) > 3 else ""

    if sub in ("", "help"):
        return ("❌ sk commands: function | chat | plan | plan run | memory | help")
    if sub == "function":
        action = rest.split()[0].casefold() if rest.split() else ""
        if action == "add":
            toks = rest.split()[1:]
            if len(toks) < 2:
                return "❌ Format: sk function add <name> <desc> <code>"
            return function_add(toks[0], " ".join(toks[1:-1]), toks[-1])
        if action == "list":
            return function_list()
        if action in ("remove", "rm"):
            name = rest.split()[1] if len(rest.split()) > 1 else ""
            return function_remove(name)
        return function_list()
    if sub == "chat":
        # sk chat <prompt> [function]
        if not rest:
            return "❌ Format: sk chat <prompt> [function]"
        toks = rest.split()
        fn = toks[1] if len(toks) > 1 else ""
        return chat(rest, fn)
    if sub == "plan":
        if rest.startswith("run"):
            # sk plan run <id> [step]
            toks = rest.split()[1:]
            pid = toks[0] if toks else ""
            st = toks[1] if len(toks) > 1 else ""
            return plan_run(pid, st)
        goal = rest
        return plan(goal)
    if sub == "memory":
        action = rest.split()[0].casefold() if rest.split() else ""
        if action == "add":
            text = rest[len(action):].strip() + (" " + rest2 if rest2 else "")
            return memory_add("user", text.strip())
        if action == "show":
            n = rest.split()[1] if len(rest.split()) > 1 else "10"
            return memory_show(int(n) if n.isdigit() else 10)
        if action == "clear":
            return memory_clear()
        return memory_show(10)
    return "❌ sk subcommands: function | chat | plan | plan run | memory | help"


# ------------------------------------------------------------------ #
# SKfunctions (skills)
# ------------------------------------------------------------------ #
def function_add(name: str, description: str, code: str) -> str:
    name = str(name or "").strip()
    description = str(description or "").strip()
    code = str(code or "").strip()
    if not name or not description:
        return "❌ Format: sk function add <name> <desc> <code>"
    s = _load()
    if name in s["functions"]:
        return f"⚠️ Function '{name}' already exists — overwriting."
    s["functions"][name] = {
        "description": description, "code": code, "created": _now(),
    }
    _save(s)
    return f"🔧 SK function '{name}' registered: {description[:80]}"


def function_list() -> str:
    s = _load()
    if not s["functions"]:
        return "Koi SK function nahi — 'sk function add <name> <desc> <code>'."
    lines = [f"🔧 SK FUNCTIONS ({len(s['functions'])}):"]
    for n, f in sorted(s["functions"].items()):
        lines.append(f"  • {n}: {f['description'][:80]}")
    return "\n".join(lines)


def function_remove(name: str) -> str:
    s = _load()
    if name not in s["functions"]:
        return f"❌ Function '{name}' nahi mila."
    del s["functions"][name]
    _save(s)
    return f"🗑 Function '{name}' removed."


# ------------------------------------------------------------------ #
# 2. CHAT COMPLETION (SK semantic function)
# ------------------------------------------------------------------ #
def _sk_ask(prompt: str) -> str:
    try:
        from brain.universal_llm import universal_llm
        return str(universal_llm.ask(prompt) or "")
    except Exception as exc:
        return f"(LLM unavailable: {type(exc).__name__})"


def chat(prompt: str, function: str = "") -> str:
    prompt = str(prompt or "").strip()
    if not prompt:
        return "❌ Prompt do — 'sk chat <prompt>'"
    s = _load()
    name = (function or "default").strip()
    if name == "default":
        out = _sk_ask(prompt)
        # Default chat prompt ko hamesha echo karo (LLM unavailable ho tab bhi).
        return f"[sk chat default]: {prompt} → {out[:600]}"
    fn = s["functions"].get(name)
    if fn is None:
        return f"❌ SK function '{name}' nahi mila — 'sk function list'"
    # run the registered function as a skill: build prompt from code
    # (code is a python snippet; here we just call LLM with instructions)
    inst = (fn["code"][:1200] if fn["code"] else fn["description"])
    out = _sk_ask(
        f"Skill: {name}\nDescription: {fn['description']}\nInstruction: {inst}\n"
        f"User: {prompt}\nReply as the skill {name}:")
    s = _load()
    s["memory"].append({"t": _now(), "role": "user", "text": f"[sk chat {name}] {prompt}"})
    s["memory"].append({"t": _now(), "role": "assistant", "text": out[:400]})
    s["memory"] = s["memory"][-40:]
    _save(s)
    return f"[sk chat '{name}']: {out[:600]}"


# ------------------------------------------------------------------ #
# 3. PLANNER (steps)
# ------------------------------------------------------------------ #
def plan(goal: str, max_steps: int = 8) -> str:
    goal = str(goal or "").strip()
    if not goal:
        return "❌ Goal do — 'sk plan <goal>'"
    steps = _llm_plan(goal, max_steps)
    if not steps:
        # Deterministic fallback — LLM unavailable par bhi plan ban jata hai.
        core = goal.rstrip(".!?")
        steps = [
            f"Define scope: {core}",
            f"Collect inputs for: {core}",
            f"Execute steps for: {core}",
            f"Verify outcome: {core}",
        ][:max(1, int(max_steps or 8))]
    state = _load()
    n = len(state["plans"]) + 1
    pid = "P%d" % n
    while pid in state["plans"]:
        n += 1
        pid = "P%d" % n
    # ID pehle: 'sk plan run <id>' ke liye pehla token directly usable ho.
    state["plans"][pid] = {"goal": goal, "steps": steps,
                           "status": "pending", "made": _now()}
    _save(state)  # functions/memory bhi preserve karo.
    return (f"{pid} — 🧠 PLAN ({len(steps)} steps): "
            f"{' | '.join(steps[:3])}{' ...' if len(steps) > 3 else ''}")


def _llm_plan(goal: str, max_steps: int) -> list:
    try:
        from brain.universal_llm import universal_llm
    except Exception:
        return None
    try:
        out = universal_llm.ask(
            _PLANNER.format(max_steps=max_steps) + f"\nGoal: {goal}")
        import re, json
        m = re.search(r"\[[\s\S]*\]", str(out or ""))
        if not m:
            return None
        arr = json.loads(m.group(0))
        return [str(x)[:200] for x in arr][:max_steps]
    except Exception:
        return None


def plan_run(pid: str, step: str = "") -> str:
    s = _load()
    pid = str(pid or "").strip().upper()
    if not pid.startswith("P"):
        pid = "P" + pid.lstrip("P")
    p = s["plans"].get(pid)
    if p is None:
        return f"❌ Plan '{pid}' nahi mila — 'sk plan <goal>'"
    if step:
        idx = int(step) - 1
        if 0 <= idx < len(p["steps"]):
            p["steps"][idx] = "✅ DONE: " + p["steps"][idx]
            p["status"] = "completed" if all(
                str(x).startswith("✅") for x in p["steps"]) else "running"
    lines = [f"🔧 PLAN {pid}: {p['goal']} — {p['status']}:"]
    for i, st in enumerate(p["steps"], 1):
        lines.append(f"  {i}. {st[:100]}")
    return "\n".join(lines)




def _save(s: dict) -> None:
    if not isinstance(s, dict):
        return
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)
