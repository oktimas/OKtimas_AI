"""OpenAI Agents/Swarm pattern — agents as functions + handoffs.

Feature sources: openai/openai-agents-python + openai/swarm (both MIT).
Patterns adopted (house impl):
1. AGENT AS FUNCTION — @agent decorator registers callable agents
2. HANDOFF — agent returns Handoff(other_agent) → loop transfers control
3. INPUT GUARDRAIL — block/allow gate before agent runs
4. RUN LOOP — max 8 turns, handoff chain tracking

Commands:
    run "<prompt>" [agent]     — run-loop with handoffs
    handoffs                   — registered handoff map
    guard <text>               — input guardrail check
"""

from __future__ import annotations

import json
import os
import re

STATE_FILE = os.path.join(os.path.dirname(__file__), "oai_agents.json")
MAX_TURNS = 8

_AGENTS = {}
_HANDOFFS = {}

# Guardrail rules (input gate — openai-agents pattern)
_GUARD_DENY = re.compile(
    r"\b(delete|format|shutdown|rm\s+-rf|drop\s+table|drop\s+database|"
    r"password\s+of|api\s+key\s+of)\b", re.I)


def agent(name: str, instructions: str, handoff_to: str = ""):
    """Register an agent (decorator-style, house impl)."""
    def register(fn=None):
        _AGENTS[name] = {"instructions": instructions,
                         "handoff_to": handoff_to, "fn": fn}
        if handoff_to:
            _HANDOFFS[name] = handoff_to
        return fn
    return register


# Built-in specialists (mapeable to OKTIMAS layers)
agent("triage", "Route the request to the right specialist.")
agent("coder", "Write/fix code using OKTIMAS coding layers.",
      handoff_to="tester")
agent("tester", "Design tests for produced code.")
agent("researcher", "Research with sources via deepresearch.",
      handoff_to="analyst")
agent("analyst", "Analyze findings, extract insights.")


class Handoff:
    """Signal object — run loop transfers control on this."""
    def __init__(self, to: str, reason: str = ""):
        self.to = to
        self.reason = reason


def _agent_reply(name: str, prompt: str):
    """Agent run via house LLM."""
    try:
        from brain.universal_llm import universal_llm
    except Exception:
        return "(LLM unavailable)"
    spec = _AGENTS.get(name, {})
    reply = str(universal_llm.ask(
        f"You are {name}. {spec.get('instructions', '')}\n"
        f"Input: {prompt}\nReply concisely. If another specialist is "
        f"better suited, reply exactly: HANDOFF_TO:<agent>:<reason>")
        or "")
    m = re.match(r"HANDOFF_TO:(\w+):(.*)", reply, re.I)
    if m and m.group(1).casefold() in _AGENTS:
        return Handoff(m.group(1).casefold(), m.group(2)[:100])
    return reply


def guard_input(text: str) -> str:
    """Input guardrail — block dangerous asks."""
    if _GUARD_DENY.search(str(text or "")):
        return ("⛔ GUARDRAIL BLOCKED — destructive/credential request "
                "detected. Agent run refused.")
    return ""


def run(prompt: str, start_agent: str = "triage") -> str:
    """Run loop with handoffs (openai-agents Runner)."""
    prompt = str(prompt or "").strip()
    if len(prompt) < 4:
        return "❌ Prompt do — 'run build me a login form'"
    blocked = guard_input(prompt)
    if blocked:
        return blocked
    if start_agent not in _AGENTS:
        start_agent = "triage"
    current, chain = start_agent, [start_agent]
    final = ""
    for turn in range(1, MAX_TURNS + 1):
        reply = _agent_reply(current, prompt)
        if isinstance(reply, Handoff):
            if reply.to in chain:
                final = (f"↩️ Handoff loop detected ({' → '.join(chain)} "
                         f"→ {reply.to}) — chain stopped, guard held.")
                break
            chain.append(reply.to)
            current = reply.to
            continue
        final = reply
        break
    else:
        final = f"⚠️ Max {MAX_TURNS} turns reached (chain: {' → '.join(chain)})"
    # record
    s = {"last": {"ts": _now(), "prompt": prompt[:200],
                  "chain": chain, "final": final[:300]}}
    try:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=1)
    except Exception:
        pass
    return (f"🤖 RUN [{start_agent}]:\n"
            f"   chain: {' → '.join(chain)}\n"
            f"   result: {final[:400]}")


def handoff_map() -> str:
    lines = [f"🔀 HANDOFF MAP ({len(_HANDOFFS)} edges):"]
    for src, dst in sorted(_HANDOFFS.items()):
        lines.append(f"  {src} → {dst}")
    return "\n".join(lines)


def _now() -> str:
    import time
    return time.strftime("%Y-%m-%d %H:%M:%S")


def handle_oai_command(text: str, raw: str = ""):
    """`run|handoffs|guard` dispatchers — None if not matching."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=1)
    if not parts:
        return None
    first = parts[0].casefold()
    rest = parts[1] if len(parts) > 1 else ""
    if first == "run":
        agent_name = "triage"
        m = re.match(r"(.+?)\s+with\s+(\w+)$", rest)
        if m and m.group(2) in _AGENTS:
            rest, agent_name = m.group(1), m.group(2)
        return run(rest, agent_name)
    if first == "handoffs":
        return handoff_map()
    if first == "guard":
        return guard_input(rest) or "✅ Guardrail passed — input safe."
    return None
