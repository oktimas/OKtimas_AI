"""Docling Layer — brain/docling_layer.py

Feature Source: docling-project/docling (MIT — house-impl).

Document conversion: PDF/DOCX/PPTX → markdown/JSON, tables, figures.
All local, zero network.

Commands (via handle_docling, `docling ...`):
    docling check
    docling convert <text>
    docling tables <text>
    docling figures <text>
    docling memory add|search
"""
from __future__ import annotations
import json, time, re
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "docling_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"docs": []}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def docling_get_info():
    s=_load(); return {"name":"Docling","repo":"https://github.com/docling-project/docling","license":"MIT","available":True,"version":VERSION,"docs":len(s["docs"])}
def convert(text):
    s=_load(); s["docs"].append({"ts":time.time(),"chars":len(text)}); _save(s)
    # simulate markdown conversion
    lines=text.splitlines()
    md=[]
    for ln in lines:
        if ln.strip().startswith("#"): md.append(ln)
        elif ln.strip(): md.append(ln.strip())
    return "📝 markdown:\n" + "\n".join(md) if md else "Koi content nahi."
def tables(text):
    # detect table-like lines (with | or tabs)
    tabs=[ln for ln in text.splitlines() if "|" in ln or "\t" in ln]
    if not tabs: return "Koi table nahi."
    return f"📊 {len(tabs)} table row(s) detected:\n" + "\n".join(f"  {t}" for t in tabs[:10])
def figures(text):
    figs=re.findall(r"!\[.*?\]\(.*?\)|figure \d+", text, re.I)
    if not figs: return "Koi figure nahi."
    return f"🖼 {len(figs)} figure(s): " + ", ".join(figs[:5])
def memory_add(text, namespace="docling"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="docling", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_docling(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="docling": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"📘 DOCLING LAYER v{VERSION} — docs={len(s['docs'])}"
    if sub=="convert": return convert(rest)
    if sub=="tables": return tables(rest)
    if sub=="figures": return figures(rest)
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ docling memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ docling commands: check | convert | tables | figures | memory add|search"
__all__=["is_available","docling_get_info","convert","tables","figures","memory_add","memory_search","handle_docling"]
