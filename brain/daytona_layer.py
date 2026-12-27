"""Daytona Layer — brain/daytona_layer.py

Feature Source: daytonaio/daytona (Apache-2.0 — house-impl).

Workspace & sandbox management: create/list/start/stop workspaces, snapshots,
and run commands. All local simulation, zero network.

Commands (via handle_daytona, `daytona ...`):
    daytona check
    daytona workspace create <name> [image]
    daytona workspace list
    daytona workspace start|stop <name>
    daytona snapshot create <name>
    daytona run <workspace> <cmd>
    daytona memory add|search
"""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "daytona_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"workspaces": {}, "snapshots": [], "runs": []}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def daytona_get_info():
    s=_load(); return {"name":"Daytona","repo":"https://github.com/daytonaio/daytona","license":"Apache-2.0","available":True,"version":VERSION,"workspaces":len(s["workspaces"]),"snapshots":len(s["snapshots"])}
def ws_create(name, image="python:3.10"):
    s=_load(); s["workspaces"][name]={"image":image,"status":"stopped","created":time.time()}; _save(s); return f"✅ workspace '{name}' ({image}) created"
def ws_list():
    s=_load()
    if not s["workspaces"]: return "Koi workspace nahi."
    return "📦 workspaces:\n" + "\n".join(f"  {n}: {w['status']} ({w['image']})" for n,w in s["workspaces"].items())
def ws_start(name):
    s=_load()
    if name not in s["workspaces"]: return f"❌ workspace '{name}' not found"
    s["workspaces"][name]["status"]="running"; _save(s); return f"▶ workspace '{name}' started"
def ws_stop(name):
    s=_load()
    if name not in s["workspaces"]: return f"❌ workspace '{name}' not found"
    s["workspaces"][name]["status"]="stopped"; _save(s); return f"⏹ workspace '{name}' stopped"
def snapshot_create(name, ws=""):
    s=_load(); s["snapshots"].append({"name":name,"ws":ws,"ts":time.time()}); _save(s); return f"📸 snapshot '{name}' created"
def run_cmd(ws, cmd):
    s=_load()
    if ws not in s["workspaces"]: return f"❌ workspace '{ws}' not found"
    if s["workspaces"][ws]["status"]!="running": return f"❌ workspace '{ws}' not running (start first)"
    rid=uuid.uuid4().hex[:8]; s["runs"].append({"id":rid,"ws":ws,"cmd":cmd,"status":"completed","ts":time.time()}); _save(s)
    return f"✅ Run {rid}: '{cmd}' completed in workspace '{ws}'"
def memory_add(text, namespace="daytona"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="daytona", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_daytona(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="daytona": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"🚀 DAYTONA LAYER v{VERSION} — workspaces={len(s['workspaces'])} snapshots={len(s['snapshots'])}"
    if sub=="workspace":
        bits=rest.split(maxsplit=2)
        if not bits: return "❌ daytona workspace create|list|start|stop"
        if bits[0]=="create":
            name=bits[1] if len(bits)>1 else ""; image=bits[2] if len(bits)>2 else "python:3.10"
            return ws_create(name, image) if name else "❌ name required"
        if bits[0]=="list": return ws_list()
        if bits[0] in ("start","stop"):
            name=bits[1] if len(bits)>1 else ""
            return (ws_start if bits[0]=="start" else ws_stop)(name) if name else "❌ name required"
    if sub=="snapshot":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="create": return "❌ daytona snapshot create <name>"
        return snapshot_create(bits[1])
    if sub=="run":
        bits=rest.split(maxsplit=1)
        if len(bits)<2: return "❌ daytona run <workspace> <cmd>"
        ws=bits[0]; cmd=bits[1]
        return run_cmd(ws, cmd)
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ daytona memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ daytona commands: check | workspace create|list|start|stop | snapshot create | run | memory add|search"
__all__=["is_available","daytona_get_info","ws_create","ws_list","ws_start","ws_stop","snapshot_create","run_cmd","memory_add","memory_search","handle_daytona"]
