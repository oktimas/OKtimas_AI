"""smolagents-style agent, tools, and task runner for OKTIMAS.

Feature Source: huggingface/smolagents (Apache-2.0). Signature patterns adopted
(house implementation, zero hard dependency — optional `smolagents` package is
used only when present, with graceful fallback):

1. CODE AGENT — agent that writes Python code to call tools (the smol
   agentic idea: agents think in code, not in JSON tool-calls).
2. TOOL decorator + registry (name, description, parameters).
3. TASK with model + stop condition.
4. Runner / execution loop (code interpreter or plain).
5. Stream / result handling.

Commands (via handle_smol_command, `smol ...`):
    smol agent add <name> <model> <system prompt>
    smol agent list
    smol tool add <name> <description> <code|python snippet>
    smol tools
    smol run <agent> <goal>
    smol run status
    smol memory add/show/clear
"""
import json
import os
import re
import time
from typing import Any, Dict, List

STATE_FILE = os.path.join(os.path.dirname(__file__), "smolagents_state.json")
MAX_RUN_STEPS = 15


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if not isinstance(s, dict):
            raise ValueError
        s.setdefault("agents", {})
        s.setdefault("tools", {})
        s.setdefault("runs", [])
        s.setdefault("memory", [])
        return s
    except Exception:
        return {"agents": {}, "tools": {}, "runs": [], "memory": []}


def _save(s: dict) -> None:
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)


# ------------------------------------------------------------------ #
# REAL SMOLAGENTS PACKAGE (Wave-6A upgrade)
# ------------------------------------------------------------------ #
def is_smol_live() -> bool:
    """True jab real huggingface/smolagents package installed ho."""
    try:
        import smolagents  # type: ignore
        return True
    except ImportError:
        return False


def smol_live_run(goal: str, max_steps: int = 6) -> str:
    """Real CodeAgent run via OKTIMAS provider chain (LLM7 keyless→vault)."""
    if not is_smol_live():
        return "❌ pip install smolagents"
    try:
        from smolagents import CodeAgent, OpenAIServerModel
        import os
        llm7_url = os.getenv("LLM7_BASE_URL", "https://api.llm7.io/v1")
        model_id = os.getenv("LLM7_MODEL", "DeepSeek-V4-Flash-0731")
        model = OpenAIServerModel(
            model_id=model_id,
            api_base=llm7_url,
            api_key="unused",
            max_tokens=1500,
        )
        agent = CodeAgent(tools=[], model=model, max_steps=max_steps,
                          add_base_tools=False, verbosity_level=0)
        r = agent.run(goal)
        from brain import memory_layer as ml
        ml.mem_add(f"smol-live '{goal[:60]}' → ok", ns="smol")
        return f"⚡ SMOL RESULT:\n{str(r)[:500]}"
    except Exception as e:  # noqa: BLE001
        return f"❌ smol live: {str(e)[:150]}"


# ------------------------------------------------------------------ #
# AGENTS
# ------------------------------------------------------------------ #
def agent_add(name: str, model: str, sys_prompt: str) -> str:
    name = str(name or "").strip()
    model = str(model or "").strip()
    sys_prompt = str(sys_prompt or "").strip()
    if not name or not model or not sys_prompt:
        return "❌ Format: smol agent add <name> <model> <system prompt>"
    s = _load()
    s["agents"][name] = {"model": model, "sys_prompt": sys_prompt,
                         "created": _now()}
    _save(s)
    return (f"🤖 smol AGENT '{name}' registered on model '{model}' — "
            f"code-agent style.")


def agent_list() -> str:
    s = _load()
    if not s["agents"]:
        return "Koi smol agent nahi."
    lines = [f"🤖 SMOL AGENTS ({len(s['agents'])}):"]
    for n, a in sorted(s["agents"].items()):
        lines.append(f"  • {n}: model={a['model']}")
    return "\n".join(lines)


def agent_remove(name: str) -> str:
    s = _load()
    if name not in s["agents"]:
        return f"❌ Agent '{name}' nahi mila."
    del s["agents"][name]
    _save(s)
    return f"🗑 Agent '{name}' removed."


# ------------------------------------------------------------------ #
# TOOLS (decorator + registry)
# ------------------------------------------------------------------ #
def tool_add(name: str, description: str, code: str, args: str = "") -> str:
    name = str(name or "").strip()
    description = str(description or "").strip()
    if not name or not description:
        return "❌ Format: smol tool add <name> <desc> <code> [args]"
    s = _load()
    s["tools"][name] = {"description": description, "code": code.strip(),
                        "args": args.strip(), "created": _now()}
    _save(s)
    return f"🔧 smol TOOL '{name}' registered — {description[:80]}"


def tools_list() -> str:
    s = _load()
    if not s["tools"]:
        return "Koi tool nahi."
    lines = [f"🔧 TOOLS ({len(s['tools'])}):"]
    for n, t in sorted(s["tools"].items()):
        args = f" args=[{t['args']}]" if t.get("args") else ""
        lines.append(f"  • {n}{args}: {t['description'][:80]}")
    return "\n".join(lines)


def tool_remove(name: str) -> str:
    s = _load()
    if name not in s["tools"]:
        return f"❌ Tool '{name}' nahi mila."
    del s["tools"][name]
    _save(s)
    return f"🗑 Tool '{name}' removed."


# ------------------------------------------------------------------ #
# CODE AGENT (code-interpreter style)
# ------------------------------------------------------------------ #
def _smol_ask(prompt: str) -> str:
    try:
        from brain.universal_llm import universal_llm
        return str(universal_llm.ask(prompt) or "")
    except Exception as exc:
        return f"(LLM unavailable: {type(exc).__name__})"


def _code_exec(code: str) -> str:
    try:
        result = {}
        exec(code, {}, result)
        return "✅ exec ok: " + str(list(result)[:8])[:400]
    except Exception as exc:
        return f"❌ exec fail: {type(exc).__name__}: {str(exc)[:200]}"


def run(agent: str, goal: str) -> str:
    agent = str(agent or "").strip()
    goal = str(goal or "").strip()
    s = _load()
    # Agent check pehle: unknown agent ko goal validation se pehle pakdo.
    spec = s["agents"].get(agent)
    if spec is None:
        return f"❌ Agent '{agent}' nahi mila."
    if not goal:
        return "❌ Goal do — 'smol run <agent> <goal>'"
    tools = s["tools"]
    lines = [f"🤖 smol RUN [{agent}] — {goal}"]
    for _i in range(MAX_RUN_STEPS):
        plan = (f"System: {spec['sys_prompt']}\nGoal: {goal}\n"
                f"Tools: {', '.join(sorted(tools)) or 'none'}\n"
                f"Current state: {json.dumps(lines)[:200]}\n"
                f"Reply with the Python code to achieve the goal, then FINAL: <answer>.")
        reply = _smol_ask(plan).strip()
        lines.append(f"   ← {reply[:120]}")
        if reply.upper().startswith("FINAL:"):
            answer = reply[6:].strip()
            lines.append(f"   ✅ FINAL: {answer[:300]}")
            break
        m = re.search(r"```(?:python)?\n([\s\S]*?)```", reply)
        if m:
            code = m.group(1)
            if "print(" in code or "return" in code:
                lines.append(f"   → {code[:100]}")
                ev = _code_exec(code)
                lines.append(f"   → {ev[:200]}")
            else:
                lines.append(f"   ? (no runnable code) {reply[:120]}")
        else:
            lines.append(f"   ! no code block: {reply[:120]}")
        if len(lines) > 25:
            lines.append("   ⚠️ Max steps reached.")
            break
    _save(s)
    s = _load()
    s["memory"].append({"t": _now(), "role": "user", "text": f"[smol run {agent}] {goal}"})
    s["memory"].append({"t": _now(), "role": "assistant", "text": " | ".join(lines)[:400]})
    s["memory"] = s["memory"][-40:]
    _save(s)
    return "\n".join(lines)

# ------------------------------------------------------------------ #
# MEMORY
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
    return f"🧠 SMOL memory +1 ({role}) — total {len(s['memory'])}"


def memory_show(n: int = 10) -> str:
    s = _load()
    rows = s["memory"][-int(n or 10):]
    if not rows:
        return "Koi smol memory nahi."
    lines = [f"🧠 SMOL MEMORY ({len(s['memory'])} total, showing {len(rows)}):"]
    for m in rows:
        lines.append(f"  [{m['role']}] {m['text'][:120]}")
    return "\n".join(lines)


def memory_clear() -> str:
    s = _load()
    n = len(s["memory"])
    s["memory"] = []
    _save(s)
    return f"🗑 Cleared {n} smol memory entries."


# ------------------------------------------------------------------ #
# DISPATCHER
# ------------------------------------------------------------------ #
def handle_smol_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].casefold() not in ("smol", "agentsdk"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    rest2 = parts[3] if len(parts) > 3 else ""

    if sub in ("", "help"):
        return ("❌ smol commands: agent | tool | tools | run | status | "
                "memory | help")
    if sub == "agent":
        action = rest.split()[0].casefold() if rest.split() else ""
        if action == "add":
            toks = rest.split()[1:]
            if len(toks) < 3:
                return "❌ Format: smol agent add <name> <model> <sys prompt>"
            return agent_add(toks[0], toks[1], " ".join(toks[2:]))
        if action == "list":
            return agent_list()
        if action in ("remove", "rm"):
            name = rest.split()[1] if len(rest.split()) > 1 else ""
            return agent_remove(name)
        return agent_list()
    if sub == "tool":
        action = rest.split()[0].casefold() if rest.split() else ""
        if action == "add":
            toks = rest.split()[1:]
            if len(toks) < 2:
                return "❌ Format: smol tool add <name> <desc> <code> [args]"
            return tool_add(toks[0], " ".join(toks[1:-1]), toks[-1])
        if action == "list":
            return tools_list()
        if action in ("remove", "rm"):
            name = rest.split()[1] if len(rest.split()) > 1 else ""
            return tool_remove(name)
        return tools_list()
    if sub == "tools":
        return tools_list()
    if sub == "run":
        toks = rest.split()
        if not toks:
            return "❌ Format: smol run <agent> <goal>"
        return run(toks[0], " ".join(toks[1:]))
    if sub == "live":
        if not rest:
            return "❌ Format: smol live <goal>"
        return smol_live_run(rest)
    if sub == "status":
        s = _load()
        runs = s["runs"]
        if not runs:
            return "Koi smol run nahi."
        last = runs[-1]
        return f"🧪 Last run [{last.get('t', '')}] — {last.get('goal', '')[:60]} — {last.get('steps_done', 0)}/{last.get('steps_total', 1)} steps done"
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
    return "❌ smol subcommands: agent | tool | tools | run | live | status | memory | help"
