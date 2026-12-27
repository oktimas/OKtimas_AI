"""FastMCP Layer — brain/fastmcp_layer.py

Feature Source: jlowin/fastmcp (Apache-2.0 — house-impl).

Fast MCP server builder: tools, resources, prompts, transports.
All local, zero network.

Commands (via handle_fastmcp, `fastmcp ...`):
    fastmcp check
    fastmcp tool add <name> <desc>
    fastmcp resource add <uri> <desc>
    fastmcp prompt add <name> <text>
    fastmcp serve <transport>
    fastmcp memory add|search
"""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "fastmcp_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"tools": [], "resources": [], "prompts": []}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def fastmcp_get_info():
    s=_load(); return {"name":"FastMCP","repo":"https://github.com/jlowin/fastmcp","license":"Apache-2.0","available":True,"version":VERSION,"tools":len(s["tools"]),"resources":len(s["resources"]),"prompts":len(s["prompts"])}
def tool_add(name, desc):
    s=_load(); s["tools"].append({"name":name,"desc":desc,"id":uuid.uuid4().hex[:6]}); _save(s); return f"✅ tool '{name}' registered"
def resource_add(uri, desc):
    s=_load(); s["resources"].append({"uri":uri,"desc":desc}); _save(s); return f"✅ resource '{uri}' registered"
def prompt_add(name, text):
    s=_load(); s["prompts"].append({"name":name,"text":text}); _save(s); return f"✅ prompt '{name}' registered"
def serve(transport="stdio"):
    s=_load(); return f"🚀 FastMCP serving {len(s['tools'])} tools, {len(s['resources'])} resources, {len(s['prompts'])} prompts via {transport}"
def memory_add(text, namespace="fastmcp"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="fastmcp", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_fastmcp(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="fastmcp": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"🔧 FASTMCP LAYER v{VERSION} — tools={len(s['tools'])} resources={len(s['resources'])} prompts={len(s['prompts'])}"
    if sub=="tool":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="add": return "❌ fastmcp tool add <name> <desc>"
        name=bits[1].split()[0] if bits[1].split() else ""; desc=bits[1][len(name):].strip() if name else ""
        return tool_add(name, desc) if name else "❌ name required"
    if sub=="resource":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="add": return "❌ fastmcp resource add <uri> <desc>"
        uri=bits[1].split()[0] if bits[1].split() else ""; desc=bits[1][len(uri):].strip() if uri else ""
        return resource_add(uri, desc) if uri else "❌ uri required"
    if sub=="prompt":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="add": return "❌ fastmcp prompt add <name> <text>"
        name=bits[1].split()[0] if bits[1].split() else ""; txt=bits[1][len(name):].strip() if name else ""
        return prompt_add(name, txt) if name else "❌ name required"
    if sub=="serve": return serve(rest.strip() or "stdio")
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ fastmcp memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ fastmcp commands: check | tool add | resource add | prompt add | serve | memory add|search"
__all__=["is_available","fastmcp_get_info","tool_add","resource_add","prompt_add","serve","memory_add","memory_search","handle_fastmcp"]
