"""Dify Layer — brain/dify_layer.py

Feature Source: langgenius/dify (Apache-2.0 — house-impl).

LLM app development: apps, workflows, datasets, prompts, runs.
All local, zero network.

Commands (via handle_dify, `dify ...`):
    dify check
    dify app create <name> <type>
    dify dataset create <name>
    dify prompt set <app> <text>
    dify run <app> <input>
    dify memory add|search
"""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "dify_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"apps": {}, "datasets": [], "runs": []}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def dify_get_info():
    s=_load(); return {"name":"Dify","repo":"https://github.com/langgenius/dify","license":"modified Apache-2.0 + commercial conditions","available":True,"version":VERSION,"apps":len(s["apps"]),"datasets":len(s["datasets"])}
def app_create(name, atype="chat"):
    s=_load(); s["apps"][name]={"type":atype,"prompts":[],"created":time.time()}; _save(s); return f"✅ app '{name}' ({atype}) created"
def dataset_create(name):
    s=_load(); s["datasets"].append({"name":name,"docs":0,"ts":time.time()}); _save(s); return f"📚 dataset '{name}' created"
def prompt_set(app, text):
    s=_load()
    if app not in s["apps"]: return f"❌ app '{app}' not found"
    s["apps"][app]["prompts"].append(text); _save(s); return f"📝 prompt set for '{app}'"
def run_app(app, inp):
    s=_load()
    if app not in s["apps"]: return f"❌ app '{app}' not found"
    return "Dify run not integrated; no external Dify server called; no fake output generated"
    # No fake run output; upstream Dify server is not integrated.
def memory_add(text, namespace="dify"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="dify", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_dify(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="dify": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"🟦 DIFY LAYER v{VERSION} — apps={len(s['apps'])} datasets={len(s['datasets'])} runs={len(s['runs'])}"
    if sub=="app":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="create": return "❌ dify app create <name> <type>"
        name=bits[1].split()[0]; atype=bits[1].split()[1] if len(bits[1].split())>1 else "chat"
        return app_create(name, atype)
    if sub=="dataset":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="create": return "❌ dify dataset create <name>"
        return dataset_create(bits[1].strip())
    if sub=="prompt":
        bits=rest.split(maxsplit=2)
        if len(bits)<3 or bits[0]!="set": return "❌ dify prompt set <app> <text>"
        return prompt_set(bits[1], bits[2])
    if sub=="run":
        bits=rest.split(maxsplit=1)
        if len(bits)<2: return "❌ dify run <app> <input>"
        return run_app(bits[0], bits[1])
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ dify memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ dify commands: check | app create | dataset create | prompt set | run | memory add|search"
__all__=["is_available","dify_get_info","app_create","dataset_create","prompt_set","run_app","memory_add","memory_search","handle_dify"]
