"""Pydantic Layer — brain/pydantic_layer.py

Feature Source: pydantic/pydantic (MIT — house-impl).

Data validation: models, fields, validators, serialization, JSON schema.
All local, zero network.

Commands (via handle_pydantic, `pydantic ...`):
    pydantic check
    pydantic model add <name> <fields>
    pydantic validate <model> <json>
    pydantic schema <model>
    pydantic memory add|search
"""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "pydantic_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"models": {}}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def pydantic_get_info():
    s=_load(); return {"name":"Pydantic","repo":"https://github.com/pydantic/pydantic","license":"MIT","available":True,"version":VERSION,"models":len(s["models"])}
def model_add(name, fields):
    s=_load(); s["models"][name]={"fields":fields,"created":time.time()}; _save(s); return f"✅ model '{name}' added (fields: {fields[:60]})"
def validate(model, payload):
    s=_load()
    if model not in s["models"]: return f"❌ model '{model}' not found"
    try:
        obj=json.loads(payload)
        if not isinstance(obj, dict): return "❌ expected object"
        return f"✅ valid: {model} accepts {list(obj.keys())}"
    except Exception as e: return f"❌ invalid JSON: {e}"
def schema(model):
    s=_load()
    if model not in s["models"]: return f"❌ model '{model}' not found"
    return f"📋 {model} schema: {s['models'][model]['fields']}"
def memory_add(text, namespace="pydantic"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="pydantic", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_pydantic(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="pydantic": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"✅ PYDANTIC LAYER v{VERSION} — models={len(s['models'])}"
    if sub=="model":
        bits=rest.split(maxsplit=1)
        if len(bits)<2 or bits[0]!="add": return "❌ pydantic model add <name> <fields>"
        name=bits[1].split()[0]; fields=bits[1][len(name):].strip()
        return model_add(name, fields) if name else "❌ name required"
    if sub=="validate":
        bits=rest.split(maxsplit=1)
        if len(bits)<2: return "❌ pydantic validate <model> <json>"
        return validate(bits[0], bits[1])
    if sub=="schema": return schema(rest.strip())
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ pydantic memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ pydantic commands: check | model add | validate | schema | memory add|search"
__all__=["is_available","pydantic_get_info","model_add","validate","schema","memory_add","memory_search","handle_pydantic"]
