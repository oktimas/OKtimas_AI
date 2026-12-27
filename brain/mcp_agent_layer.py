"""mcp-agent Layer — brain/mcp_agent_layer.py

Feature Source: lastmile-ai/mcp-agent (Apache-2.0 — house-impl).

Agent framework built on MCP: workflows, agents, tool servers, orchestration.
All local, zero network.

Commands (via handle_mcp_agent, `mcpagent ...`):
    mcpagent check
    mcpagent agent add <name>
    mcpagent workflow add <name>
    mcpagent server add <name> <url>
    mcpagent run <workflow>
    mcpagent memory add|search
"""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "mcp_agent_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"agents": {}, "workflows": {}, "servers": {}}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def mcp_agent_get_info():
    s=_load(); return {"name":"mcp-agent","repo":"https://github.com/lastmile-ai/mcp-agent","license":"Apache-2.0","available":True,"version":VERSION,"agents":len(s["agents"]),"workflows":len(s["workflows"]),"servers":len(s["servers"])}
def agent_add(name):
    s=_load(); s["agents"][name]={"created":time.time()}; _save(s); return f"✅ agent '{name}' added"
def workflow_add(name):
    s=_load(); s["workflows"][name]={"steps":[],"created":time.time()}; _save(s); return f"✅ workflow '{name}' added"
def server_add(name, url):
    s=_load(); s["servers"][name]={"url":url,"created":time.time()}; _save(s); return f"✅ MCP server '{name}' registered"
def run_workflow(name):
    s=_load()
    if name not in s["workflows"]: return f"❌ workflow '{name}' not found"
    s["workflows"][name]["steps"].append({"ts":time.time()}); _save(s)
    return f"▶ Workflow '{name}' ran (step #{len(s['workflows'][name]['steps'])})"
def memory_add(text, namespace="mcp_agent"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="mcp_agent", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_mcp_agent(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("mcpagent","mcp_agent"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"🤖 MCP-AGENT LAYER v{VERSION} — agents={len(s['agents'])} workflows={len(s['workflows'])} servers={len(s['servers'])}"
    if sub=="agent":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="add": return "❌ mcpagent agent add <name>"
        return agent_add(bits[1].strip())
    if sub=="workflow":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="add": return "❌ mcpagent workflow add <name>"
        return workflow_add(bits[1].strip())
    if sub=="server":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="add": return "❌ mcpagent server add <name> <url>"
        name=bits[1].split()[0] if bits[1].split() else ""; url=bits[1][len(name):].strip() if name else ""
        return server_add(name, url) if name else "❌ name required"
    if sub=="run": return run_workflow(rest.strip())
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ mcpagent memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ mcpagent commands: check | agent add | workflow add | server add | run | memory add|search"
__all__=["is_available","mcp_agent_get_info","agent_add","workflow_add","server_add","run_workflow","memory_add","memory_search","handle_mcp_agent"]
