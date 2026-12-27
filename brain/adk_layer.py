"""Google ADK pattern — workflow graph + task delegation for OKTIMAS.

Feature Source: google/adk-python (Apache-2.0). Signature patterns adopted:
1. WORKFLOW GRAPH — explicit edges list, START → agents → END,
   deterministic multi-agent flow (different from flow_layer: graph is
   built from Agent OBJECTS, not string nodes).
2. TASK DELEGATION — structured agent-to-agent task with status
   (pending/running/completed) + output capture.

Commands:
    adk flow "<name>" <agent1> -> <agent2> -> ...   — build workflow
    adk run <name> "<input>"                        — execute workflow
    adk tasks                                        — delegation status
"""

from __future__ import annotations

import json
import os
import re

STATE_FILE = os.path.join(os.path.dirname(__file__), "adk_state.json")


def _now() -> str:
    import time
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        return s if isinstance(s, dict) else {"flows": {}, "tasks": []}
    except Exception:
        return {"flows": {}, "tasks": []}


def _save(s: dict) -> None:
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------
# WORKFLOW GRAPH (object-based edges)
# ---------------------------------------------------------------
def build_flow(name: str, chain: str) -> str:
    """adk flow research 'gather -> analyze -> report'"""
    name = str(name or "").strip()
    if len(name) < 2:
        return "❌ Workflow naam do — 'adk flow research ...'"
    chain = str(chain or "").strip()
    agents = [a.strip().casefold() for a in chain.split("->") if a.strip()]
    agents = [a for a in agents if re.match(r"^[\w-]+$", a)]
    if len(agents) < 2:
        return ("❌ Kam se kam 2 agents chahiye (-> se jude) — "
                "'adk flow myflow gather -> analyze'")
    s = _load()
    s["flows"][name] = {"agents": agents, "created": _now(),
                        "runs": 0, "last_output": ""}
    _save(s)
    return (f"🕸 ADK WORKFLOW '{name}':\n   START → " +
            " → ".join(agents) + " → END")


def run_flow(name: str, user_input: str) -> str:
    """Sequential agent run — har agent output agli ko input."""
    s = _load()
    flow = s["flows"].get(str(name or "").strip())
    if flow is None:
        known = ", ".join(sorted(s["flows"])) or "koi nahi"
        return f"❌ Workflow '{name}' nahi ({known})."
    agents = flow["agents"]
    current_input = str(user_input or "").strip() or "empty input"
    lines = [f"▶️ ADK RUN '{name}' — {len(agents)} agents:"]
    for i, agent in enumerate(agents, 1):
        try:
            from brain.universal_llm import universal_llm
        except Exception:
            lines.append(f"  {i}. {agent}: (LLM unavailable)")
            continue
        try:
            out = str(universal_llm.ask(
                f"You are agent '{agent}' in workflow '{name}'.\n"
                f"Input: {current_input[:1500]}\n"
                f"Produce your stage's output concisely."))[:600]
        except Exception as exc:
            out = f"(LLM error: {type(exc).__name__})"
        # task delegation record (ADK Task API pattern)
        s["tasks"].append({"t": _now(), "workflow": name,
                           "agent": agent, "status": "completed",
                           "output_chars": len(out)})
        s["tasks"] = s["tasks"][-40:]
        flow["last_output"] = out
        current_input = out   # chain!
        lines.append(f"  {i}. {agent}: {out[:120]}")
    flow["runs"] += 1
    _save(s)
    return "\n".join(lines)


def tasks_status() -> str:
    s = _load()
    tasks = s.get("tasks", [])
    if not tasks:
        return "Koi ADK task nahi — 'adk flow' + 'adk run' pehle."
    lines = [f"📋 ADK TASKS ({len(tasks)} recent):"]
    for t in tasks[-8:]:
        lines.append(f"  [{t['t'][11:]}] {t['workflow']}/{t['agent']} "
                     f"→ {t['status']} ({t['output_chars']} chars)")
    return "\n".join(lines)


def handle_adk_command(text: str, raw: str = ""):
    """`adk ...` dispatcher — None if not matching."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0] != "adk":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "flow":
        name, _, chain = rest.partition(" ")
        return build_flow(name, chain)
    if sub == "run":
        name, _, user_input = rest.partition(" ")
        return run_flow(name, user_input)
    if sub == "tasks":
        return tasks_status()
    return ("❌ adk commands: flow <name> <a> -> <b> | run <name> \"<input>\" "
            "| tasks")
