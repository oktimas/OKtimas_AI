"""Activepieces Layer — brain/activepieces_layer.py

Feature Source: activepieces/activepieces (MIT — house-impl).

Flow automation: triggers, actions, connections, flow runs. All local,
zero network.

Commands (via handle_activepieces, `activepieces ...`):
    activepieces check
    activepieces flow create <name>
    activepieces trigger add <flow> <type>
    activepieces action add <flow> <type>
    activepieces run <flow>
    activepieces memory add|search
"""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "activepieces_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"flows": {}}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def activepieces_get_info():
    s=_load(); return {"name":"Activepieces","repo":"https://github.com/activepieces/activepieces","license":"MIT","available":True,"version":VERSION,"flows":len(s["flows"])}
def flow_create(name):
    s=_load(); s["flows"][name]={"triggers":[],"actions":[],"runs":0,"created":time.time()}; _save(s); return f"✅ flow '{name}' created"
def trigger_add(flow, ttype):
    s=_load()
    if flow not in s["flows"]: return f"❌ flow '{flow}' not found"
    s["flows"][flow]["triggers"].append({"type":ttype,"id":uuid.uuid4().hex[:6]}); _save(s); return f"⚡ trigger '{ttype}' added to '{flow}'"
def action_add(flow, atype):
    s=_load()
    if flow not in s["flows"]: return f"❌ flow '{flow}' not found"
    s["flows"][flow]["actions"].append({"type":atype,"id":uuid.uuid4().hex[:6]}); _save(s); return f"⚙ action '{atype}' added to '{flow}'"
def run_flow(flow):
    s=_load()
    if flow not in s["flows"]: return f"❌ flow '{flow}' not found"
    f=s["flows"][flow]
    if not f["triggers"]: return f"❌ flow '{flow}' has no trigger"
    if not f["actions"]: return f"❌ flow '{flow}' has no action"
    f["runs"]+=1; _save(s)
    return f"✅ Flow '{flow}' ran: {len(f['triggers'])} trigger(s), {len(f['actions'])} action(s) — run #{f['runs']}"
def list_flows():
    s=_load()
    if not s["flows"]: return "Koi flow nahi."
    return "🔄 flows:\n" + "\n".join(f"  {n}: {len(f['triggers'])}t/{len(f['actions'])}a runs={f['runs']}" for n,f in s["flows"].items())
def memory_add(text, namespace="activepieces"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="activepieces", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_activepieces(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="activepieces": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"🧩 ACTIVEPIECES LAYER v{VERSION} — flows={len(s['flows'])}"
    if sub=="flow":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="create": return "❌ activepieces flow create <name>"
        return flow_create(bits[1].strip())
    if sub=="trigger":
        bits=rest.split(maxsplit=2)
        if len(bits)<3 or bits[0]!="add": return "❌ activepieces trigger add <flow> <type>"
        return trigger_add(bits[1], bits[2])
    if sub=="action":
        bits=rest.split(maxsplit=2)
        if len(bits)<3 or bits[0]!="add": return "❌ activepieces action add <flow> <type>"
        return action_add(bits[1], bits[2])
    if sub=="run": return run_flow(rest.strip())
    if sub=="list": return list_flows()
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ activepieces memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ activepieces commands: check | flow create | trigger add | action add | run | list | memory add|search"
__all__=["is_available","activepieces_get_info","flow_create","trigger_add","action_add","run_flow","list_flows","memory_add","memory_search","handle_activepieces"]
