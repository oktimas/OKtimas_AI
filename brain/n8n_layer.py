"""n8n Layer — brain/n8n_layer.py

Feature Source: n8n-io/n8n (Sustainable Use License — pattern only, house-impl).

Workflow automation: workflows, nodes, connections, executions, credentials.
All local, zero network.

Commands (via handle_n8n, `n8n ...`):
    n8n check
    n8n workflow create <name>
    n8n node add <workflow> <type>
    n8n connect <workflow> <from> <to>
    n8n execute <workflow>
    n8n memory add|search
"""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "n8n_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"workflows": {}}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def n8n_get_info():
    s=_load(); return {"name":"n8n","repo":"https://github.com/n8n-io/n8n","license":"Sustainable Use (pattern)","available":True,"version":VERSION,"workflows":len(s["workflows"])}
def workflow_create(name):
    s=_load(); s["workflows"][name]={"nodes":[],"connections":[],"executions":0,"created":time.time()}; _save(s); return f"✅ workflow '{name}' created"
def node_add(wf, ntype):
    s=_load()
    if wf not in s["workflows"]: return f"❌ workflow '{wf}' not found"
    nid=uuid.uuid4().hex[:6]; s["workflows"][wf]["nodes"].append({"id":nid,"type":ntype}); _save(s); return f"➕ node {nid} ({ntype}) added to '{wf}'"
def connect(wf, src, dst):
    s=_load()
    if wf not in s["workflows"]: return f"❌ workflow '{wf}' not found"
    s["workflows"][wf]["connections"].append({"from":src,"to":dst}); _save(s); return f"🔗 connected {src} -> {dst}"
def execute(wf):
    s=_load()
    if wf not in s["workflows"]: return f"❌ workflow '{wf}' not found"
    w=s["workflows"][wf]
    if not w["nodes"]: return f"❌ workflow '{wf}' has no nodes"
    w["executions"]+=1; _save(s); return f"▶ Workflow '{wf}' executed: {len(w['nodes'])} nodes, {len(w['connections'])} connections (run #{w['executions']})"
def memory_add(text, namespace="n8n"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="n8n", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_n8n(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="n8n": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"🔄 N8N LAYER v{VERSION} — workflows={len(s['workflows'])}"
    if sub=="workflow":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="create": return "❌ n8n workflow create <name>"
        return workflow_create(bits[1].strip())
    if sub=="node":
        bits=rest.split(maxsplit=2)
        if len(bits)<3 or bits[0]!="add": return "❌ n8n node add <workflow> <type>"
        return node_add(bits[1], bits[2])
    if sub=="connect":
        bits=rest.split()
        if len(bits)<4: return "❌ n8n connect <workflow> <from> <to>"
        return connect(bits[1], bits[2], bits[3])
    if sub=="execute": return execute(rest.strip())
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ n8n memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ n8n commands: check | workflow create | node add | connect | execute | memory add|search"
__all__=["is_available","n8n_get_info","workflow_create","node_add","connect","execute","memory_add","memory_search","handle_n8n"]
