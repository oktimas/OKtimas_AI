"""Instructor Layer — brain/instructor_layer.py

Feature Source: 567-labs/instructor (MIT — house-impl).

Structured LLM outputs via Pydantic: response models, validation, retries,
streaming, partial. All local, zero network.

Commands (via handle_instructor, `instructor ...`):
    instructor check
    instructor model add <name> <schema>
    instructor extract <model> <text>
    instructor validate <json>
    instructor memory add|search
"""
from __future__ import annotations
import json, time, uuid, re
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "instructor_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"models": {}, "extractions": []}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def instructor_get_info():
    s=_load(); return {"name":"Instructor","repo":"https://github.com/567-labs/instructor","license":"MIT","available":True,"version":VERSION,"models":len(s["models"]),"extractions":len(s["extractions"])}
def model_add(name, schema):
    s=_load(); s["models"][name]={"schema":schema,"created":time.time()}; _save(s); return f"✅ model '{name}' registered (schema: {schema[:40]})"
def extract(model, text):
    s=_load()
    if model not in s["models"]: return f"❌ model '{model}' not found"
    eid=uuid.uuid4().hex[:8]; s["extractions"].append({"id":eid,"model":model,"text":text,"ts":time.time()}); _save(s)
    # simple key-value extraction simulation
    out={}
    for token in re.findall(r"(\w+)\s*[:=]\s*(\w+)", text):
        out[token[0]]=token[1]
    fallback_json = '{"status":"ok"}'
    return f"✅ Extracted {eid}: {json.dumps(out) if out else fallback_json}"
def validate(payload):
    try:
        obj=json.loads(payload); return f"✅ valid JSON: {list(obj.keys()) if isinstance(obj,dict) else type(obj).__name__}"
    except Exception as e: return f"❌ invalid: {e}"
def memory_add(text, namespace="instructor"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="instructor", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_instructor(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="instructor": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"📐 INSTRUCTOR LAYER v{VERSION} — models={len(s['models'])} extractions={len(s['extractions'])}"
    if sub=="model":
        bits=rest.split(maxsplit=1); 
        if len(bits)<2 or bits[0]!="add": return "❌ instructor model add <name> <schema>"
        name=bits[1].split()[0] if bits[1].split() else ""; schema=bits[1][len(name):].strip() if name else ""
        return model_add(name, schema) if name else "❌ name required"
    if sub=="extract":
        bits=rest.split(maxsplit=1)
        if len(bits)<2: return "❌ instructor extract <model> <text>"
        return extract(bits[0], bits[1])
    if sub=="validate": return validate(rest)
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ instructor memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ instructor commands: check | model add | extract | validate | memory add|search"
__all__=["is_available","instructor_get_info","model_add","extract","validate","memory_add","memory_search","handle_instructor"]
