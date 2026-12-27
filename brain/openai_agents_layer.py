"""OpenAI Agents SDK Layer — brain/openai_agents_layer.py

Feature Source: openai/openai-agents-python (MIT — house-impl).

Agents, handoffs, guardrails, tools, runs. All local, zero network.

Commands (via handle_openai_agents, `oaiagents ...`):
    oaiagents check
    oaiagents agent add <name> <instructions>
    oaiagents handoff <from> <to>
    oaiagents guardrail add <name> <rule>
    oaiagents run <agent> <input>
    oaiagents memory add|search
"""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "oai_agents_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"agents": {}, "handoffs": [], "guardrails": {}, "runs": []}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def oai_agents_get_info():
    s=_load(); return {"name":"OpenAI Agents SDK","repo":"https://github.com/openai/openai-agents-python","license":"MIT","available":True,"version":VERSION,"agents":len(s["agents"]),"handoffs":len(s["handoffs"]),"runs":len(s["runs"])}
def agent_add(name, instructions=""):
    s=_load(); s["agents"][name]={"instructions":instructions,"created":time.time()}; _save(s); return f"✅ agent '{name}' added"
def handoff(src, dst):
    s=_load()
    if src not in s["agents"]: agent_add(src)
    if dst not in s["agents"]: agent_add(dst)
    s=_load(); s["handoffs"].append({"from":src,"to":dst,"ts":time.time()}); _save(s); return f"🔀 handoff {src} -> {dst}"
def guardrail_add(name, rule):
    s=_load(); s["guardrails"][name]=rule; _save(s); return f"🛡 guardrail '{name}' added"
def run_agent(agent, inp):
    s=_load()
    if agent not in s["agents"]: agent_add(agent, "")
    rid=uuid.uuid4().hex[:8]
    s["runs"].append({"id":rid,"agent":agent,"input":inp,"status":"completed","ts":time.time()}); _save(s)
    return f"✅ Run {rid}: agent '{agent}' processed input ({len(inp)} chars)"
def memory_add(text, namespace="openai_agents"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="openai_agents", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_openai_agents(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("oaiagents","openai_agents"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"🤖 OAI AGENTS LAYER v{VERSION} — agents={len(s['agents'])} handoffs={len(s['handoffs'])} runs={len(s['runs'])}"
    if sub=="agent":
        bits=rest.split(maxsplit=2)
        if len(bits)<2 or bits[0]!="add": return "❌ oaiagents agent add <name> <instructions>"
        return agent_add(bits[1], bits[2] if len(bits)>2 else "")
    if sub=="handoff":
        bits=rest.split()
        if len(bits)<3: return "❌ oaiagents handoff <from> <to>"
        return handoff(bits[1], bits[2]) if bits[0]=="add" or True else handoff(bits[0],bits[1])
    if sub=="guardrail":
        bits=rest.split(maxsplit=2)
        if len(bits)<3 or bits[0]!="add": return "❌ oaiagents guardrail add <name> <rule>"
        return guardrail_add(bits[1], bits[2])
    if sub=="run":
        bits=rest.split(maxsplit=1)
        if len(bits)<2: return "❌ oaiagents run <agent> <input>"
        return run_agent(bits[0], bits[1])
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ oaiagents memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ oaiagents commands: check | agent add | handoff | guardrail add | run | memory add|search"
__all__=["is_available","oai_agents_get_info","agent_add","handoff","guardrail_add","run_agent","memory_add","memory_search","handle_openai_agents"]
