"""AgentOps Layer — brain/agentops_layer.py

Feature Source: AgentOps-AI/agentops (MIT — house-impl).

Agent observability: sessions, events, LLM calls, tool calls, costs,
funnels, analytics. All local, zero network.

Commands (via handle_agentops, `agentops ...`):
    agentops check
    agentops session start <name>
    agentops event <session> <name>
    agentops llm <session> <model> <tokens>
    agentops tool <session> <tool> <result>
    agentops cost <session>
    agentops memory add|search
"""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "agentops_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"sessions": {}}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def agentops_get_info():
    s=_load(); return {"name":"AgentOps","repo":"https://github.com/AgentOps-AI/agentops","license":"MIT","available":True,"version":VERSION,"sessions":len(s["sessions"])}
def session_start(name):
    s=_load(); s["sessions"][name]={"events":[],"llm_calls":[],"tool_calls":[],"cost":0.0,"started":time.time()}; _save(s); return f"✅ session '{name}' started"
def event(session, ename):
    s=_load()
    if session not in s["sessions"]: return f"❌ session '{session}' not found"
    s["sessions"][session]["events"].append({"name":ename,"ts":time.time()}); _save(s); return f"📌 event '{ename}' recorded"
def llm_call(session, model, tokens):
    s=_load()
    if session not in s["sessions"]: return f"❌ session '{session}' not found"
    cost=float(tokens)*0.00001
    s["sessions"][session]["llm_calls"].append({"model":model,"tokens":int(tokens),"cost":cost,"ts":time.time()})
    s["sessions"][session]["cost"]+=cost; _save(s)
    return f"🤖 LLM call: {model} {tokens} tokens (${cost:.4f})"
def tool_call(session, tool, result):
    s=_load()
    if session not in s["sessions"]: return f"❌ session '{session}' not found"
    s["sessions"][session]["tool_calls"].append({"tool":tool,"result":result,"ts":time.time()}); _save(s)
    return f"🔧 tool '{tool}' called -> {result[:40]}"
def cost(session):
    s=_load()
    if session not in s["sessions"]: return f"❌ session '{session}' not found"
    sess=s["sessions"][session]
    return f"💰 session '{session}': cost=${sess['cost']:.4f}, llm_calls={len(sess['llm_calls'])}, tool_calls={len(sess['tool_calls'])}, events={len(sess['events'])}"
def memory_add(text, namespace="agentops"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="agentops", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_agentops(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="agentops": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"📈 AGENTOPS LAYER v{VERSION} — sessions={len(s['sessions'])}"
    if sub=="session":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="start": return "❌ agentops session start <name>"
        return session_start(bits[1].strip())
    if sub=="event":
        bits=rest.split(maxsplit=1)
        if len(bits)<2: return "❌ agentops event <session> <name>"
        return event(bits[0], bits[1])
    if sub=="llm":
        bits=rest.split()
        if len(bits)<3: return "❌ agentops llm <session> <model> <tokens>"
        return llm_call(bits[0], bits[1], bits[2])
    if sub=="tool":
        bits=rest.split(maxsplit=2)
        if len(bits)<3: return "❌ agentops tool <session> <tool> <result>"
        return tool_call(bits[0], bits[1], bits[2])
    if sub=="cost": return cost(rest.strip())
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ agentops memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ agentops commands: check | session start | event | llm | tool | cost | memory add|search"
__all__=["is_available","agentops_get_info","session_start","event","llm_call","tool_call","cost","memory_add","memory_search","handle_agentops"]
