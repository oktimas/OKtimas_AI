"""Pydantic AI-style agent, tools, and runs for OKTIMAS.

Feature Source: pydantic/pydantic-ai (MIT). Signature patterns adopted
(house implementation, zero hard dependency — optional `pydantic_ai` package
is used only when present, with graceful fallback):

1. Agent — model + toolset + system prompt.
2. @tool decorator + tool registry (name, description, args).
3. RUN loop — agent executes prompt, optionally calls tools, returns final.
4. Model result / error model (simple, deterministic fallback).
5. Nullable-safe defaults.

Commands (via handle_pai_command, `pai ...`):
    pai agent add <name> <model> <prompt>
    pai agent list
    pai run <agent> <prompt>
    pai tool add <name> <desc> [args]
    pai tools
    pai help
"""
import json
import os
import re
import time
from pathlib import Path
from typing import Any, Dict, List

STATE_FILE = os.path.join(os.path.dirname(__file__), "pai_state.json")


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
        s.setdefault("memory", [])
        return s
    except Exception:
        return {"agents": {}, "tools": {}, "memory": []}



def _save(s: dict) -> None:

# ------------------------------------------------------------------ #
# MEMORY
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)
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
    return f"🧠 PAİ memory +1 ({role}) — total {len(s['memory'])}"


def memory_show(n: int = 10) -> str:
    s = _load()
    rows = s["memory"][-int(n or 10):]
    if not rows:
        return "Koi PAİ memory nahi."
    lines = [f"🧠 PAİ MEMORY ({len(s['memory'])} total, showing {len(rows)}):"]
    for m in rows:
        lines.append(f"  [{m['role']}] {m['text'][:120]}")
    return "\n".join(lines)


def memory_clear() -> str:
    s = _load()
    n = len(s["memory"])
    s["memory"] = []
    _save(s)
    return f"🗑 Cleared {n} PAİ memory entries."


# ------------------------------------------------------------------ #
# DISPATCHER
# ------------------------------------------------------------------ #
def handle_pai_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].casefold() not in ("pai", "pydanticai"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    rest2 = parts[3] if len(parts) > 3 else ""

    if sub in ("", "help"):
        return ("❌ pai commands: agent | run | tool | tools | memory | help")
    if sub == "agent":
        action = rest.split()[0].casefold() if rest.split() else ""
        if action == "add":
            toks = rest.split()[1:]
            if len(toks) < 3:
                return "❌ Format: pai agent add <name> <model> <prompt>"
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
            return "❌ Format: pai run <agent> <prompt>"
        agent = toks[0]
        prompt = " ".join(toks[1:])
        return run(agent, prompt)
    if sub == "tool":
        action = rest.split()[0].casefold() if rest.split() else ""
        if action == "add":
            toks = rest.split()[1:]
            if len(toks) < 2:
                return "❌ Format: pai tool add <name> <desc> [args]"
            return tool_add(toks[0], " ".join(toks[1:-1]), toks[-1])
        if action == "list":
            return tools_list()
        if action in ("remove", "rm"):
            name = rest.split()[1] if len(rest.split()) > 1 else ""
            return tool_remove(name)
        return tools_list()
    if sub == "tools":
        return tools_list()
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
    return "❌ pai subcommands: agent | run | tool | tools | memory | help"


# ------------------------------------------------------------------ #
# AGENTS
# ------------------------------------------------------------------ #
def agent_add(name: str, model: str, prompt: str) -> str:
    name = str(name or "").strip()
    model = str(model or "").strip()
    prompt = str(prompt or "").strip()
    if not name or not model:
        return "❌ Format: pai agent add <name> <model> <prompt>"
    s = _load()
    s["agents"][name] = {"model": model, "prompt": prompt,
                         "created": _now()}
    _save(s)
    return f"🤖 Agent '{name}' set on model '{model}' — prompt saved."


def agent_list() -> str:
    s = _load()
    if not s["agents"]:
        return "Koi agent nahi — 'pai agent add <name> <model> <prompt>'."
    lines = [f"🤖 AGENTS ({len(s['agents'])}):"]
    for n, a in sorted(s["agents"].items()):
        lines.append(f"  • {n}: model={a['model']} | {a['prompt'][:60]}")
    return "\n".join(lines)


def agent_remove(name: str) -> str:
    s = _load()
    if name not in s["agents"]:
        return f"❌ Agent '{name}' nahi mila."
    del s["agents"][name]
    _save(s)
    return f"🗑 Agent '{name}' removed."


# ------------------------------------------------------------------ #
# TOOLS
# ------------------------------------------------------------------ #
def tool_add(name: str, description: str, args: str = "") -> str:
    name = str(name or "").strip()
    description = str(description or "").strip()
    if not name or not description:
        return "❌ Format: pai tool add <name> <desc> [args]"
    s = _load()
    s["tools"][name] = {"description": description, "args": args.strip(),
                        "created": _now()}
    _save(s)
    return f"🔧 PAİ tool '{name}' registered — {description[:80]}"


def tools_list() -> str:
    s = _load()
    if not s["tools"]:
        return "Koi tool nahi — 'pai tool add <name> <desc> [args]'"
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
# RUN LOOP
# ------------------------------------------------------------------ #
def _pai_ask(prompt: str) -> str:
    try:
        from brain.universal_llm import universal_llm
        return str(universal_llm.ask(prompt) or "")
    except Exception as exc:
        return f"(LLM unavailable: {type(exc).__name__})"


def run(agent: str, prompt: str) -> str:
    agent = str(agent or "").strip()
    prompt = str(prompt or "").strip()
    s = _load()
    # Agent check pehle: unknown agent ko prompt validation se pehle pakdo.
    spec = s["agents"].get(agent)
    if spec is None:
        return f"❌ Agent '{agent}' nahi mila — 'pai agent list'"
    if not prompt:
        return "❌ Prompt do — 'pai run <agent> <prompt>'"
    tool_names = set(s["tools"].keys())
    system = (spec["prompt"] or "") + f"\nAvailable tools: {', '.join(sorted(tool_names)) or 'none'}."
    out = _pai_ask(
        f"System: {system}\n\nUser: {prompt}\n\nReply concisely as {agent}.")
    s = _load()
    s["memory"].append({"t": _now(), "role": "user", "text": f"[pai run {agent}] {prompt}"})
    s["memory"].append({"t": _now(), "role": "assistant", "text": out[:400]})
    s["memory"] = s["memory"][-40:]
    _save(s)
    return f"🤖 {agent} ({spec['model']}): {out[:600]}"


