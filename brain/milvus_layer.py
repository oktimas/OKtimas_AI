"""Milvus Layer — brain/milvus_layer.py

Feature Source: milvus-io/milvus (Apache-2.0 — house-impl).

Vector database: collections, insert, search, index. All local, zero network.

Commands (via handle_milvus, `milvus ...`):
    milvus check
    milvus collection create <name> <dim>
    milvus insert <collection> <id> <vector_json>
    milvus search <collection> <vector_json> <k>
    milvus memory add|search
"""
from __future__ import annotations
import json, time, math
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "milvus_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"collections": {}}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def milvus_get_info():
    s=_load(); return {"name":"Milvus","repo":"https://github.com/milvus-io/milvus","license":"Apache-2.0","available":True,"version":VERSION,"collections":len(s["collections"])}
def collection_create(name, dim):
    s=_load(); s["collections"][name]={"dim":int(dim),"rows":{}, "created":time.time()}; _save(s); return "OK collection '" + name + "' (dim=" + str(dim) + ") created"
def insert(coll, rid, vec_json):
    s=_load()
    if coll not in s["collections"]: return "ERR collection '" + coll + "' not found"
    try: vec=json.loads(vec_json)
    except: return "ERR invalid vector JSON"
    s["collections"][coll]["rows"][rid]=vec; _save(s); return "OK inserted " + rid
def _cos(a,b):
    dot=sum(x*y for x,y in zip(a,b)); na=math.sqrt(sum(x*x for x in a)); nb=math.sqrt(sum(x*x for x in b))
    return dot/(na*nb) if na and nb else 0.0
def search(coll, vec_json, k=3):
    s=_load()
    if coll not in s["collections"]: return "ERR collection '" + coll + "' not found"
    try: q=json.loads(vec_json)
    except: return "ERR invalid vector JSON"
    rows=s["collections"][coll]["rows"]
    ranked=sorted(rows.items(), key=lambda kv:-_cos(q,kv[1]))[:int(k)]
    if not ranked: return "Koi row nahi."
    return "top:\n" + "\n".join("  " + rid + ": " + str(round(_cos(q,v),4)) for rid,v in ranked)
def memory_add(text, namespace="milvus"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="milvus", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_milvus(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="milvus": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return "MILVUS LAYER v" + VERSION + " — collections=" + str(len(s["collections"]))
    if sub=="collection":
        bits=rest.split()
        if len(bits)<3 or bits[0]!="create": return "ERR milvus collection create <name> <dim>"
        return collection_create(bits[1], bits[2])
    if sub=="insert":
        bits=rest.split(maxsplit=2)
        if len(bits)<3: return "ERR milvus insert <collection> <id> <vector_json>"
        return insert(bits[0], bits[1], bits[2])
    if sub=="search":
        bits=rest.split(maxsplit=2)
        if len(bits)<2: return "ERR milvus search <collection> <vector_json> <k>"
        return search(bits[0], bits[1], bits[2] if len(bits)>2 else 3)
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "ERR milvus memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "ERR milvus commands: check | collection create | insert | search | memory add|search"
__all__=["is_available","milvus_get_info","collection_create","insert","search","memory_add","memory_search","handle_milvus"]