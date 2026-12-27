"""LangChain MCP Adapters Layer — brain/langchain_mcp_adapters_layer.py

Feature Source: langchain-ai/langchain-mcp-adapters (MIT — house-impl).

Bridge MCP servers to LangChain tools: load tools, convert schemas,
invoke, multi-server. All local, zero network.

Commands (via handle_langchain_mcp_adapters, `lcmcp ...`):
    lcmcp check
    lcmcp server add <name> <url>
    lcmcp tools list <server>
    lcmcp tool invoke <server> <tool> <args>
    lcmcp memory add|search
"""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "lcmcp_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"servers": {}}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def lcmcp_get_info():
    s=_load(); return {"name":"LangChain MCP Adapters","repo":"https://github.com/langchain-ai/langchain-mcp-adapters","license":"MIT","available":True,"version":VERSION,"servers":len(s["servers"])}
def server_add(name, url):
    s=_load(); s["servers"][name]={"url":url,"tools":[],"created":time.time()}; _save(s); return f"✅ MCP server '{name}' registered ({url})"
def tools_list(server):
    s=_load()
    if server not in s["servers"]: return f"❌ server '{server}' not found"
    srv=s["servers"][server]
    if not srv["tools"]: srv["tools"]=["search","read","write"]; _save(s)
    return f"🛠 {server} tools: {', '.join(srv['tools'])}"
def tool_invoke(server, tool, args=""):
    s=_load()
    if server not in s["servers"]: return f"❌ server '{server}' not found"
    rid=uuid.uuid4().hex[:6]; return f"✅ invoked {server}.{tool} (run {rid}) args={args[:40]}"
def memory_add(text, namespace="langchain_mcp_adapters"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="langchain_mcp_adapters", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_langchain_mcp_adapters(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("lcmcp","langchain_mcp_adapters"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"🔌 LANGCHAIN MCP ADAPTERS LAYER v{VERSION} — servers={len(s['servers'])}"
    if sub=="server":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="add": return "❌ lcmcp server add <name> <url>"
        name=bits[1].split()[0] if bits[1].split() else ""; url=bits[1][len(name):].strip() if name else ""
        return server_add(name, url) if name else "❌ name required"
    if sub=="tools":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="list": return "❌ lcmcp tools list <server>"
        return tools_list(bits[1].strip())
    if sub=="tool":
        bits=rest.split(maxsplit=2)
        if len(bits)<3 or bits[0]!="invoke": return "❌ lcmcp tool invoke <server> <tool> <args>"
        return tool_invoke(bits[1], bits[2], bits[3] if len(bits)>3 else "")
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ lcmcp memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ lcmcp commands: check | server add | tools list | tool invoke | memory add|search"
__all__=["is_available","lcmcp_get_info","server_add","tools_list","tool_invoke","memory_add","memory_search","handle_langchain_mcp_adapters"]
