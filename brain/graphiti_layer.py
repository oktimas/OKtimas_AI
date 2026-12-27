"""Graphiti Layer — brain/graphiti_layer.py

Feature Source: getzep/graphiti (Apache-2.0 — house-impl).

Temporal knowledge graph: entities, edges (relationships), episodes, and
time-aware queries. All local, zero network.

Commands (via handle_graphiti, `graphiti ...`):
    graphiti check
    graphiti entity add <name> [type]
    graphiti edge add <src> <rel> <dst>
    graphiti episode add <text>
    graphiti search <query>
    graphiti timeline <entity>
    graphiti memory add|search
"""
from __future__ import annotations
import json, time, uuid
from pathlib import Path
STATE = Path(__file__).resolve().parent / "data" / "graphiti_state.json"
STATE.parent.mkdir(parents=True, exist_ok=True)
def _load():
    if STATE.exists():
        try: return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception: pass
    return {"entities": {}, "edges": [], "episodes": []}
def _save(s): STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
VERSION = "1.0.0"
def is_available(): return True
def graphiti_get_info():
    s=_load(); return {"name":"Graphiti","repo":"https://github.com/getzep/graphiti","license":"Apache-2.0","available":True,"version":VERSION,"entities":len(s["entities"]),"edges":len(s["edges"]),"episodes":len(s["episodes"])}
def entity_add(name, etype="concept"):
    s=_load(); s["entities"][name]={"type":etype,"created":time.time()}; _save(s); return f"✅ entity '{name}' ({etype}) added"
def edge_add(src, rel, dst):
    s=_load()
    if src not in s["entities"]: entity_add(src)
    if dst not in s["entities"]: entity_add(dst)
    s=_load()
    s["edges"].append({"src":src,"rel":rel,"dst":dst,"ts":time.time()}); _save(s)
    return f"🔗 {src} --[{rel}]--> {dst}"
def episode_add(text):
    s=_load(); s["episodes"].append({"id":uuid.uuid4().hex[:8],"text":text,"ts":time.time()}); _save(s)
    return f"✅ episode recorded ({len(text)} chars)"
def search(q):
    s=_load(); q=q.lower(); hits=[]
    for name,info in s["entities"].items():
        if q in name.lower() or q in info.get("type","").lower(): hits.append(f"entity: {name} ({info['type']})")
    for e in s["edges"]:
        if q in e["src"].lower() or q in e["rel"].lower() or q in e["dst"].lower():
            hits.append(f"edge: {e['src']} --[{e['rel']}]--> {e['dst']}")
    for ep in s["episodes"]:
        if q in ep["text"].lower(): hits.append(f"episode: {ep['text'][:60]}")
    return "\n".join(hits[:20]) if hits else "Koi match nahi."
def timeline(entity):
    s=_load(); lines=[]
    for e in s["edges"]:
        if e["src"]==entity or e["dst"]==entity: lines.append(f"  {e['ts']:.0f} {e['src']} --[{e['rel']}]--> {e['dst']}")
    for ep in s["episodes"]:
        if entity.lower() in ep["text"].lower(): lines.append(f"  {ep['ts']:.0f} episode: {ep['text'][:60]}")
    return f"⏱ Timeline for '{entity}':\n" + "\n".join(lines) if lines else f"Koi timeline nahi for '{entity}'."
def memory_add(text, namespace="graphiti"):
    from brain import memory_layer as ml; return ml.mem_add(text, ns=namespace)
def memory_search(query, namespace="graphiti", k=3):
    from brain import memory_layer as ml
    res=ml.mem_search(query, ns=namespace, k=k); rows=[]
    for line in (res or "").splitlines():
        if line.strip().startswith("M-"): rows.append({"text": line.split(": ",1)[-1] if ": " in line else line})
    return rows
def handle_graphiti(text="", raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="graphiti": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": s=_load(); return f"🕸 GRAPHITI LAYER v{VERSION} — entities={len(s['entities'])} edges={len(s['edges'])} episodes={len(s['episodes'])}"
    if sub=="entity":
        bits=rest.split(maxsplit=1); 
        if len(bits)<1 or bits[0]!="add": return "❌ graphiti entity add <name> [type]"
        name=bits[1].split()[0] if len(bits)>1 else ""; etype=bits[1].split()[1] if len(bits)>1 and len(bits[1].split())>1 else "concept"
        return entity_add(name, etype) if name else "❌ name required"
    if sub=="edge":
        bits=rest.split()
        if len(bits)<4 or bits[0]!="add": return "❌ graphiti edge add <src> <rel> <dst>"
        return edge_add(bits[1], bits[2], bits[3])
    if sub=="episode":
        bits=rest.split(maxsplit=1)
        if not bits or bits[0]!="add": return "❌ graphiti episode add <text>"
        return episode_add(bits[1] if len(bits)>1 else "")
    if sub=="search": return search(rest.strip())
    if sub=="timeline": return timeline(rest.strip())
    if sub=="memory":
        bits=rest.split(maxsplit=1)
        if not bits: return "❌ graphiti memory add|search"
        if bits[0]=="add": return memory_add(bits[1] if len(bits)>1 else "")
        if bits[0]=="search":
            rows=memory_search(bits[1] if len(bits)>1 else ""); return "\n".join(r["text"] for r in rows) or "Koi memory nahi."
    return "❌ graphiti commands: check | entity add | edge add | episode add | search | timeline | memory add|search"
__all__=["is_available","graphiti_get_info","entity_add","edge_add","episode_add","search","timeline","memory_add","memory_search","handle_graphiti"]
