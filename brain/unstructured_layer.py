"""Unstructured Layer — brain/unstructured_layer.py

Feature Source: Unstructured-IO/unstructured (Apache-2.0 — house-impl).

Document parsing: partition, chunking, element extraction, metadata.
All local, zero network.

Commands (via handle_unstructured, `unstructured ...`):
    unstructured check
    unstructured partition <text>
    unstructured chunk <text> <size>
    unstructured elements <text>
    unstructured memory add|search
"""
from __future__ import annotations
import json, time, re
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "unstructured_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"docs": []}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def unstructured_get_info():
    s=_load(); return {"name":"Unstructured","repo":"https://github.com/Unstructured-IO/unstructured","license":"Apache-2.0","available":True,"version":VERSION,"docs":len(s["docs"])}
def partition(text):
    # split into paragraphs + classify
    paras=[p.strip() for p in (text or "").split("\n\n") if p.strip()]
    elems=[]
    for p in paras:
        kind="Title" if len(p)<60 and p.istitle() else ("ListItem" if p.startswith(("-", "*")) else "NarrativeText")
        elems.append({"type":kind,"text":p[:80]})
    s=_load(); s["docs"].append({"ts":time.time(),"elements":len(elems)}); _save(s)
    return "📄 elements:\n" + "\n".join(f"  [{e['type']}] {e['text']}" for e in elems) if elems else "Koi element nahi."
def chunk(text, size=200):
    size=int(size or 200)
    chunks=[text[i:i+size] for i in range(0,len(text),size)]
    return f"✂ {len(chunks)} chunks (size={size}):\n" + "\n".join(f"  {i+1}. {c[:60]}..." for i,c in enumerate(chunks))
def elements(text):
    words=text.split()
    return f"🏷 {len(words)} words, {len(set(words))} unique tokens"
def memory_add(text, namespace="unstructured"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="unstructured", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_unstructured(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="unstructured": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"📄 UNSTRUCTURED LAYER v{VERSION} — docs={len(s['docs'])}"
    if sub=="partition": return partition(rest)
    if sub=="chunk":
        bits=rest.split(maxsplit=1)
        if len(bits)<1: return "❌ unstructured chunk <text> <size>"
        size=bits[1] if len(bits)>1 else 200
        # size may be trailing number
        toks=bits[0].split()
        # heuristic: if last token is number, treat as size
        if toks and toks[-1].isdigit():
            size=int(toks[-1]); text=" ".join(toks[:-1])
        else:
            text=rest; size=200
        return chunk(text, size)
    if sub=="elements": return elements(rest)
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ unstructured memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ unstructured commands: check | partition | chunk | elements | memory add|search"
__all__=["is_available","unstructured_get_info","partition","chunk","elements","memory_add","memory_search","handle_unstructured"]
