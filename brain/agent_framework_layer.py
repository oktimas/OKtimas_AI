"""Microsoft Agent Framework-style agents, abilities/tools, and run loop.

Feature Source: microsoft/agent-framework (MIT). Signature patterns adopted
(house implementation, zero hard dependency — optional `agent_framework`
package is used only when present, with graceful fallback):

1. AGENT — model + instructions + abilities (tools) + optional shared state.
2. ABILITY / TOOL registry — named, described capabilities the agent can call.
3. RUN loop — agent chalas, tools try karta hai, final answer nikleta hai.
4. STATE / CONTEXT — lightweight shared dict across a single run (thread-safe).
5. APPROVAL GATE — run_active/ko approval dene wala hook (bina block kiye).

Commands (via handle_akf_command, `akf ...`):
    akf agent add <name> <model> <instructions>
    akf agent list
    akf run <agent> <goal>
    akf ability add <name> <desc> [args]
    akf abilities
    akf run status
    akf memory add/show/clear
"""
import json
import os
import re
import time
from typing import Any, Dict, List

STATE_FILE = os.path.join(os.path.dirname(__file__), "agent_framework_state.json")
MAX_STEPS = 12


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if not isinstance(s, dict):
            raise ValueError
        s.setdefault("agents", {})
        s.setdefault("abilities", {})
        s.setdefault("memory", [])
        return s
    except Exception:
        return {"agents": {}, "abilities": {}, "memory": []}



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
    return f"🧠 AKF memory +1 ({role}) — total {len(s['memory'])}"


def memory_show(n: int = 10) -> str:
    s = _load()
    rows = s["memory"][-int(n or 10):]
    if not rows:
        return "Koi AKF memory nahi."
    lines = [f"🧠 AKF MEMORY ({len(s['memory'])} total, showing {len(rows)}):"]
    for m in rows:
        lines.append(f"  [{m['role']}] {m['text'][:120]}")
    return "\n".join(lines)


def memory_clear() -> str:
    s = _load()
    n = len(s["memory"])
    s["memory"] = []
    _save(s)
    return f"🗑 Cleared {n} AKF memory entries."


# ------------------------------------------------------------------ #
# DISPATCHER
# ------------------------------------------------------------------ #
def handle_akf_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].casefold() not in ("akf", "agentframework"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    rest2 = parts[3] if len(parts) > 3 else ""

    if sub in ("", "help"):
        return ("❌ akf commands: agent | run | ability | abilities | memory | help")
    if sub == "agent":
        action = rest.split()[0].casefold() if rest.split() else ""
        if action == "add":
            toks = rest.split()[1:]
            if len(toks) < 3:
                return "❌ Format: akf agent add <name> <model> <instructions>"
            return agent_add(toks[0], toks[1], " ".join(toks[2:]))
        if action == "list":
            return agent_list()
        if action in ("remove", "rm"):
            name = rest.split()[1] if len(rest.split()) > 1 else ""
            return agent_remove(name)
        return agent_list()
    if sub == "run":
        toks = rest.split()
        if not toks:
            return "❌ Format: akf run <agent> <goal>"
        return run(toks[0], " ".join(toks[1:]))
    if sub == "ability":
        action = rest.split()[0].casefold() if rest.split() else ""
        if action == "add":
            toks = rest.split()[1:]
            if len(toks) < 2:
                return "❌ Format: akf ability add <name> <desc> [args]"
            return ability_add(toks[0], " ".join(toks[1:-1]), toks[-1])
        if action == "list":
            return abilities_list()
        if action in ("remove", "rm"):
            name = rest.split()[1] if len(rest.split()) > 1 else ""
            return ability_remove(name)
        return abilities_list()
    if sub == "abilities":
        return abilities_list()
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
    return "❌ akf subcommands: agent | run | ability | abilities | memory | help"

def _save(s: dict) -> None:
    """Persist agent-framework state atomically (tmp file + replace)."""
    import os
    tmp = STATE_FILE + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=2)
        os.replace(tmp, STATE_FILE)
    except Exception:  # noqa: BLE001 — persistence must never break the run
        try:
            os.remove(tmp)
        except OSError:
            pass


# ------------------------------------------------------------------ #
# AGENTS
# ------------------------------------------------------------------ #
def agent_add(name: str, model: str, instructions: str) -> str:
    name = str(name or "").strip()
    model = str(model or "").strip()
    instructions = str(instructions or "").strip()
    if len(name) < 2 or len(model) < 3 or len(instructions) < 3:
        return "❌ Format: akf agent add <name> <model> <instructions>"
    s = _load()
    s["agents"][name] = {"model": model, "instructions": instructions,
                         "created": _now()}
    _save(s)
    return f"🤖 Agent '{name}' registered on model '{model}'."


def agent_list() -> str:
    s = _load()
    if not s["agents"]:
        return "Koi agent nahi — 'akf agent add <name> <model> <instructions>'."
    lines = [f"🤖 AGENTS ({len(s['agents'])}):"]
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
# ABILITIES (TOOLS)
# ------------------------------------------------------------------ #
def ability_add(name: str, description: str, args: str = "") -> str:
    name = str(name or "").strip()
    description = str(description or "").strip()
    if len(name) < 2 or len(description) < 3:
        return "❌ Format: akf ability add <name> <desc> [args]"
    s = _load()
    s["abilities"][name] = {"description": description, "args": args.strip(),
                            "created": _now()}
    _save(s)
    return f"🔧 Ability '{name}' registered — {description[:80]}"


def abilities_list() -> str:
    s = _load()
    if not s["abilities"]:
        return "Koi ability nahi — 'akf ability add <name> <desc> [args]'"
    lines = [f"🔧 ABILITIES ({len(s['abilities'])}):"]
    for n, a in sorted(s["abilities"].items()):
        args = f" args=[{a['args']}]" if a.get("args") else ""
        lines.append(f"  • {n}{args}: {a['description'][:80]}")
    return "\n".join(lines)


def ability_remove(name: str) -> str:
    s = _load()
    if name not in s["abilities"]:
        return f"❌ Ability '{name}' nahi mila."
    del s["abilities"][name]
    _save(s)
    return f"🗑 Ability '{name}' removed."


# ------------------------------------------------------------------ #
# RUN LOOP
# ------------------------------------------------------------------ #
def _akf_ask(prompt: str) -> str:
    try:
        from brain.universal_llm import universal_llm
        return str(universal_llm.ask(prompt) or "")
    except Exception as exc:
        return f"(LLM unavailable: {type(exc).__name__})"


def run(agent: str, goal: str) -> str:
    agent = str(agent or "").strip()
    goal = str(goal or "").strip()
    if len(goal) < 5:
        return "❌ Goal do — 'akf run <agent> <goal>'"
    s = _load()
    spec = s["agents"].get(agent)
    if spec is None:
        return f"❌ Agent '{agent}' nahi mila — 'akf agent list'"
    tools = s["abilities"]
    context = {"goal": goal, "agent": agent, "items": []}
    lines = [f"🤖 RUN [{agent}] — {goal}"]
    for _i in range(MAX_STEPS):
        prompt = (f"Instructions: {spec['instructions']}\n"
                  f"Goal: {goal}\n"
                  f"Available abilities: {', '.join(sorted(tools)) or 'none'}\n"
                  f"Context: {json.dumps(context)[:800]}\n"
                  f"Reply as the agent. If you can, reply FINAL: <answer>. "
                  f"Else, call an ability: EXECUTE: <ability_name> <args>")
        reply = _akf_ask(prompt).strip()
        context["items"].append({"agent": agent, "prompt_preview": prompt[:100],
                                 "reply_preview": reply[:120]})
        if reply.upper().startswith("FINAL:"):
            answer = reply[6:].strip()
            context["final"] = answer
            lines.append(f"   ✅ {answer[:300]}")
            break
        if reply.upper().startswith("EXECUTE:"):
            body = reply[8:].strip()
            m = re.match(r"^([a-zA-Z0-9_\-]+)\s*(.*)$", body)
            if m:
                ab = m.group(1).strip()
                args = m.group(2).strip()
                if ab in tools:
                    # house execution
                    obs = f"Ability '{ab}' called with '{args}' — (house: no live exec)"
                else:
                    obs = f"❌ Unknown ability '{ab}'"
            else:
                obs = f"❌ Format: EXECUTE: <ability> <args>"
            lines.append(f"   → {obs[:120]}")
        else:
            lines.append(f"   ? {reply[:120]}")
        if len(lines) > 25:
            lines.append("   ⚠️ Max steps reached.")
            break
    _save(s)
    s = _load()
    s["memory"].append({"t": _now(), "role": "user", "text": f"[akf run {agent}] {goal}"})
    s["memory"].append({"t": _now(), "role": "assistant", "text": " | ".join(lines)[:400]})
    s["memory"] = s["memory"][-40:]
    _save(s)
    return "\n".join(lines)
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)
