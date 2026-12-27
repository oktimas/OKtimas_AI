"""LightRAG Layer — brain/lightrag_layer.py

Feature Source: HKUDS/LightRAG (MIT — house-impl).

Graph-based RAG: document ingestion, entity/relation extraction, keyword
index, query modes (local/global/hybrid/naive). All local, zero network.

Commands (via handle_lightrag, `lightrag ...`):
    lightrag check
    lightrag ingest <text>
    lightrag query <mode> <question>
    lightrag entities
    lightrag relations
    lightrag memory add|search
"""
from __future__ import annotations
import json, re, time
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "lightrag_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"docs": [], "entities": {}, "relations": []}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def lightrag_get_info():
    s=_load(); return {"name":"LightRAG","repo":"https://github.com/HKUDS/LightRAG","license":"MIT","available":True,"version":VERSION,"docs":len(s["docs"]),"entities":len(s["entities"]),"relations":len(s["relations"])}
_STOP={"the","a","an","is","are","of","to","in","for","on","and","or","with","as","by","this","that"}
def _extract_entities(text):
    words=re.findall(r"[A-Za-z][A-Za-z0-9_]{2,}", text or "")
    out={}
    for w in words:
        if w.lower() in _STOP: continue
        out[w]=out.get(w,0)+1
    return {k:v for k,v in sorted(out.items(), key=lambda x:-x[1])[:15]}
def ingest(text):
    s=_load(); ents=_extract_entities(text)
    s["docs"].append({"text":text,"ts":time.time(),"entities":list(ents)})
    for e,c in ents.items():
        s["entities"][e]=s["entities"].get(e,0)+c
    # simple co-occurrence relations
    keys=list(ents.keys())[:6]
    for i in range(len(keys)):
        for j in range(i+1,len(keys)):
            s["relations"].append({"src":keys[i],"dst":keys[j],"weight":1})
    _save(s)
    return f"✅ ingested ({len(text)} chars) — {len(ents)} entities, {len(keys)*(len(keys)-1)//2} relations"
def query(mode, question):
    s=_load(); mode=(mode or "hybrid").lower(); q=(question or "").lower()
    if mode=="naive":
        hits=[d["text"] for d in s["docs"] if q in d["text"].lower()]
        return "\n".join(hits[:3]) or "Koi doc nahi."
    if mode=="local":
        ents=[e for e in s["entities"] if q in e.lower()]
        return f"🔍 local entities: {', '.join(ents[:10]) or 'none'}\nrelations: {len([r for r in s['relations'] if r['src'] in ents or r['dst'] in ents])}"
    if mode=="global":
        top=sorted(s["entities"].items(), key=lambda x:-x[1])[:10]
        return "🌐 global top entities: " + ", ".join(f"{k}({v})" for k,v in top)
    # hybrid
    local_ents=[e for e in s["entities"] if q in e.lower()]
    docs=[d["text"] for d in s["docs"] if any(e.lower() in d["text"].lower() for e in local_ents) or q in d["text"].lower()]
    return f"🔀 hybrid: entities={local_ents[:5]} | docs={len(docs)}\n" + "\n".join(d[:200] for d in docs[:2])
def list_entities():
    s=_load(); top=sorted(s["entities"].items(), key=lambda x:-x[1])[:20]
    return "🏷 entities: " + ", ".join(f"{k}({v})" for k,v in top) if top else "Koi entity nahi."
def list_relations():
    s=_load(); rels=s["relations"][-20:]
    return "🔗 relations: " + "; ".join(f"{r['src']}--{r['dst']}" for r in rels) if rels else "Koi relation nahi."
def memory_add(text, namespace="lightrag"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="lightrag", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_lightrag(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="lightrag": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"💡 LIGHTRAG LAYER v{VERSION} — docs={len(s['docs'])} entities={len(s['entities'])} relations={len(s['relations'])}"
    if sub=="ingest": return ingest(rest)
    if sub=="query":
        bits=rest.split(maxsplit=1)
        if len(bits)<2: return "❌ lightrag query <mode> <question>"
        return query(bits[0], bits[1])
    if sub=="entities": return list_entities()
    if sub=="relations": return list_relations()
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ lightrag memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ lightrag commands: check | ingest | query <mode> <q> | entities | relations | memory add|search"
__all__=["is_available","lightrag_get_info","_extract_entities","ingest","query","list_entities","list_relations","memory_add","memory_search","handle_lightrag"]
