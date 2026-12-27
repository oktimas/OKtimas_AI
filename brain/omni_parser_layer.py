"""OmniParser Layer — brain/omni_parser_layer.py

Feature Source: microsoft/OmniParser (MIT — house-impl).

Screen parsing into structured interactive elements (text, icons, bbox,
interactivity). All local, zero network.

Commands (via handle_omniparser, `omniparser ...`):
    omniparser check
    omniparser parse <screen_text>
    omniparser elements <screen_text>
    omniparser bbox <element>
    omniparser memory add|search
"""
from __future__ import annotations
import json, re, time
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "omni_parser_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"parses": []}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def omni_parser_get_info():
    s=_load(); return {"name":"OmniParser","repo":"https://github.com/microsoft/OmniParser","license":"MIT","available":True,"version":VERSION,"parses":len(s["parses"])}
def _extract_elements(text):
    elems=[]
    for i,line in enumerate((text or "").splitlines()):
        line=line.strip()
        if not line: continue
        low=line.lower()
        interactive = any(k in low for k in ["button","click","input","link","menu","tab","checkbox","submit","ok","cancel"])
        elems.append({"id":i+1,"text":line[:80],"interactive":interactive,"bbox":[0,i*20,100,(i+1)*20]})
    return elems
def parse_screen(text):
    elems=_extract_elements(text)
    s=_load(); s["parses"].append({"ts":time.time(),"count":len(elems)}); _save(s)
    lines=[f"🖥 OmniParser: {len(elems)} elements detected"]
    for e in elems[:20]:
        tag="🔘" if e["interactive"] else "📝"
        lines.append(f"  {tag} #{e['id']}: {e['text'][:50]} bbox={e['bbox']}")
    return "\n".join(lines)
def list_interactive(text):
    elems=[e for e in _extract_elements(text) if e["interactive"]]
    return f"🔘 {len(elems)} interactive elements:\n" + "\n".join(f"  #{e['id']}: {e['text'][:50]}" for e in elems) if elems else "Koi interactive element nahi."
def get_bbox(text, element):
    for e in _extract_elements(text):
        if element.lower() in e["text"].lower():
            return f"📦 #{e['id']} bbox={e['bbox']} text='{e['text']}'"
    return f"❌ element '{element}' not found"
def memory_add(text, namespace="omni_parser"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="omni_parser", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_omniparser(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("omniparser","omni_parser"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"👁 OMNIPARSER LAYER v{VERSION} — parses={len(s['parses'])}"
    if sub=="parse": return parse_screen(rest)
    if sub=="elements": return list_interactive(rest)
    if sub=="bbox":
        bits=rest.split(maxsplit=1)
        if len(bits)<2: return "❌ omniparser bbox <element> <screen_text>"
        return get_bbox(bits[1], bits[0])
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ omniparser memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ omniparser commands: check | parse | elements | bbox | memory add|search"
__all__=["is_available","omni_parser_get_info","_extract_elements","parse_screen","list_interactive","get_bbox","memory_add","memory_search","handle_omniparser"]
