"""Cline Layer — brain/cline_layer.py

Feature Source: cline/cline (Apache-2.0 — house-impl).

IDE coding agent: sessions, tasks, edits, terminal commands, approvals.
All local, zero network.

Commands (via handle_cline, `cline ...`):
    cline check
    cline session create <name>
    cline task add <session> <description>
    cline edit <session> <file> <change>
    cline terminal <session> <cmd>
    cline approve <task_id>
    cline memory add|search
"""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "cline_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"sessions": {}}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def cline_get_info():
    s=_load(); return {"name":"Cline","repo":"https://github.com/cline/cline","license":"Apache-2.0","available":True,"version":VERSION,"sessions":len(s["sessions"])}
def session_create(name):
    s=_load(); s["sessions"][name]={"tasks":[],"edits":[],"terminals":[],"created":time.time()}; _save(s); return f"✅ session '{name}' created"
def task_add(session, desc):
    s=_load()
    if session not in s["sessions"]: session_create(session); s=_load()
    tid=uuid.uuid4().hex[:6]; s["sessions"][session]["tasks"].append({"id":tid,"desc":desc,"status":"pending"}); _save(s)
    return f"✅ task {tid}: {desc[:60]}"
def edit_file(session, fpath, change):
    s=_load()
    if session not in s["sessions"]: return f"❌ session '{session}' not found"
    s["sessions"][session]["edits"].append({"file":fpath,"change":change,"ts":time.time()}); _save(s)
    return f"✏ edit recorded: {fpath}"
def terminal(session, cmd):
    s=_load()
    if session not in s["sessions"]: return f"❌ session '{session}' not found"
    s["sessions"][session]["terminals"].append({"cmd":cmd,"ts":time.time()}); _save(s)
    return f"💻 terminal: {cmd} (simulated)"
def approve(task_id):
    s=_load()
    for sess,tasks in [(n,s["sessions"][n]["tasks"]) for n in s["sessions"]]:
        for t in tasks:
            if t["id"]==task_id:
                t["status"]="approved"; _save(s); return f"✅ task {task_id} approved"
    return f"❌ task {task_id} not found"
def memory_add(text, namespace="cline"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="cline", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_cline(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="cline": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"👨‍💻 CLINE LAYER v{VERSION} — sessions={len(s['sessions'])}"
    if sub=="session":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="create": return "❌ cline session create <name>"
        return session_create(bits[1].strip())
    if sub=="task":
        bits=rest.split(maxsplit=2)
        if len(bits)<3 or bits[0]!="add": return "❌ cline task add <session> <desc>"
        return task_add(bits[1], bits[2])
    if sub=="edit":
        bits=rest.split(maxsplit=3)
        if len(bits)<4: return "❌ cline edit <session> <file> <change>"
        return edit_file(bits[1], bits[2], bits[3])
    if sub=="terminal":
        bits=rest.split(maxsplit=2)
        if len(bits)<3: return "❌ cline terminal <session> <cmd>"
        return terminal(bits[1], bits[2])
    if sub=="approve": return approve(rest.strip())
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ cline memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ cline commands: check | session create | task add | edit | terminal | approve | memory add|search"
__all__=["is_available","cline_get_info","session_create","task_add","edit_file","terminal","approve","memory_add","memory_search","handle_cline"]
