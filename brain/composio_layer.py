"""Composio Layer — brain/composio_layer.py

Feature Source: ComposioHQ/composio (Apache-2.0 — house-impl).

Tool integration platform: apps, actions, connections, triggers, execution.
All local, zero network.

Commands (via handle_composio, `composio ...`):
    composio check
    composio app list
    composio action list <app>
    composio connection add <app> <account>
    composio execute <app> <action> [args]
    composio trigger add <app> <event>
    composio memory add|search
"""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "composio_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
APPS = ["github","gmail","slack","notion","google_calendar","twitter","linear","jira"]
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"connections": {}, "triggers": [], "executions": []}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def composio_get_info():
    s=_load(); return {"name":"Composio","repo":"https://github.com/ComposioHQ/composio","license":"Apache-2.0","available":True,"version":VERSION,"apps":len(APPS),"connections":len(s["connections"]),"triggers":len(s["triggers"])}
def app_list():
    s=_load(); return "📱 apps: " + ", ".join(APPS)
def action_list(app):
    if app not in APPS: return f"❌ app '{app}' not found"
    return f"⚙ {app} actions: create, read, update, delete, list"
def connection_add(app, account):
    if app not in APPS: return f"❌ app '{app}' not found"
    s=_load(); key=f"{app}:{account}"; s["connections"][key]={"app":app,"account":account,"ts":time.time()}; _save(s)
    return f"🔗 connection added: {key}"
def execute(app, action, args=""):
    if app not in APPS: return f"❌ app '{app}' not found"
    s=_load(); rid=uuid.uuid4().hex[:8]; s["executions"].append({"id":rid,"app":app,"action":action,"args":args,"ts":time.time()}); _save(s)
    return f"✅ Executed {app}.{action} (run {rid}) args={args[:40]}"
def trigger_add(app, event):
    if app not in APPS: return f"❌ app '{app}' not found"
    s=_load(); s["triggers"].append({"app":app,"event":event,"ts":time.time()}); _save(s)
    return f"⚡ trigger added: {app} on {event}"
def memory_add(text, namespace="composio"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="composio", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_composio(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="composio": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"🔗 COMPOSIO LAYER v{VERSION} — apps={len(APPS)} connections={len(s['connections'])} triggers={len(s['triggers'])}"
    if sub=="app":
        bits=rest.split(maxsplit=1)
        if bits and bits[0]=="list": return app_list()
        return "❌ composio app list"
    if sub=="action":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="list": return "❌ composio action list <app>"
        return action_list(bits[1].strip())
    if sub=="connection":
        bits=rest.split(maxsplit=2)
        if len(bits)<3 or bits[0]!="add": return "❌ composio connection add <app> <account>"
        return connection_add(bits[1], bits[2])
    if sub=="execute":
        bits=rest.split(maxsplit=2)
        if len(bits)<3: return "❌ composio execute <app> <action> [args]"
        return execute(bits[1], bits[2], bits[3] if len(bits)>3 else "")
    if sub=="trigger":
        bits=rest.split(maxsplit=2)
        if len(bits)<3 or bits[0]!="add": return "❌ composio trigger add <app> <event>"
        return trigger_add(bits[1], bits[2])
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ composio memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ composio commands: check | app list | action list | connection add | execute | trigger add | memory add|search"
__all__=["is_available","composio_get_info","app_list","action_list","connection_add","execute","trigger_add","memory_add","memory_search","handle_composio"]
