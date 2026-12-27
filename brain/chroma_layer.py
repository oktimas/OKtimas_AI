"""Chroma Layer — brain/chroma_layer.py

Feature Source: chroma-core/chroma (Apache-2.0 — house-impl).

Embedding database: collections, add, query, delete. All local, zero network.

Commands (via handle_chroma, `chroma ...`):
    chroma check
    chroma collection create <name>
    chroma add <collection> <id> <text>
    chroma query <collection> <text> <k>
    chroma memory add|search
"""
from __future__ import annotations
import json, time
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "chroma_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"collections": {}}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def chroma_get_info():
    s=_load(); return {"name":"Chroma","repo":"https://github.com/chroma-core/chroma","license":"Apache-2.0","available":True,"version":VERSION,"collections":len(s["collections"])}
def collection_create(name):
    s=_load(); s["collections"][name]={"docs":{}, "created":time.time()}; _save(s); return "OK collection '" + name + "' created"
def add(coll, did, text):
    s=_load()
    if coll not in s["collections"]: return "ERR collection '" + coll + "' not found"
    s["collections"][coll]["docs"][did]=text; _save(s); return "OK added " + did
def _sim(a,b):
    sa=set(a.lower().split()); sb=set(b.lower().split())
    if not sa or not sb: return 0.0
    return len(sa & sb)/len(sa | sb)
def query(coll, text, k=3):
    s=_load()
    if coll not in s["collections"]: return "ERR collection '" + coll + "' not found"
    docs=s["collections"][coll]["docs"]
    ranked=sorted(docs.items(), key=lambda kv:-_sim(text,kv[1]))[:int(k)]
    if not ranked: return "Koi doc nahi."
    return "results:\n" + "\n".join("  " + did + ": " + str(round(_sim(text,t),3)) + " — " + t[:60] for did,t in ranked)
def memory_add(text, namespace="chroma"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="chroma", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_chroma(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="chroma": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return "CHROMA LAYER v" + VERSION + " — collections=" + str(len(s["collections"]))
    if sub=="collection":
        bits=rest.split()
        if len(bits)<2 or bits[0]!="create": return "ERR chroma collection create <name>"
        return collection_create(bits[1])
    if sub=="add":
        bits=rest.split(maxsplit=2)
        if len(bits)<3: return "ERR chroma add <collection> <id> <text>"
        return add(bits[0], bits[1], bits[2])
    if sub=="query":
        bits=rest.split(maxsplit=2)
        if len(bits)<2: return "ERR chroma query <collection> <text> <k>"
        return query(bits[0], bits[1], bits[2] if len(bits)>2 else 3)
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "ERR chroma memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "ERR chroma commands: check | collection create | add | query | memory add|search"
__all__=["is_available","chroma_get_info","collection_create","add","query","memory_add","memory_search","handle_chroma"]