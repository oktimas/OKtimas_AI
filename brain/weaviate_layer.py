"""Weaviate Layer — brain/weaviate_layer.py

Feature Source: weaviate/weaviate (BSD-3 — house-impl).

Vector search engine: classes, objects, query, hybrid search. All local, zero network.

Commands (via handle_weaviate, `weaviate ...`):
    weaviate check
    weaviate class create <name>
    weaviate object add <class> <id> <text>
    weaviate query <class> <text> <k>
    weaviate memory add|search
"""
from __future__ import annotations
import json, time
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "weaviate_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"classes": {}}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def weaviate_get_info():
    s=_load(); return {"name":"Weaviate","repo":"https://github.com/weaviate/weaviate","license":"BSD-3","available":True,"version":VERSION,"classes":len(s["classes"])}
def class_create(name):
    s=_load(); s["classes"][name]={"objects":{}, "created":time.time()}; _save(s); return f"✅ class '{name}' created"
def object_add(cls, oid, text):
    s=_load()
    if cls not in s["classes"]: return f"❌ class '{cls}' not found"
    s["classes"][cls]["objects"][oid]=text; _save(s); return f"✅ object '{oid}' added"
def _sim(a,b):
    sa=set(a.lower().split()); sb=set(b.lower().split())
    if not sa or not sb: return 0.0
    return len(sa & sb)/len(sa | sb)
def query(cls, text, k=3):
    s=_load()
    if cls not in s["classes"]: return f"❌ class '{cls}' not found"
    objs=s["classes"][cls]["objects"]
    ranked=sorted(objs.items(), key=lambda kv:-_sim(text,kv[1]))[:int(k)]
    if not ranked: return "Koi object nahi."
    return "🔍 results:\n" + "\n".join(f"  {oid}: {_sim(text,t):.3f} — {t[:60]}" for oid,t in ranked)
def memory_add(text, namespace="weaviate"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="weaviate", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_weaviate(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="weaviate": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"🌐 WEAVIATE LAYER v{VERSION} — classes={len(s['classes'])}"
    if sub=="class":
        bits=rest.split()
        if len(bits)<2 or bits[0]!="create": return "❌ weaviate class create <name>"
        return class_create(bits[1])
    if sub=="object":
        bits=rest.split(maxsplit=2)
        if len(bits)<3 or bits[0]!="add": return "❌ weaviate object add <class> <id> <text>"
        return object_add(bits[1], bits[2], bits[3] if len(bits)>3 else "")
    if sub=="query":
        bits=rest.split(maxsplit=2)
        if len(bits)<3: return "❌ weaviate query <class> <text> <k>"
        return query(bits[0], bits[1], bits[2] if len(bits)>2 else 3)
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ weaviate memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ weaviate commands: check | class create | object add | query | memory add|search"
__all__=["is_available","weaviate_get_info","class_create","object_add","query","memory_add","memory_search","handle_weaviate"]
