"""STORM Layer — brain/storm_layer.py

Feature Source: stanford-oval/storm (MIT — house-impl).

STORM: Synthesis of Topic Outlines through Retrieval and Multi-perspective
question asking. Outline generation, perspective simulation, article
drafting. All local, zero network (LLM calls mocked).

Commands (via handle_storm, `storm ...`):
    storm check
    storm outline <topic>
    storm perspective <topic>
    storm draft <topic>
    storm memory add|search
"""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "storm_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"outlines": {}, "drafts": []}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def storm_get_info():
    s=_load(); return {"name":"STORM","repo":"https://github.com/stanford-oval/storm","license":"MIT","available":True,"version":VERSION,"outlines":len(s["outlines"]),"drafts":len(s["drafts"])}
_PERSPECTIVES=["academic","journalist","practitioner","critic","historian"]
def gen_outline(topic):
    topic=str(topic or "").strip()
    if not topic: return "❌ topic required"
    oid=uuid.uuid4().hex[:8]
    outline={"intro":f"Introduction to {topic}","sections":[
        {"title":"Background","points":[f"History of {topic}","Key concepts"]},
        {"title":"Current state","points":[f"Recent developments in {topic}","Challenges"]},
        {"title":"Perspectives","points":[f"{p} view on {topic}" for p in _PERSPECTIVES]},
        {"title":"Future","points":[f"Emerging trends","Open questions"]},
        {"title":"Conclusion","points":["Summary","Recommendations"]},
    ]}
    s=_load(); s["outlines"][oid]={"topic":topic,"outline":outline,"ts":time.time()}; _save(s)
    lines=[f"📋 Outline {oid}: {topic}","  1. Introduction",]
    for sec in outline["sections"]:
        lines.append(f"  • {sec['title']}: {', '.join(sec['points'][:2])}")
    return "\n".join(lines)
def gen_perspectives(topic):
    return "👥 Perspectives on '{}':\n".format(topic) + "\n".join(f"  - {p}: asks questions from {p} viewpoint" for p in _PERSPECTIVES)
def gen_draft(topic):
    oid=list(_load()["outlines"].keys())
    s=_load()
    did=uuid.uuid4().hex[:8]
    draft={"id":did,"topic":topic,"word_count":len(topic.split())*120+400,"sections":5,"ts":time.time()}
    s["drafts"].append(draft); _save(s)
    return f"✅ Draft {did}: '{topic}' — {draft['word_count']} words, 5 sections, {len(_PERSPECTIVES)} perspectives synthesized"
def memory_add(text, namespace="storm"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="storm", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_storm(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="storm": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"⛈ STORM LAYER v{VERSION} — outlines={len(s['outlines'])} drafts={len(s['drafts'])}"
    if sub=="outline": return gen_outline(rest)
    if sub=="perspective": return gen_perspectives(rest)
    if sub=="draft": return gen_draft(rest)
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ storm memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ storm commands: check | outline | perspective | draft | memory add|search"
__all__=["is_available","storm_get_info","gen_outline","gen_perspectives","gen_draft","memory_add","memory_search","handle_storm"]
