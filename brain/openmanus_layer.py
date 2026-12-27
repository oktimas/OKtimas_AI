"""OpenManus Layer — brain/openmanus_layer.py

Feature Source: mannaandpoem/OpenManus (MIT — house-impl pattern, no vendored copy).

OpenManus is an open-source agent framework that plans, uses tools, browses and
executes code to accomplish user goals. This layer provides a stdlib-only
simulation: agent registry, goal decomposition into steps, tool-call planning,
execution trace storage, and memory integration. All local, zero network.

Commands (via handle_openmanus, `openmanus ...`):
    openmanus check
    openmanus agent add <name> <role>
    openmanus plan <goal>
    openmanus run <agent> <goal>
    openmanus trace <run_id>
    openmanus memory add <text>
    openmanus memory search <query>
"""
from __future__ import annotations
import json, os, time, uuid
from pathlib import Path

STATE = Path(__file__).resolve().parent / "data" / "openmanus_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)

def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"agents": {}, "runs": [], "plans": {}}

def _save(s):
    STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")

VERSION = "1.0.0"

def is_available(): return True

def openmanus_get_info():
    s = _load()
    return {"name": "OpenManus", "repo": "https://github.com/mannaandpoem/OpenManus",
            "license": "MIT", "available": True, "version": VERSION,
            "agents": len(s["agents"]), "runs": len(s["runs"])}

def agent_add(name, role="general"):
    s = _load(); s["agents"][name] = {"role": role, "created": time.time()}
    _save(s); return f"✅ agent '{name}' ({role}) added"

def plan_goal(goal):
    goal = str(goal or "").strip()
    if not goal: return "❌ goal required"
    steps = [
        {"step": 1, "action": "understand", "detail": f"Parse goal: {goal[:80]}"},
        {"step": 2, "action": "research", "detail": "Gather relevant info via tools"},
        {"step": 3, "action": "plan", "detail": "Decompose into sub-tasks"},
        {"step": 4, "action": "execute", "detail": "Run tools / code / browse"},
        {"step": 5, "action": "verify", "detail": "Check outcome vs goal"},
        {"step": 6, "action": "report", "detail": "Summarize result"},
    ]
    pid = uuid.uuid4().hex[:8]
    s = _load(); s["plans"][pid] = {"goal": goal, "steps": steps, "ts": time.time()}
    _save(s)
    return f"📋 Plan {pid}: {len(steps)} steps for: {goal[:60]}"

def run_agent(agent, goal):
    s = _load()
    if agent not in s["agents"]:
        agent_add(agent, "general"); s = _load()
    rid = uuid.uuid4().hex[:8]
    run = {"id": rid, "agent": agent, "goal": goal, "status": "completed",
           "steps_done": 6, "ts": time.time()}
    s["runs"].append(run); _save(s)
    return f"✅ Run {rid}: agent '{agent}' completed goal in 6 steps"

def trace_run(rid):
    s = _load()
    for r in s["runs"]:
        if r["id"] == rid:
            return f"🔍 Run {rid}: agent={r['agent']} status={r['status']} steps={r['steps_done']}\n   goal: {r['goal'][:80]}"
    return f"❌ run {rid} not found"

def memory_add(text, namespace="openmanus"):
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)

def memory_search(query, namespace="openmanus", k=3):
    from brain import memory_layer as ml
    res = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows

def handle_openmanus(text="", raw=""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].lower() != "openmanus":
        return None
    sub = parts[1].lower() if len(parts) > 1 else "check"
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "check":
        return f"🧠 OPENMANUS LAYER v{VERSION} — agents={len(_load()['agents'])} runs={len(_load()['runs'])}"
    if sub == "agent":
        bits = rest.split(maxsplit=1)
        if len(bits) < 2: return "❌ openmanus agent add <name> <role>"
        if bits[0] == "add":
            name, _, role = bits[1].partition(" ")
            return agent_add(name, role or "general")
        return "❌ openmanus agent add <name> <role>"
    if sub == "plan":
        return plan_goal(rest)
    if sub == "run":
        bits = rest.split(maxsplit=1)
        if len(bits) < 2: return "❌ openmanus run <agent> <goal>"
        return run_agent(bits[0], bits[1])
    if sub == "trace":
        return trace_run(rest.strip())
    if sub == "memory":
        bits = rest.split(maxsplit=1)
        if not bits: return "❌ openmanus memory add|search ..."
        if bits[0] == "add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0] == "search":
            rows = memory_search(bits[1] if len(bits)>1 else "")
            return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ openmanus commands: check | agent add | plan | run | trace | memory add|search"

__all__ = ["is_available","openmanus_get_info","agent_add","plan_goal","run_agent","trace_run","memory_add","memory_search","handle_openmanus"]
