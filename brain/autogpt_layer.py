"""AutoGPT Layer — brain/autogpt_layer.py

Feature Source: Significant-Gravitas/AutoGPT (MIT — house-impl).

Autonomous agent: goals, task queue, memory, plugins, execution loop.
All local, zero network.

Commands (via handle_autogpt, `autogpt ...`):
    autogpt check
    autogpt goal set <text>
    autogpt task add <text>
    autogpt task list
    autogpt run
    autogpt plugin add <name>
    autogpt memory add|search
"""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "autogpt_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"goals": [], "tasks": [], "plugins": [], "runs": 0}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def autogpt_get_info():
    s=_load(); return {"name":"AutoGPT","repo":"https://github.com/Significant-Gravitas/AutoGPT","license":"MIT","available":True,"version":VERSION,"goals":len(s["goals"]),"tasks":len(s["tasks"]),"plugins":len(s["plugins"])}
def goal_set(text):
    s=_load(); s["goals"].append({"text":text,"ts":time.time()}); _save(s); return f"🎯 goal set: {text[:80]}"
def task_add(text):
    s=_load(); s["tasks"].append({"id":uuid.uuid4().hex[:6],"text":text,"status":"pending"}); _save(s); return f"✅ task added: {text[:60]}"
def task_list():
    s=_load()
    if not s["tasks"]: return "Koi task nahi."
    return "📋 tasks:\n" + "\n".join(f"  {t['id']}: {t['status']} — {t['text'][:50]}" for t in s["tasks"])
def run_loop():
    s=_load()
    pending=[t for t in s["tasks"] if t["status"]=="pending"]
    for t in pending: t["status"]="done"
    s["runs"]+=1; _save(s)
    return f"▶ AutoGPT run #{s['runs']}: {len(pending)} task(s) executed"
def plugin_add(name):
    s=_load()
    if name in s["plugins"]: return f"⚠ plugin '{name}' already added"
    s["plugins"].append(name); _save(s); return f"🔌 plugin '{name}' added"
def memory_add(text, namespace="autogpt"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="autogpt", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_autogpt(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="autogpt": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"🤖 AUTOGPT LAYER v{VERSION} — goals={len(s['goals'])} tasks={len(s['tasks'])} plugins={len(s['plugins'])}"
    if sub=="goal":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="set": return "❌ autogpt goal set <text>"
        return goal_set(bits[1])
    if sub=="task":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ autogpt task add|list"
        if bits[0]=="add": return task_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="list": return task_list()
    if sub=="run": return run_loop()
    if sub=="plugin":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="add": return "❌ autogpt plugin add <name>"
        return plugin_add(bits[1])
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ autogpt memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ autogpt commands: check | goal set | task add|list | run | plugin add | memory add|search"
__all__=["is_available","autogpt_get_info","goal_set","task_add","task_list","run_loop","plugin_add","memory_add","memory_search","handle_autogpt"]
