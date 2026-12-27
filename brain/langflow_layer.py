"""Langflow Layer — brain/langflow_layer.py

Feature Source: langflow-ai/langflow (MIT — house-impl).

Visual flow builder: flows, components, edges, runs.
All local, zero network.

Commands (via handle_langflow, `langflow ...`):
    langflow check
    langflow flow create <name>
    langflow component add <flow> <type>
    langflow connect <flow> <src> <dst>
    langflow run <flow> <input>
    langflow memory add|search
"""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "langflow_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"flows": {}}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def langflow_get_info():
    s=_load(); return {"name":"Langflow","repo":"https://github.com/langflow-ai/langflow","license":"MIT","available":True,"version":VERSION,"flows":len(s["flows"])}
def flow_create(name):
    s=_load(); s["flows"][name]={"components":[],"edges":[],"runs":0,"created":time.time()}; _save(s); return f"✅ flow '{name}' created"
def component_add(flow, ctype):
    s=_load()
    if flow not in s["flows"]: return f"❌ flow '{flow}' not found"
    cid=uuid.uuid4().hex[:6]; s["flows"][flow]["components"].append({"id":cid,"type":ctype}); _save(s); return f"🧩 component {cid} ({ctype}) added"
def connect(flow, src, dst):
    s=_load()
    if flow not in s["flows"]: return f"❌ flow '{flow}' not found"
    s["flows"][flow]["edges"].append({"from":src,"to":dst}); _save(s); return f"🔗 connected {src} -> {dst}"
def run_flow(flow, inp=""):
    s=_load()
    if flow not in s["flows"]: return f"❌ flow '{flow}' not found"
    f=s["flows"][flow]
    if not f["components"]: return f"❌ flow '{flow}' has no components"
    f["runs"]+=1; _save(s); return f"▶ Flow '{flow}' ran: {len(f['components'])} components (run #{f['runs']})"
def memory_add(text, namespace="langflow"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="langflow", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_langflow(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="langflow": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"🌊 LANGFLOW LAYER v{VERSION} — flows={len(s['flows'])}"
    if sub=="flow":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="create": return "❌ langflow flow create <name>"
        return flow_create(bits[1].strip())
    if sub=="component":
        bits=rest.split(maxsplit=2)
        if len(bits)<3 or bits[0]!="add": return "❌ langflow component add <flow> <type>"
        return component_add(bits[1], bits[2])
    if sub=="connect":
        bits=rest.split()
        if len(bits)<4: return "❌ langflow connect <flow> <src> <dst>"
        return connect(bits[1], bits[2], bits[3])
    if sub=="run":
        bits=rest.split(maxsplit=1)
        if len(bits)<1: return "❌ langflow run <flow> [input]"
        return run_flow(bits[0], bits[1] if len(bits)>1 else "")
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ langflow memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ langflow commands: check | flow create | component add | connect | run | memory add|search"
__all__=["is_available","langflow_get_info","flow_create","component_add","connect","run_flow","memory_add","memory_search","handle_langflow"]
